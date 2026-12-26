"""
models/admin.py
---------------
SQLAlchemy ORM models for the admin schema.
"""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, ForeignKey, TIMESTAMP, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.config.database import Base


class Role(Base):
    __tablename__ = "roles"
    __table_args__ = {"schema": "admin"}

    id          = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    role_name   = Column(String(50), unique=True, nullable=False)
    description = Column(Text)
    created_at  = Column(TIMESTAMP(timezone=True), default=datetime.utcnow)

    users = relationship("AdminUser", back_populates="role")


class AdminUser(Base):
    __tablename__ = "users"
    __table_args__ = {"schema": "admin"}

    id              = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    full_name       = Column(String(100), nullable=False)
    email           = Column(String(150), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    role_id         = Column(UUID(as_uuid=True), ForeignKey("admin.roles.id"), nullable=True)
    is_active       = Column(Boolean, default=True)
    last_login      = Column(TIMESTAMP(timezone=True))
    created_at      = Column(TIMESTAMP(timezone=True), default=datetime.utcnow)
    created_by      = Column(UUID(as_uuid=True), ForeignKey("admin.users.id"), nullable=True)
    updated_at      = Column(TIMESTAMP(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)
    updated_by      = Column(UUID(as_uuid=True), ForeignKey("admin.users.id"), nullable=True)

    role     = relationship("Role", back_populates="users")
    sessions = relationship("AdminSession", back_populates="user")


class AdminSession(Base):
    __tablename__ = "sessions"
    __table_args__ = {"schema": "admin"}

    id          = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id     = Column(UUID(as_uuid=True), ForeignKey("admin.users.id", ondelete="CASCADE"), nullable=False)
    token       = Column(Text, unique=True, nullable=False, index=True)
    ip_address  = Column(String(45))
    user_agent  = Column(Text)
    expires_at  = Column(TIMESTAMP(timezone=True), nullable=False)
    created_at  = Column(TIMESTAMP(timezone=True), default=datetime.utcnow)

    user = relationship("AdminUser", back_populates="sessions")
