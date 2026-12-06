from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.career import CareerRoadmap
from app.models.chat import AIConversation, ChatMessage
from app.models.resume import ResumeAnalysis
from app.models.user import User, UserProfile
from app.schemas.chat import ChatMessageSendRequest, ConversationCreateRequest
from app.services.ai_service import OpenRouterAIError, ai_service

router = APIRouter(prefix="/api/chat", tags=["AI Career Chatbot"])

SUGGESTED_QUESTIONS = [
    "Which career path suits my current technical skills and degree best?",
    "What projects should I build next to stand out for AI/Data Science internships?",
    "How can I improve my resume ATS alignment for fresher software roles?",
    "Help me prioritize my learning roadmap for the next 4 weeks.",
    "How should I prepare for technical and HR mock interviews?",
]


@router.get("/suggestions")
def get_suggestions():
    return {"suggestions": SUGGESTED_QUESTIONS}


@router.get("/conversations")
def list_conversations(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    convs = (
        db.query(AIConversation)
        .filter(AIConversation.user_id == current_user.id)
        .order_by(AIConversation.updated_at.desc())
        .all()
    )
    return [
        {
            "id": c.id,
            "title": c.title,
            "context_topic": c.context_topic,
            "language": c.language,
            "created_at": c.created_at,
            "updated_at": c.updated_at,
        }
        for c in convs
    ]


@router.post("/conversations", status_code=status.HTTP_201_CREATED)
def create_conversation(
    payload: ConversationCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conv = AIConversation(
        user_id=current_user.id,
        title=payload.title or "New Career Chat",
        context_topic=payload.context_topic,
        language=payload.language or current_user.preferred_language or "en",
    )
    db.add(conv)
    db.commit()
    db.refresh(conv)
    return {
        "id": conv.id,
        "title": conv.title,
        "context_topic": conv.context_topic,
        "language": conv.language,
        "created_at": conv.created_at,
    }


@router.get("/conversations/{conversation_id}/messages")
def get_messages(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conv = (
        db.query(AIConversation)
        .filter(AIConversation.id == conversation_id, AIConversation.user_id == current_user.id)
        .first()
    )
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found.")
    msgs = (
        db.query(ChatMessage)
        .filter(ChatMessage.conversation_id == conv.id)
        .order_by(ChatMessage.created_at.asc(), ChatMessage.id.asc())
        .all()
    )
    return {
        "conversation": {"id": conv.id, "title": conv.title, "language": conv.language},
        "messages": [
            {
                "id": m.id,
                "role": m.role,
                "content": m.content,
                "model_used": m.model_used,
                "is_ai_generated": m.is_ai_generated,
                "created_at": m.created_at,
            }
            for m in msgs
        ],
    }


@router.delete("/conversations/{conversation_id}")
def delete_conversation(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conv = (
        db.query(AIConversation)
        .filter(AIConversation.id == conversation_id, AIConversation.user_id == current_user.id)
        .first()
    )
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found.")
    db.delete(conv)
    db.commit()
    return {"message": "Conversation deleted."}


@router.post("/send")
async def send_chat_message(
    payload: ChatMessageSendRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.conversation_id:
        conv = (
            db.query(AIConversation)
            .filter(AIConversation.id == payload.conversation_id, AIConversation.user_id == current_user.id)
            .first()
        )
        if not conv:
            raise HTTPException(status_code=404, detail="Conversation not found.")
    else:
        title_snippet = payload.message.strip()[:55] + ("..." if len(payload.message.strip()) > 55 else "")
        conv = AIConversation(
            user_id=current_user.id,
            title=title_snippet or "Career Guidance Chat",
            language=payload.language or current_user.preferred_language or "en",
        )
        db.add(conv)
        db.flush()

    user_msg = ChatMessage(
        conversation_id=conv.id,
        user_id=current_user.id,
        role="user",
        content=payload.message.strip(),
        is_ai_generated=False,
    )
    db.add(user_msg)
    db.flush()

    # Build user profile + roadmap + resume context
    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    active_roadmap = (
        db.query(CareerRoadmap)
        .filter(CareerRoadmap.user_id == current_user.id, CareerRoadmap.is_active.is_(True))
        .first()
    )
    latest_analysis = (
        db.query(ResumeAnalysis)
        .filter(ResumeAnalysis.user_id == current_user.id)
        .order_by(ResumeAnalysis.created_at.desc())
        .first()
    )

    lang_code = payload.language or conv.language or current_user.preferred_language or "en"
    lang_map = {"en": "English", "hi": "Hindi", "te": "Telugu"}
    lang_name = lang_map.get(lang_code, "English")

    history_msgs = (
        db.query(ChatMessage)
        .filter(ChatMessage.conversation_id == conv.id, ChatMessage.id != user_msg.id)
        .order_by(ChatMessage.created_at.asc())
        .all()
    )[-10:]
    history_payload = [{"role": m.role, "content": m.content} for m in history_msgs if m.role in ("user", "assistant")]

    context_block = (
        f"Student Name: {current_user.full_name}\n"
        f"College/Degree: {profile.college_university if profile else ''} | {profile.degree if profile else ''} {profile.department if profile else ''}\n"
        f"Technical Skills: {profile.technical_skills if profile else []}\n"
        f"Soft Skills: {profile.soft_skills if profile else []}\n"
        f"Preferred Roles: {profile.preferred_job_roles if profile else []}\n"
        f"Career Goals: {profile.career_goals if profile else ''}\n"
        f"Active Roadmap Target: {active_roadmap.target_role if active_roadmap else 'Not set yet'}\n"
        f"Latest ATS Guidance Score: {latest_analysis.ats_score if latest_analysis else 'No resume analyzed yet'}"
    )

    if ai_service.is_configured:
        system_prompt = (
            f"You are CareerCompass AI, an empathetic, honest, practical career coach for students and job seekers. "
            f"Respond in {lang_name}. Use the student's real context below. "
            "Never pretend to have verified external facts, salaries, or job openings you do not know. "
            "Never guarantee job offers or interview selection.\n\n"
            f"USER CONTEXT:\n{context_block}"
        )
        try:
            reply_text, model_used, is_ai = await ai_service.generate_text(
                system_prompt=system_prompt,
                user_prompt=payload.message.strip(),
                history=history_payload,
            )
        except OpenRouterAIError as exc:
            reply_text, model_used, is_ai = _fallback_chat_reply(payload.message, profile, active_roadmap, str(exc))
    else:
        reply_text, model_used, is_ai = _fallback_chat_reply(
            payload.message,
            profile,
            active_roadmap,
            "OPENROUTER_API_KEY not configured",
        )

    assistant_msg = ChatMessage(
        conversation_id=conv.id,
        user_id=current_user.id,
        role="assistant",
        content=reply_text,
        model_used=model_used,
        is_ai_generated=is_ai,
    )
    db.add(assistant_msg)
    if conv.title == "New Career Chat":
        conv.title = payload.message.strip()[:55]
    db.commit()
    db.refresh(user_msg)
    db.refresh(assistant_msg)

    return {
        "conversation_id": conv.id,
        "user_message": {
            "id": user_msg.id,
            "role": user_msg.role,
            "content": user_msg.content,
            "created_at": user_msg.created_at,
        },
        "assistant_message": {
            "id": assistant_msg.id,
            "role": assistant_msg.role,
            "content": assistant_msg.content,
            "model_used": assistant_msg.model_used,
            "is_ai_generated": assistant_msg.is_ai_generated,
            "created_at": assistant_msg.created_at,
        },
    }


def _fallback_chat_reply(message: str, profile, active_roadmap, reason: str):
    skills = ", ".join((profile.technical_skills or [])[:6]) if profile and profile.technical_skills else "your foundational skills"
    target = (
        active_roadmap.target_role
        if active_roadmap
        else (profile.preferred_job_roles[0] if profile and profile.preferred_job_roles else "your target tech role")
    )
    text = (
        f"[Fallback Career Coach Mode — Live Nemotron AI unavailable: {reason}]\n\n"
        f"Based on your profile skills ({skills}) and target focus ({target}):\n"
        f"1. **Clarify & Focus**: Align your next 2 projects directly with {target} deliverables.\n"
        f"2. **Resume & ATS**: Use the Resume Analyzer module to check keyword alignment against a real job description.\n"
        f"3. **Roadmap & Practice**: Track weekly milestones in Career Roadmap and practice answers in Mock Interview Coach.\n\n"
        f"Configure `OPENROUTER_API_KEY` in `.env` to enable full conversational responses powered by NVIDIA Nemotron."
    )
    return text, f"fallback-coach ({reason})", False
