from sqlalchemy import Column, ForeignKey, Integer, String, Table

from app.models import Base

org_members = Table(
    "org_members",
    Base.metadata,
    Column("org_id", Integer, ForeignKey("orgs.id"), primary_key=True),
    Column("user_id", Integer, ForeignKey("users.id"), primary_key=True),
    Column("role", String(16), nullable=False, server_default="member"),
)
