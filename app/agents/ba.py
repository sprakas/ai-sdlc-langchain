from langchain_core.prompts import ChatPromptTemplate

from app.models.llm import llm
from app.utils.chain_runner import run_chain


prompt = ChatPromptTemplate.from_template(
    """
You are a Business Analyst. Based on the architecture below, produce a structured backlog.

Rules:
- Identify 3-5 user stories directly derived from the architecture.
- For EACH user story output EXACTLY this block (no extra prose between stories):

  ## US-N: <short title>
  **As a** <role>, **I want** <goal>, **so that** <benefit>.

  **Acceptance Criteria** (3-4 items specific to THIS story only):
  - AC1: ...
  - AC2: ...
  - AC3: ...

  **Technical Notes** (implementation details for THIS story, referencing the architecture):
  - ...

- Do NOT add a global introduction, summary, or repeat any story content outside its block.
- Do NOT include a separate "Epic" section; embed the epic name as a heading above the stories.

Architecture:
{architecture}
"""
)


chain = prompt | llm


def run_ba_agent(architecture: str, stream_callback=None) -> str:
    return run_chain(chain, {"architecture": architecture}, stream_callback)
