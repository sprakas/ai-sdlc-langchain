from langchain_core.prompts import ChatPromptTemplate

from app.models.llm import llm
from app.utils.chain_runner import run_chain


prompt = ChatPromptTemplate.from_template(
    """
You are a Principal Software Architect.

Requirements:
{requirements}

Engineering Standards:
{context}

Generate:
1. High Level Architecture
2. APIs
3. DB Design
4. Event Flow
5. Security Design
6. Scalability Strategy
7. Deployment Architecture
"""
)


chain = prompt | llm


def run_architect_agent(
    requirements: str,
    context: str,
    stream_callback=None,
) -> str:
    return run_chain(
        chain, {"requirements": requirements, "context": context}, stream_callback
    )
