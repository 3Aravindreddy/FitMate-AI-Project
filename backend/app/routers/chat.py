"""FitMate AI Coach chatbot routes."""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import ChatMessage, DailyContext, Recommendation, UserProfile
from ..schemas import ChatMessageResponse, ChatRequest
from ..services.chatbot_service import generate_chat_reply

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.get("/{user_id}", response_model=List[ChatMessageResponse])
def get_chat_history(user_id: int, db: Session = Depends(get_db)) -> List[ChatMessage]:
    """Return saved conversation history for a student profile."""
    profile = db.get(UserProfile, user_id)
    if not profile:
        raise HTTPException(status_code=404, detail="User profile not found.")

    return list(
        db.scalars(
            select(ChatMessage)
            .where(ChatMessage.user_id == user_id)
            .order_by(ChatMessage.message_id.asc())
            .limit(50)
        ).all()
    )


@router.post("", response_model=ChatMessageResponse, status_code=status.HTTP_201_CREATED)
async def send_chat_message(payload: ChatRequest, db: Session = Depends(get_db)) -> ChatMessage:
    """Process a student chat prompt using active profile, context, and workout."""
    profile = db.get(UserProfile, payload.user_id)
    if not profile:
        raise HTTPException(status_code=404, detail="User profile not found.")

    latest_context = db.scalar(
        select(DailyContext)
        .where(DailyContext.user_id == payload.user_id)
        .order_by(DailyContext.context_id.desc())
        .limit(1)
    )

    recommendation = None
    if payload.recommendation_id:
        recommendation = db.get(Recommendation, payload.recommendation_id)
        if recommendation and recommendation.user_id != payload.user_id:
            recommendation = None
    if recommendation is None:
        recommendation = db.scalar(
            select(Recommendation)
            .where(Recommendation.user_id == payload.user_id)
            .order_by(Recommendation.recommendation_id.desc())
            .limit(1)
        )

    history = list(
        db.scalars(
            select(ChatMessage)
            .where(ChatMessage.user_id == payload.user_id)
            .order_by(ChatMessage.message_id.desc())
            .limit(8)
        ).all()
    )
    history.reverse()

    user_msg = ChatMessage(
        user_id=payload.user_id,
        recommendation_id=recommendation.recommendation_id if recommendation else None,
        role="user",
        content=payload.message,
        source="user",
    )
    db.add(user_msg)
    db.flush()

    reply_text, source = await generate_chat_reply(
        user_message=payload.message,
        profile=profile,
        context=latest_context,
        recommendation=recommendation,
        recent_messages=history,
    )

    assistant_msg = ChatMessage(
        user_id=payload.user_id,
        recommendation_id=recommendation.recommendation_id if recommendation else None,
        role="assistant",
        content=reply_text,
        source=source,
    )
    db.add(assistant_msg)
    db.commit()
    db.refresh(assistant_msg)
    return assistant_msg
