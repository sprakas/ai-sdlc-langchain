from app.tools.jira_tool import create_jira_ticket


def run_jira_agent(tasks: str):

    tickets = []

    lines = tasks.split("\n")

    for line in lines:
        if line.strip() == "":
            continue

        ticket = create_jira_ticket.invoke({"title": line, "description": line})

        tickets.append(ticket["ticket_id"])

    return tickets
