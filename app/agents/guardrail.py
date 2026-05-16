from pydantic import BaseModel
from langchain_core.prompts import ChatPromptTemplate

from app.models.llm import llm


class _FeatureValidation(BaseModel):
    is_valid: bool
    reason: str


_prompt = ChatPromptTemplate.from_template(
    """You validate input for an AI-powered software SDLC automation tool.
Decide if the following text is a valid software feature or application request.

Valid examples (all of these are VALID):
- "Add user authentication with OAuth2"
- "Build a payment integration"
- "Create an e-commerce application for a dairy business"
- "Build a mobile app for food delivery"
- "Develop an inventory management system"
- "Create a booking platform for hotels"
- "Build a CRM for small businesses"

Invalid examples (only clearly non-software inputs are INVALID):
- "hello"
- "what is AI?"
- "lkjhgfd"
- "the weather is nice today"
- Single words with no context

Input: {input}

Be GENEROUS: if the text mentions building, creating, developing, or designing any kind
of application, system, platform, or feature — mark it as valid.
Return is_valid=true unless the input is clearly gibberish or completely unrelated to software.
Return a short reason explaining your decision."""
)

_chain = _prompt | llm.with_structured_output(_FeatureValidation)


import re


_SOFTWARE_KEYWORDS = re.compile(
    r"\b(create|build|develop|design|implement|make|add|integrate|system|app|"
    r"application|platform|website|service|api|feature|portal|dashboard|tool|"
    r"software|module|plugin|bot|workflow|automation|manage|track|monitor)\b",
    re.IGNORECASE,
)


def validate_feature(text: str) -> tuple[bool, str]:
    """Return (is_valid, reason). Fails open on LLM errors."""
    stripped = text.strip()
    if len(stripped) < 10:
        return False, "Input is too short. Please describe your feature in more detail."
    # Fast path: obvious software-related request — skip LLM call
    if _SOFTWARE_KEYWORDS.search(stripped):
        return True, ""
    try:
        result = _chain.invoke({"input": stripped})
        assert isinstance(result, _FeatureValidation)
        return result.is_valid, result.reason
    except Exception:
        return True, ""  # fail open — never block on LLM errors
