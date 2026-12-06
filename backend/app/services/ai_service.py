import asyncio
import json
import logging
import re
from typing import Any, Dict, List, Optional, Tuple

import httpx

from app.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class OpenRouterAIError(Exception):
    pass


def _extract_json_block(raw_text: str) -> Any:
    """Parse JSON from model output, stripping optional markdown code fences or reasoning tags."""
    if not raw_text:
        raise ValueError("Empty response from AI model.")

    # Remove <think>...</think> reasoning blocks if emitted by reasoning models
    cleaned = re.sub(r"<think>.*?</think>", "", raw_text, flags=re.DOTALL).strip()

    # Try direct JSON parse first
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    # Look for ```json ... ``` or ``` ... ```
    fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", cleaned, flags=re.IGNORECASE)
    if fence_match:
        try:
            return json.loads(fence_match.group(1).strip())
        except json.JSONDecodeError:
            pass

    # Fallback: find outermost { ... } or [ ... ]
    first_brace = cleaned.find("{")
    first_bracket = cleaned.find("[")
    candidates = [idx for idx in (first_brace, first_bracket) if idx != -1]
    if candidates:
        start = min(candidates)
        open_char = cleaned[start]
        close_char = "}" if open_char == "{" else "]"
        end = cleaned.rfind(close_char)
        if end > start:
            snippet = cleaned[start : end + 1]
            return json.loads(snippet)

    raise ValueError("Could not extract valid JSON from AI response.")


class NemotronAIService:
    """OpenRouter client targeting NVIDIA Nemotron primary + fallback models."""

    def __init__(self) -> None:
        self.base_url = settings.OPENROUTER_BASE_URL.rstrip("/")
        self.primary_model = settings.OPENROUTER_MODEL
        self.fallback_model = settings.OPENROUTER_FALLBACK_MODEL
        self.timeout = settings.OPENROUTER_TIMEOUT_SECONDS

    @property
    def is_configured(self) -> bool:
        return settings.is_openrouter_configured

    async def _post_chat_completion(
        self,
        model: str,
        messages: List[Dict[str, str]],
        temperature: float = 0.3,
        max_tokens: int = 2400,
        response_format_json: bool = False,
    ) -> str:
        headers = {
            "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
            "HTTP-Referer": settings.FRONTEND_URL,
            "X-Title": settings.APP_NAME,
        }
        payload: Dict[str, Any] = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        if response_format_json:
            payload["response_format"] = {"type": "json_object"}

        max_attempts = 2
        last_error: Optional[Exception] = None

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            for attempt in range(max_attempts):
                try:
                    resp = await client.post(
                        f"{self.base_url}/chat/completions",
                        headers=headers,
                        json=payload,
                    )
                    if resp.status_code == 429:
                        retry_after = float(resp.headers.get("Retry-After", "2"))
                        if attempt < max_attempts - 1:
                            await asyncio.sleep(min(retry_after, 5.0))
                            continue
                        raise OpenRouterAIError(f"Rate limit exceeded (429) on model {model}.")

                    if resp.status_code == 400 and response_format_json:
                        # Retry without response_format if a specific free model rejects it
                        payload.pop("response_format", None)
                        response_format_json = False
                        continue

                    if resp.status_code >= 400:
                        raise OpenRouterAIError(
                            f"OpenRouter HTTP {resp.status_code} on {model}: {resp.text[:300]}"
                        )

                    data = resp.json()
                    choices = data.get("choices") or []
                    if not choices:
                        raise OpenRouterAIError(f"Empty choices from OpenRouter model {model}.")
                    content = choices[0].get("message", {}).get("content", "")
                    if not content:
                        raise OpenRouterAIError(f"Empty message content from model {model}.")
                    return content
                except (httpx.TimeoutException, httpx.RequestError) as exc:
                    last_error = exc
                    if attempt < max_attempts - 1:
                        await asyncio.sleep(1.0)
                        continue
                    raise OpenRouterAIError(f"Network/timeout error calling {model}: {exc}") from exc
                except OpenRouterAIError as exc:
                    last_error = exc
                    break

        raise OpenRouterAIError(str(last_error or f"Unknown failure on {model}"))

    async def generate_text(
        self,
        system_prompt: str,
        user_prompt: str,
        history: Optional[List[Dict[str, str]]] = None,
        temperature: float = 0.4,
        max_tokens: int = 1800,
    ) -> Tuple[str, str, bool]:
        """Returns (text, model_used, is_ai_generated)."""
        if not self.is_configured:
            raise OpenRouterAIError("OPENROUTER_API_KEY is not configured.")

        messages: List[Dict[str, str]] = [{"role": "system", "content": system_prompt}]
        if history:
            messages.extend(history)
        messages.append({"role": "user", "content": user_prompt})

        for model in [self.primary_model, self.fallback_model]:
            try:
                content = await self._post_chat_completion(
                    model=model,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    response_format_json=False,
                )
                cleaned = re.sub(r"<think>.*?</think>", "", content, flags=re.DOTALL).strip()
                return cleaned, model, True
            except Exception as exc:
                logger.warning("Model %s failed (%s); trying next model if available.", model, exc)
                continue

        raise OpenRouterAIError("Both primary and fallback NVIDIA Nemotron models failed.")

    async def generate_json(
        self,
        system_prompt: str,
        user_prompt: str,
        required_keys: Optional[List[str]] = None,
        temperature: float = 0.2,
        max_tokens: int = 2400,
    ) -> Tuple[Dict[str, Any], str, bool]:
        """Returns (parsed_json_dict, model_used, is_ai_generated)."""
        if not self.is_configured:
            raise OpenRouterAIError("OPENROUTER_API_KEY is not configured.")

        json_instruction = (
            f"{system_prompt}\n\n"
            "CRITICAL OUTPUT RULES:\n"
            "- Return ONLY valid JSON (an object) with no markdown prose outside JSON.\n"
            "- Never fabricate URLs, credentials, or work experience the user did not provide."
        )
        messages = [
            {"role": "system", "content": json_instruction},
            {"role": "user", "content": user_prompt},
        ]

        for model in [self.primary_model, self.fallback_model]:
            try:
                raw = await self._post_chat_completion(
                    model=model,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    response_format_json=True,
                )
                parsed = _extract_json_block(raw)
                if not isinstance(parsed, dict):
                    raise ValueError("Expected JSON object from AI model.")
                if required_keys:
                    missing = [k for k in required_keys if k not in parsed]
                    if missing:
                        raise ValueError(f"AI JSON missing required keys: {missing}")
                return parsed, model, True
            except Exception as exc:
                logger.warning("Structured JSON call failed on %s: %s", model, exc)
                continue

        raise OpenRouterAIError("Primary and fallback models failed to produce valid structured JSON.")

    async def get_embedding(self, text: str) -> Optional[List[float]]:
        """Optional embedding helper ONLY when OPENROUTER_EMBEDDING_MODEL is explicitly configured."""
        if not self.is_configured or not settings.OPENROUTER_EMBEDDING_MODEL:
            return None
        headers = {
            "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
        }
        try:
            async with httpx.AsyncClient(timeout=20) as client:
                resp = await client.post(
                    f"{self.base_url}/embeddings",
                    headers=headers,
                    json={"model": settings.OPENROUTER_EMBEDDING_MODEL, "input": text[:4000]},
                )
                if resp.status_code == 200:
                    data = resp.json()
                    return data["data"][0]["embedding"]
        except Exception as exc:
            logger.info("Embedding endpoint unavailable; falling back to lexical matching: %s", exc)
        return None


ai_service = NemotronAIService()
