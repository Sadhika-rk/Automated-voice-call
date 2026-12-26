"""
models/admission.py
-------------------
SQLAlchemy ORM models for admission and admission_call schemas.
These map Python classes to PostgreSQL tables.
"""
import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, Integer, Numeric, Boolean,
    Text, ARRAY, ForeignKey, TIMESTAMP
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from app.config.database import Base


class AdmissionEnquiry(Base):
    __tablename__ = "enquiries"
    __table_args__ = {"schema": "admission"}

    id                  = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    phone_number        = Column(String(20), nullable=False, index=True)
    name                = Column(String(100))
    email               = Column(String(150))
    entrance_rank       = Column(Integer)
    marks_12th          = Column(Numeric(5, 2))
    board               = Column(String(80))
    preferred_course    = Column(String(100))
    alternate_course    = Column(String(100))
    student_category    = Column(String(20))
    eligible            = Column(Boolean)
    questions_asked     = Column(ARRAY(Text))
    follow_up_required  = Column(Boolean, default=False)
    follow_up_notes     = Column(Text)
    status              = Column(String(30), default="pending")
    created_at          = Column(TIMESTAMP(timezone=True), default=datetime.utcnow)
    created_by          = Column(UUID(as_uuid=True), ForeignKey("admin.users.id"), nullable=True)
    updated_at          = Column(TIMESTAMP(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)
    updated_by          = Column(UUID(as_uuid=True), ForeignKey("admin.users.id"), nullable=True)

    # Relationship to calls
    calls = relationship("AdmissionCall", back_populates="enquiry")


class AdmissionCall(Base):
    __tablename__ = "calls"
    __table_args__ = {"schema": "admission_call"}

    id                  = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    call_id             = Column(String(80), unique=True, nullable=False, index=True)
    twilio_sid          = Column(String(80))
    phone_number        = Column(String(20), nullable=False)
    enquiry_id          = Column(UUID(as_uuid=True), ForeignKey("admission.enquiries.id"), nullable=True)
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

    # Relationships
    enquiry     = relationship("AdmissionEnquiry", back_populates="calls")
    transcript  = relationship("AdmissionTranscript", back_populates="call", uselist=False)
    follow_ups  = relationship("AdmissionFollowUp", back_populates="call")


class AdmissionTranscript(Base):
    __tablename__ = "transcripts"
    __table_args__ = {"schema": "admission_call"}

    id                  = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    call_id_ref         = Column(UUID(as_uuid=True), ForeignKey("admission_call.calls.id", ondelete="CASCADE"), nullable=False)
    full_transcript     = Column(Text)
    conversation_json   = Column(JSONB)
    total_turns         = Column(Integer, default=0)
    created_at          = Column(TIMESTAMP(timezone=True), default=datetime.utcnow)

    call = relationship("AdmissionCall", back_populates="transcript")


class AdmissionFollowUp(Base):
    __tablename__ = "follow_ups"
    __table_args__ = {"schema": "admission_call"}

    id              = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    call_id_ref     = Column(UUID(as_uuid=True), ForeignKey("admission_call.calls.id", ondelete="CASCADE"), nullable=False)
    scheduled_at    = Column(TIMESTAMP(timezone=True), nullable=False)
    reason          = Column(Text)
    completed       = Column(Boolean, default=False)
    completed_at    = Column(TIMESTAMP(timezone=True))
    created_at      = Column(TIMESTAMP(timezone=True), default=datetime.utcnow)
    created_by      = Column(UUID(as_uuid=True), ForeignKey("admin.users.id"), nullable=True)
    updated_at      = Column(TIMESTAMP(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)
    updated_by      = Column(UUID(as_uuid=True), ForeignKey("admin.users.id"), nullable=True)

    call = relationship("AdmissionCall", back_populates="follow_ups")
