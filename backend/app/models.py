"""SQLAlchemy ORM models matching FitMate AI Data Design."""

from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


def utc_now() -> datetime:
    """Return timezone-aware UTC timestamp."""
    return datetime.now(timezone.utc)


class UserProfile(Base):
    """Basic student profile and fitness goal."""

    __tablename__ = "user_profile"

    user_id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    display_name: Mapped[str] = mapped_column(String(80), nullable=False)
    fitness_goal: Mapped[str] = mapped_column(String(40), nullable=False)
    experience_level: Mapped[str] = mapped_column(String(20), nullable=False, default="beginner")
    dietary_preference: Mapped[str] = mapped_column(String(40), nullable=False, default="no_preference")
    user_type: Mapped[str] = mapped_column(String(20), nullable=False, default="student")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    contexts: Mapped[list["DailyContext"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    recommendations: Mapped[list["Recommendation"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    completions: Mapped[list["WorkoutCompletion"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    chat_messages: Mapped[list["ChatMessage"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    account: Mapped["UserAccount | None"] = relationship(
        back_populates="profile", uselist=False, cascade="all, delete-orphan"
    )


class UserAccount(Base):
    """Login credentials stored separately from the wellness profile."""

    __tablename__ = "user_account"

    account_id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("user_profile.user_id"), nullable=False, unique=True, index=True
    )
    email: Mapped[str] = mapped_column(String(254), nullable=False, unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(256), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    profile: Mapped["UserProfile"] = relationship(back_populates="account")


class DailyContext(Base):
    """Daily situational inputs submitted by the student."""

    __tablename__ = "daily_context"

    context_id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user_profile.user_id"), nullable=False, index=True)
    available_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    energy_level: Mapped[str] = mapped_column(String(20), nullable=False)
    environment: Mapped[str] = mapped_column(String(30), nullable=False)
    equipment_json: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    user: Mapped["UserProfile"] = relationship(back_populates="contexts")
    recommendations: Mapped[list["Recommendation"]] = relationship(
        back_populates="context", cascade="all, delete-orphan"
    )


class Recommendation(Base):
    """Generated and validated workout recommendation."""

    __tablename__ = "recommendation"

    recommendation_id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user_profile.user_id"), nullable=False, index=True)
    context_id: Mapped[int] = mapped_column(ForeignKey("daily_context.context_id"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(120), nullable=False)
    duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    exercises_json: Mapped[str] = mapped_column(Text, nullable=False)
    explanation: Mapped[str] = mapped_column(Text, nullable=False)
    source: Mapped[str] = mapped_column(String(30), nullable=False, default="rules_fallback")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    user: Mapped["UserProfile"] = relationship(back_populates="recommendations")
    context: Mapped["DailyContext"] = relationship(back_populates="recommendations")
    completion: Mapped["WorkoutCompletion | None"] = relationship(
        back_populates="recommendation", uselist=False, cascade="all, delete-orphan"
    )


class WorkoutCompletion(Base):
    """Student-reported completion record for a recommended workout."""

    __tablename__ = "workout_completion"

    completion_id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user_profile.user_id"), nullable=False, index=True)
    recommendation_id: Mapped[int] = mapped_column(
        ForeignKey("recommendation.recommendation_id"), nullable=False, unique=True, index=True
    )
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="completed")
    perceived_effort: Mapped[int | None] = mapped_column(Integer, nullable=True)
    notes: Mapped[str] = mapped_column(Text, nullable=False, default="")
    completed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    user: Mapped["UserProfile"] = relationship(back_populates="completions")
    recommendation: Mapped["Recommendation"] = relationship(back_populates="completion")


class ChatMessage(Base):
    """Persisted FitMate AI Coach conversation turns."""

    __tablename__ = "chat_message"

    message_id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user_profile.user_id"), nullable=False, index=True)
    recommendation_id: Mapped[int | None] = mapped_column(
        ForeignKey("recommendation.recommendation_id"), nullable=True, index=True
    )
    role: Mapped[str] = mapped_column(String(20), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    source: Mapped[str] = mapped_column(String(30), nullable=False, default="rules_fallback")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    user: Mapped["UserProfile"] = relationship(back_populates="chat_messages")
