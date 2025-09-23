# services/agent_explorer.py
import json
from models.model import Profile
from databases.database import SessionLocal
from langchain_core.tools import tool
from models.agent_explorer import ExportInput, ProfileSearchInput, SQLSearchInput, SemanticSearchInput
from typing import List, Optional
from langchain_tavily import TavilySearch
from services.rag_service import get_rag_chain
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from langchain_core.documents import Document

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



@tool(args_schema=SQLSearchInput)
def structured_sql_search(role: Optional[str] = None, location: Optional[str] = None, exclude_projects: Optional[List[str]] = None) -> List[str]:
    """
    Filter users by structured criteria such as role, location, or projects they were not part of.
    Returns a list of full names of matching candidates.
    """
    db = SessionLocal()
    try:
        query = db.query(Profile)
        if role:
            query = query.filter(Profile.headline.ilike(f"%{role}%"))
        # Note: this code assumes `location` and `projects` fields exist on Profile.
        if location:
            query = query.filter(Profile.location == location)
        if exclude_projects:
            for project in exclude_projects:
                query = query.filter(not_(Profile.projects.contains(project)))
        
        results = query.all()
        return [p.full_name for p in results]
    finally:
        db.close()


@tool(args_schema=SemanticSearchInput)
def semantic_search_on_subset(query: str, candidate_names: List[str]) -> str:
    """
    Perform a semantic (RAG) search over a specified subset of profiles.
    Returns a short summarizing string containing the most relevant context.
    """
    db = SessionLocal()
    try:
        if not candidate_names:
            return "No candidate names were provided for semantic search."
        
        query_obj = db.query(Profile).filter(Profile.full_name.in_(candidate_names))
        profiles = query_obj.all()
        
        if not profiles:
            return "None of the specified candidates were found in the database."

        documents = [
            Document(
                page_content=(
                    f"Name: {p.full_name}\n"
                    f"Title: {p.headline}\n"
                    f"Summary: {p.summary}\n"
                    f"Skills: {', '.join([s.name for s in p.skills]) if getattr(p, 'skills', None) else p.skills}"
                ),
                metadata={"full_name": p.full_name}
            )
            for p in profiles
        ]
        
        embeddings = OpenAIEmbeddings()
        vector_store = FAISS.from_documents(documents, embeddings)
        
        # Run a similarity search and return the top-k context snippets
        results = vector_store.similarity_search(query, k=3)
        context = "\n---\n".join([doc.page_content for doc in results])
        
        if not context:
            return "No relevant information was found in the specified profiles."
            
        return f"Semantic search results:\n{context}"
    finally:
        db.close()


# List of all tools available to the explorer agent
explorer_tools = [profile_search_tool, web_search_tool, export_profile]
