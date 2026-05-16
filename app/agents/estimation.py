from langchain_core.prompts import ChatPromptTemplate

from app.models.llm import llm
from app.utils.chain_runner import run_chain


prompt = ChatPromptTemplate.from_template(
    """
You are a Scrum Planning Expert. Add story-point estimates to the task list below.

Rules:
- For EACH story block output EXACTLY this structure:

  ### US-N: <story title (copy from input)>
  | Area | Task | Points | Rationale |
  |------|------|--------|----------|
  | Backend | <task> | N | <one-line reason> |
  | Frontend | <task> | N | <one-line reason> |
  | QA | <task> | N | <one-line reason> |
  | DevOps | <task> | N | <one-line reason> |
  **Story Total: N pts**

- Use Fibonacci: 1, 2, 3, 5, 8, 13.
- Do NOT restate tasks in prose. Only fill the table.
- Do NOT add a preamble, methodology explanation, or closing summary.
- End with: **Grand Total: N story points**

Tasks:
{tasks}
"""
)


chain = prompt | llm


def run_estimation_agent(tasks: str, stream_callback=None) -> str:
    return run_chain(chain, {"tasks": tasks}, stream_callback)
