from pydantic import BaseModel
from typing import List


class WorkflowState(BaseModel):
    feature: str

    requirements: str = ""
    architecture: str = ""

    security_score: int = 0
    security_feedback: str = ""

    qa_score: int = 0
    qa_feedback: str = ""

    approved: bool = False

    stories: str = ""

    tasks: List[str] = []

    estimates: str = ""

    jira_ids: List[str] = []