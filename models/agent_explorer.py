from pydantic import BaseModel,Field

class ExportInput(BaseModel):
    full_name: str = Field(description="Full name of the user whose profile should be exported")

  
class ProfileSearchInput(BaseModel):
    query: str = Field(description="Natural language question or search query about profiles")