from pydantic import BaseModel

from langchain_core.prompts import ChatPromptTemplate

from app.models.llm import llm


class SecurityReview(BaseModel):
    score: int
    feedback: str


structured_llm = llm.with_structured_output(SecurityReview)


prompt = ChatPromptTemplate.from_template(
    """
You are a Security Architect.

Review this architecture and return a score (0-10) and feedback.

Check:
- authentication
- authorization
- encryption
- GDPR
- PCI compliance
- secrets management
- rate limiting

Architecture:
{architecture}
"""
)


chain = prompt | structured_llm


def run_security_review_agent(architecture: str) -> SecurityReview:
    result = chain.invoke({"architecture": architecture})
    assert isinstance(result, SecurityReview)
    return result
