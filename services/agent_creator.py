from models.model import Profile, Skill
from databases.database import SessionLocal
import json
from sqlalchemy.orm import Session
from langchain_core.tools import tool
from models.agent_creator import ProfileInput

# Step 2: Define the actual function that will be used as a tool.
# The @tool decorator from LangChain automatically exposes this function as a tool the LLM can call.
@tool(args_schema=ProfileInput)
def save_profile(full_name: str, headline: str, summary: str, skills: list[str]) -> str:
    """
    Save the collected profile information to the database.
    Only call this function when you have gathered all required fields (full_name, headline, summary, skills).
    """
    try:
        db: Session = SessionLocal()
        
        
        new_profile = Profile(
            full_name=full_name,
            headline=headline,
            summary=summary
        )
        skill_objects = [Skill(name=skill_name) for skill_name in skills]
        new_profile.skills = skill_objects
        db.add(new_profile)
        db.commit()
        db.refresh(new_profile)
        
        return f"Profile for '{full_name}' successfully saved to the database."
    except Exception as e:
        return f"Error saving profile: {e}"
    finally:
        db.close()

# List of tools provided to the creator agent
creator_tools = [save_profile]