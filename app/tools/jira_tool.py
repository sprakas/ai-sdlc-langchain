import os

from jira import JIRA

from langchain.tools import tool

from dotenv import load_dotenv

load_dotenv()

jira_client = JIRA(
    server=os.environ["JIRA_SERVER"],
    basic_auth=(os.environ["JIRA_EMAIL"], os.environ["JIRA_API_TOKEN"]),
)


@tool
def create_jira_ticket(title: str, description: str):
    """Create a Jira ticket with the given title and description."""
    issue = jira_client.create_issue(
        project=os.environ["JIRA_PROJECT_KEY"],
        summary=title,
        description=description,
        issuetype={"name": "Story"},
    )

    return {"ticket_id": issue.key}
