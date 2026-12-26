"""
models/alumni.py
----------------
SQLAlchemy ORM models for alumni and alumni_call schemas.
"""
import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, Integer, Boolean,
    Text, ForeignKey, TIMESTAMP
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from app.config.database import Base


class AlumniProfile(Base):
    __tablename__ = "profiles"
    __table_args__ = {"schema": "alumni"}

    id                          = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    phone_number                = Column(String(20), nullable=False, index=True)
    name                        = Column(String(100))
    email                       = Column(String(150))
    graduation_year             = Column(Integer)
    degree                      = Column(String(100))
    specialization              = Column(String(100))
    employment_status           = Column(String(30))
    organization                = Column(String(200))
    designation                 = Column(String(100))
    work_location               = Column(String(100))
    higher_studies              = Column(Boolean)
    higher_studies_institution  = Column(String(200))
    higher_studies_degree       = Column(String(100))
    higher_studies_country      = Column(String(80))
    salary_range                = Column(String(30))
    willing_to_mentor           = Column(Boolean, default=False)
    linkedin_profile            = Column(Text)
    created_at                  = Column(TIMESTAMP(timezone=True), default=datetime.utcnow)
    created_by                  = Column(UUID(as_uuid=True), ForeignKey("admin.users.id"), nullable=True)
    updated_at                  = Column(TIMESTAMP(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)
    updated_by                  = Column(UUID(as_uuid=True), ForeignKey("admin.users.id"), nullable=True)

    calls = relationship("AlumniCall", back_populates="alumni")


class AlumniCall(Base):
    __tablename__ = "calls"
    __table_args__ = {"schema": "alumni_call"}

    id                  = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    call_id             = Column(String(80), unique=True, nullable=False, index=True)
    twilio_sid          = Column(String(80))
    phone_number        = Column(String(20), nullable=False)
    alumni_id           = Column(UUID(as_uuid=True), ForeignKey("alumni.profiles.id"), nullable=True)
    status              = Column(String(30), nullable=False, default="initiated")
    attempt_number      = Column(Integer, default=1)
    started_at          = Column(TIMESTAMP(timezone=True))
    ended_at            = Column(TIMESTAMP(timezone=True))
    duration_seconds    = Column(Integer)
    recording_url       = Column(Text)
    follow_up_required  = Column(Boolean, default=False)
    notes               = Column(Text)
    created_at          = Column(TIMESTAMP(timezone=True), default=datetime.utcnow)
    created_by          = Column(UUID(as_uuid=True), ForeignKey("admin.users.id"), nullable=True)
    updated_at          = Column(TIMESTAMP(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)
    updated_by          = Column(UUID(as_uuid=True), ForeignKey("admin.users.id"), nullable=True)

    alumni      = relationship("AlumniProfile", back_populates="calls")
    transcript  = relationship("AlumniTranscript", back_populates="call", uselist=False)
    follow_ups  = relationship("AlumniFollowUp", back_populates="call")


class AlumniTranscript(Base):
    __tablename__ = "transcripts"
    __table_args__ = {"schema": "alumni_call"}

    id                  = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    call_id_ref         = Column(UUID(as_uuid=True), ForeignKey("alumni_call.calls.id", ondelete="CASCADE"), nullable=False)
    full_transcript     = Column(Text)
    conversation_json   = Column(JSONB)
    total_turns         = Column(Integer, default=0)
    created_at          = Column(TIMESTAMP(timezone=True), default=datetime.utcnow)

    call = relationship("AlumniCall", back_populates="transcript")


class AlumniFollowUp(Base):
    __tablename__ = "follow_ups"
    __table_args__ = {"schema": "alumni_call"}

    id              = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    call_id_ref     = Column(UUID(as_uuid=True), ForeignKey("alumni_call.calls.id", ondelete="CASCADE"), nullable=False)
    scheduled_at    = Column(TIMESTAMP(timezone=True), nullable=False)
    reason          = Column(Text)
    completed       = Column(Boolean, default=False)
    completed_at    = Column(TIMESTAMP(timezone=True))
    created_at      = Column(TIMESTAMP(timezone=True), default=datetime.utcnow)
    created_by      = Column(UUID(as_uuid=True), ForeignKey("admin.users.id"), nullable=True)
    updated_at      = Column(TIMESTAMP(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)
    updated_by      = Column(UUID(as_uuid=True), ForeignKey("admin.users.id"), nullable=True)

    call = relationship("AlumniCall", back_populates="follow_ups")
