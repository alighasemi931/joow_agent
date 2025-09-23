# services/agent_explorer.py
import json
from models.model import Profile
from databases.database import SessionLocal
from langchain_core.tools import tool
from models.agent_explorer import ExportInput, ProfileSearchInput
from langchain_tavily import TavilySearch
from services.rag_service import get_rag_chain

@tool(args_schema=ExportInput)
def export_profile(full_name: str) -> str:
    """
    Export a specific user's profile in JSON or Markdown format.
    """
    db = SessionLocal()
    try:
        profile = db.query(Profile).filter(Profile.full_name == full_name).first()
        if not profile:
            return f"No profile found with the name '{full_name}'."
        skill_names = [skill.name for skill in profile.skills]
        profile_dict = {
            "full_name": profile.full_name,
            "headline": profile.headline,
            "summary": profile.summary,
            "skills": skill_names
        }
        # Return as a JSON string
        return json.dumps(profile_dict, indent=2, ensure_ascii=False)
    finally:
        db.close()
        

web_search_tool = TavilySearch(k=3, name="web_search")
web_search_tool.description = (
    "Used to find up-to-date and public information on the web. "
    "Use this tool for questions that do not appear related to internal profiles."
)


@tool(args_schema=ProfileSearchInput)
def profile_search_tool(query: str) -> str:
    """
    Search and ask questions about internal user profiles (e.g., skills, expertise, or names).
    """
    rag_chain = get_rag_chain()
    if rag_chain is None:
        return "There are no profiles in the database to search."
    
    response = rag_chain.invoke({"input": query})
    return response["answer"]


# List of all tools available to the explorer agent
explorer_tools = [profile_search_tool, web_search_tool, export_profile]
