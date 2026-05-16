# AI SDLC Langchain

Automates the software development lifecycle using LangChain agents — from a feature request to Jira tickets, with architecture review and Tech Lead approval in the loop.

**Stack:** LangChain · Ollama (llama3.1:8b) · ChromaDB · Jira · Gradio

---

## Workflow

```
Feature Request (user input)
      │
      ▼
┌─────────────────────┐
│  Input Guardrail    │  → LLM + keyword check: is this a valid software
│  (Validation)       │    feature request? Rejects gibberish / off-topic.
└─────────┬───────────┘
          │  Valid                    Invalid → ❌ Error card, stop
          ▼
┌─────────────────────┐
│  Requirements Agent │  → Functional & Non-Functional Requirements,
│  (Product Analyst)  │    Edge Cases, Risks, Dependencies, Compliance
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│  Retrieve Memory    │  → Pull past architecture patterns from ChromaDB
│  (ChromaDB)         │
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│  Architect Agent    │  → HLD, APIs, DB Design, Event Flow,
│  (Principal Arch.)  │    Security, Scalability, Deployment
└─────────┬───────────┘
          │
      ┌───┴───┐
      ▼       ▼
┌──────────┐ ┌──────────┐
│ Security │ │    QA    │  → Score out of 10 + feedback
│  Review  │ │  Review  │
└──────────┘ └──────────┘
      │           │
      └─────┬─────┘
            │  Both scores ≥ 8?
       No ──┘  (max 3 retries, feedback fed back to Architect)
       Yes
            │
            ▼
┌─────────────────────┐
│  Tech Lead Approval │  → Manual approve / reject via UI button
└─────────┬───────────┘
          │  Approved              Rejected → ❌ Error card, stop
          ▼
┌─────────────────────┐
│   Save to Memory    │  → Store architecture in ChromaDB
│   (ChromaDB)        │
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│     BA Agent        │  → Per-story: Epic, User Stories (US-N),
│ (Business Analyst)  │    Story-specific ACs + Technical Notes
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│  Breakdown Agent    │  → Per-story: Backend / Frontend / QA / DevOps
│  (Eng. Manager)     │    tasks (no restatement of story content)
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│  Estimation Agent   │  → Story points table per story + grand total
│  (Scrum Expert)     │    (Fibonacci: 1,2,3,5,8,13)
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│  Jira Approval      │  → Manual approve / skip via UI button
└─────────┬───────────┘
          │  Approved              Skipped → ⏭️ Jira Skipped card
          ▼
┌─────────────────────┐
│    Jira Agent       │  → Creates Jira tickets for every task
└─────────┬───────────┘
          │
          ▼
      🎉 Completed

──────────────────────────────────────────
⏹ Stop button available at any checkpoint
──────────────────────────────────────────
```

---

## Prerequisites

- [Ollama](https://ollama.com) running locally with `llama3.1:8b` pulled
- A Jira account with an API token

```bash
ollama pull llama3.1:8b
```

---

## Setup

```bash
# 1. Clone and enter the project
git clone <repo-url>
cd ai-sdlc-langchain

# 2. Copy and fill in environment variables
cp .env.example .env

# 3. Install dependencies
make install
```

### `.env` values

| Variable | Description |
|---|---|
| `JIRA_SERVER` | e.g. `https://your-domain.atlassian.net` |
| `JIRA_EMAIL` | Your Atlassian account email |
| `JIRA_API_TOKEN` | API token from https://id.atlassian.com/manage-profile/security/api-tokens |
| `JIRA_PROJECT_KEY` | Project key, e.g. `PAY` |

---

## Run

```bash
make run
```

Opens the Gradio UI at **http://127.0.0.1:7860**.

1. Enter a feature request in the text box
2. Click **Run AI Workflow**
3. Watch each stage stream in real time
4. When prompted, click **Approve Architecture** or **Reject Architecture**

---

## Makefile targets

| Command | Description |
|---|---|
| `make install` | Install dependencies via uv |
| `make run` | Launch the Gradio UI |
| `make lint` | Run ruff linter |
| `make format` | Format code with ruff |
| `make clean` | Remove `__pycache__` and `.pyc` files |
| `make clean-db` | Delete the local ChromaDB vector store |
