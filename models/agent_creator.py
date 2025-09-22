# agent_creator.py
from pydantic import BaseModel,Field
class ProfileInput(BaseModel):
    full_name: str = Field(description="User's full name")
    headline: str = Field(description="A short professional headline, e.g., 'Software Engineer at Company X'")
    summary: str = Field(description="A brief summary of the user's experience, expertise, and goals")
    skills: list[str] = Field(description="A list of the user's key skills, e.g., ['Python', 'SQL', 'Data Analysis']")
