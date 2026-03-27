from datetime import datetime
from uuid import uuid4

from sqlalchemy import Boolean, Column, DateTime, Integer, String, UniqueConstraint
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class User(Base):
    __tablename__ = "users"
    __table_args__ = (UniqueConstraint("email", name="uq_user_email"),)

    id = Column(Integer, primary_key=True, index=True)
    public_id = Column(String(length=36), nullable=False, unique=True, index=True, default=lambda: str(uuid4()))
    email = Column(String(length=320), nullable=False, unique=True, index=True)
    full_name = Column(String(length=255), nullable=True)
    hashed_password = Column(String(length=255), nullable=True)
    is_active = Column(Boolean, default=True)
    oauth_provider = Column(String(length=64), nullable=True)
    oauth_sub = Column(String(length=128), nullable=True, index=True)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)

    # Relationships
    created_orgs = relationship("Org", back_populates="creator")
    org_memberships = relationship("Org", secondary="org_members", back_populates="members")
