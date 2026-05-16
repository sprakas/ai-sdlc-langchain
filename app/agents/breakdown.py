from langchain_core.prompts import ChatPromptTemplate

from app.models.llm import llm
from app.utils.chain_runner import run_chain


prompt = ChatPromptTemplate.from_template(
    """
You are an Engineering Manager. Break each user story below into concrete dev tasks.

Rules:
- For EACH user story output EXACTLY this block:

  ### US-N: <story title (copy from input)>
  - **Backend**: <task> | <task> | ...
  - **Frontend**: <task> | <task> | ...
  - **QA**: <test scenario 1> | <test scenario 2> | ...
  - **DevOps**: <infra/pipeline task> (or "None" if not applicable)

- Do NOT restate story descriptions, ACs, or technical notes from the input.
- Do NOT add headers, summaries, or any text outside the per-story blocks.
- Keep each task concise (5-10 words).

User Stories:
{stories}
"""
)


chain = prompt | llm


def run_breakdown_agent(stories: str, stream_callback=None) -> str:
    return run_chain(chain, {"stories": stories}, stream_callback)
