# models/agent_creator.py
# Pydantic input models used by the creator and semantic search tools.
# All comments and field descriptions are in English.

from pydantic import BaseModel, Field
from typing import List,Optional

class ProfileInput(BaseModel):
    """
    Input schema for creating/saving a user profile.
    Required fields: full_name, headline, summary, skills.
    """
    full_name: str = Field(description="User's full name")
    headline: str = Field(description="A short professional headline, e.g., 'Software Engineer at Company X'")
    summary: str = Field(description="A brief summary of the user's experience, expertise, and goals")
    skills: List[str] = Field(description="A list of the user's key skills, e.g., ['Python', 'SQL', 'Data Analysis']")


