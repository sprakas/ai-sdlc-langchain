from langchain_core.prompts import ChatPromptTemplate
from app.models.llm import llm
from app.utils.chain_runner import run_chain


prompt = ChatPromptTemplate.from_template(
    """
You are a Senior Product Analyst.

Analyze the feature request.

Generate:
1. Functional Requirements
2. Non Functional Requirements
3. Edge Cases
4. Risks
5. Dependencies
6. Compliance Requirements

Feature:
{feature}
"""
)

# Create a chain that combines the prompt and the LLM
chain = prompt | llm


def run_requirements_agent(feature: str, stream_callback=None) -> str:
    return run_chain(chain, {"feature": feature}, stream_callback)
