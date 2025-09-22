# models.py
from sqlalchemy import Column, Integer, String, Text
from sqlalchemy.ext.declarative import declarative_base
from pydantic import BaseModel,Field

Base = declarative_base()

class Profile(Base):
    __tablename__ = 'profiles'
    id = Column(Integer, primary_key=True)
    full_name = Column(String)
    headline = Column(String)
    summary = Column(Text)
    skills = Column(Text)

class ExportInput(BaseModel):
    full_name: str = Field(description="Full name of the user whose profile should be exported")