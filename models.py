from pydantic import BaseModel
from typing import List, Dict


class Request(BaseModel):
    id: str
    category: str
    required_skills: List[str]

class Agent(BaseModel):
    id: str
    name: str
    skills: List[str]
    resolved_categories: Dict[str, int] = {}  ## example:- "tech_support": 5 / "billing": 2
    active_tickets: int = 0
    is_available: bool = True 