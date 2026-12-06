from typing import Optional
from pydantic import BaseModel, Field


class ConversationCreateRequest(BaseModel):
    title: Optional[str] = Field("New Career Chat", max_length=255)
    context_topic: Optional[str] = Field(None, max_length=120)
    language: Optional[str] = Field("en", max_length=20)


class ChatMessageSendRequest(BaseModel):
    conversation_id: Optional[int] = None
    message: str = Field(..., min_length=1, max_length=4000)
    language: Optional[str] = Field("en", max_length=20)
