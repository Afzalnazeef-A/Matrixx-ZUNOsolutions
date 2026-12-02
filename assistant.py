from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.entities import ChatHistory, User
from app.schemas.assistant import AssistantChatRequest, AssistantChatResponse
from app.security.permissions import get_current_user
from app.services.gemini_service import ask_matrixx_assistant

router = APIRouter(prefix="/api/assistant", tags=["MATRIXX AI Assistant"])


@router.get("/history")
def get_chat_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(ChatHistory)
        .filter(ChatHistory.user_id == current_user.id)
        .order_by(ChatHistory.created_at.asc())
        .limit(100)
        .all()
    )
    return [
        {
            "id": r.id,
            "role": r.role,
            "message": r.message,
            "model_used": r.model_used,
            "created_at": r.created_at,
        }
        for r in rows
    ]


@router.post("/chat", response_model=AssistantChatResponse)
def chat_with_assistant(
    payload: AssistantChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user_msg = ChatHistory(
        user_id=current_user.id,
        role="user",
        message=payload.message.strip(),
    )
    db.add(user_msg)
    db.commit()

    reply_text, model_used, gemini_configured, context_snapshot = ask_matrixx_assistant(
        db,
        user_message=payload.message.strip(),
        include_live_context=payload.include_live_context,
    )

    assistant_msg = ChatHistory(
        user_id=current_user.id,
        role="assistant",
        message=reply_text,
        model_used=model_used,
        context_snapshot=context_snapshot,
    )
    db.add(assistant_msg)
    db.commit()
    db.refresh(assistant_msg)

    return AssistantChatResponse(
        id=assistant_msg.id,
        role=assistant_msg.role,
        message=assistant_msg.message,
        model_used=assistant_msg.model_used,
        gemini_configured=gemini_configured,
        context_summary={
            "devices_count": context_snapshot.get("devices_count", 0),
            "vulnerabilities_count": len(context_snapshot.get("vulnerabilities", [])),
            "active_threats_count": len(context_snapshot.get("active_threats", [])),
        },
        created_at=assistant_msg.created_at,
    )


@router.delete("/history")
def clear_chat_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    deleted = db.query(ChatHistory).filter(ChatHistory.user_id == current_user.id).delete()
    db.commit()
    return {"deleted": deleted}
