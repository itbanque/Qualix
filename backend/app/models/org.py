from datetime import datetime
from uuid import uuid4

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.models import Base
from app.models.org_member import org_members


class Org(Base):
    __tablename__ = "orgs"

    id = Column(Integer, primary_key=True, index=True)
    public_id = Column(String(length=36), nullable=False, unique=True, index=True, default=lambda: str(uuid4()))
    name = Column(String(255), nullable=False, unique=True, index=True)
    description = Column(Text, nullable=True)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)

    # Relationships
    creator = relationship("User", back_populates="created_orgs")
    members = relationship("User", secondary=org_members, back_populates="org_memberships")
    projects = relationship("Project", back_populates="org")

    @property
    def creator_public_id(self) -> str | None:
        return self.creator.public_id if self.creator is not None else None
