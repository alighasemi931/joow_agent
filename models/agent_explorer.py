from pydantic import BaseModel,Field
from typing import List,Optional
class ExportInput(BaseModel):
    full_name: str = Field(description="Full name of the user whose profile should be exported")

  
class ProfileSearchInput(BaseModel):
    query: str = Field(description="Natural language question or search query about profiles")
    
class SemanticSearchInput(BaseModel):
    """
    Input schema for running a semantic search over a subset of candidates.
    - query: the topic or skill to search for.
    - candidate_names: list of candidate full names to restrict the search.
    """
    query: str = Field(..., description="Topic or skill to search for, e.g., 'experience with cloud services'")
    candidate_names: List[str] = Field(..., description="List of candidate full names to restrict the semantic search to")

class SQLSearchInput(BaseModel):
    role: Optional[str] = Field(None, description="Role or job title of the candidate, e.g., 'Senior Engineer'")
    location: Optional[str] = Field(None, description="Work location or city of the candidate")
    exclude_projects: Optional[List[str]] = Field(None, description="List of project names to exclude candidates associated with")