from pydantic import BaseModel, ConfigDict
from typing import Optional

class ResidentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str; name: str; facility: str; room: str; status: str

class SuggestionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str; assessment_id: str; title: str; summary: str; rationale: str
    source_reference: str; review_role: str; status: str; missing_info: str

class TaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str; suggestion_id: str; title: str; assignee: str; priority: str; status: str

class ReviewRequest(BaseModel):
    decision: str
    reviewer: str = "Demo Reviewer"
    edited_title: Optional[str] = None
