from sqlalchemy import Column, String, DateTime, ForeignKey, Table, Boolean
from sqlalchemy.orm import relationship
from database import Base
import uuid, datetime

def new_uuid():
    return str(uuid.uuid4())

shared_notes = Table(
    "shared_notes", Base.metadata,
    Column("user_id", String, ForeignKey("users.id")),
    Column("note_id", String, ForeignKey("notes.id"))
)

class User(Base):
    __tablename__ = "users"
    id = Column(String, primary_key=True, default=new_uuid)
    email = Column(String, unique=True, nullable=False, index=True)
    hashed_password = Column(String, nullable=False)
    notes = relationship("Note", back_populates="owner", cascade="all, delete-orphan")
    shared_notes = relationship("Note", secondary=shared_notes, back_populates="shared_with")

class Note(Base):
    __tablename__ = "notes"
    id = Column(String, primary_key=True, default=new_uuid)
    title = Column(String, nullable=False)
    content = Column(String, nullable=False)
    is_pinned = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow,
                        onupdate=datetime.datetime.utcnow)
    owner_id = Column(String, ForeignKey("users.id"), nullable=False)
    owner = relationship("User", back_populates="notes")
    shared_with = relationship("User", secondary=shared_notes,
                               back_populates="shared_notes")