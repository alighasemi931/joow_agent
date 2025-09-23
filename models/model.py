# models/model.py (correct and complete version)

from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
from pydantic import BaseModel, ConfigDict
from typing import List

# ---------------------------------------------------------------------------
# PART 1: SQLAlchemy models (define database schema)
# These classes inherit from Base.
# ---------------------------------------------------------------------------

Base = declarative_base()

class Profile(Base):
    __tablename__ = 'profiles'
    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, index=True)
    headline = Column(String)
    summary = Column(Text)
    # relationship with Skill
    skills = relationship("Skill", back_populates="profile", cascade="all, delete-orphan")

class Skill(Base):
    __tablename__ = 'skills'
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    profile_id = Column(Integer, ForeignKey('profiles.id'))
    # inverse relationship to Profile
    profile = relationship("Profile", back_populates="skills")

class Session(Base):
    __tablename__ = 'sessions'
    id = Column(Integer, primary_key=True)
    mode = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    # relationship with Message
    messages = relationship("Message", back_populates="session", cascade="all, delete-orphan")

class Message(Base):
    __tablename__ = 'messages'
    id = Column(Integer, primary_key=True)
    session_id = Column(Integer, ForeignKey('sessions.id'), nullable=False)
    role = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    # inverse relationship to Session
    session = relationship("Session", back_populates="messages")


# ---------------------------------------------------------------------------
# PART 2: Pydantic models (for validation and data transfer)
# These classes inherit from BaseModel.
# Do not use Column or relationship in these classes.
# ---------------------------------------------------------------------------

class SkillData(BaseModel):
    name: str

class ProfileData(BaseModel):
    full_name: str
    headline: str
    summary: str
    skills: List[SkillData]

    # Allow Pydantic to build models from SQLAlchemy objects
    model_config = ConfigDict(from_attributes=True)

class MessageData(BaseModel):
    id: int
    role: str
    content: str
    timestamp: datetime

    model_config = ConfigDict(from_attributes=True)

class SessionData(BaseModel):
    id: int
    mode: str
    created_at: datetime
    messages: List[MessageData]  # relationship expressed as a list of another model

    model_config = ConfigDict(from_attributes=True)