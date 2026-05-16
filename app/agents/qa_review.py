from pydantic import BaseModel

from langchain_core.prompts import ChatPromptTemplate

from app.models.llm import llm


class QAReview(BaseModel):
    score: int
    feedback: str


structured_llm = llm.with_structured_output(QAReview)


prompt = ChatPromptTemplate.from_template(
    """
You are a Senior QA Architect.

Review this architecture and return a score (0-10) and feedback.

Check:
- testability
- failure handling
- edge cases
- retries
- observability
- monitoring

Architecture:
{architecture}
"""
)


chain = prompt | structured_llm


def run_qa_review_agent(architecture: str) -> QAReview:
    result = chain.invoke({"architecture": architecture})
    assert isinstance(result, QAReview)
    return result
