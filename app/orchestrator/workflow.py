from app.schemas.state import WorkflowState

from app.memory.chroma_store import retrieve_context, save_architecture

from app.agents.requirements import run_requirements_agent

from app.agents.architect import run_architect_agent

from app.agents.security_review import run_security_review_agent

from app.agents.qa_review import run_qa_review_agent

from app.agents.ba import run_ba_agent

from app.agents.breakdown import run_breakdown_agent

from app.agents.estimation import run_estimation_agent

from app.agents.jira_agent import run_jira_agent

from app.orchestrator.events import emit_event

from typing import Callable, Optional
import threading


MAX_RETRIES = 3


class WorkflowRejectedException(Exception):
    pass


class WorkflowStoppedException(Exception):
    pass


def print_stage(title: str):
    print("\n")
    print("=" * 80)
    print(title)
    print("=" * 80)


def _stream_cb(event_callback: Optional[Callable], stage: str):
    """Returns a callback that streams tokens for a given stage."""
    if event_callback is None:
        return None

    def cb(token: str):
        event_callback({"stage": "streaming", "stage_name": stage, "message": token})

    return cb


def run_workflow(
    feature: str,
    event_callback: Optional[Callable] = None,
    approval_fn: Optional[Callable[[str], bool]] = None,
    jira_approval_fn: Optional[Callable[[str], bool]] = None,
    stop_event: Optional[threading.Event] = None,
):
    def _check_stop():
        if stop_event and stop_event.is_set():
            raise WorkflowStoppedException("Workflow stopped by user")

    state = WorkflowState(feature=feature)

    try:
        print_stage("STEP 1 - REQUIREMENTS ANALYZER AGENT")

        _check_stop()
        emit_event(event_callback, "progress", "📋 Analyzing feature requirements...")
        requirements_result = run_requirements_agent(
            feature, stream_callback=_stream_cb(event_callback, "requirements")
        )
        state.requirements = str(requirements_result)

        print(state.requirements)

        emit_event(event_callback, "requirements", state.requirements)

        print_stage("STEP 2 - RETRIEVE ORGANIZATIONAL MEMORY")

        emit_event(event_callback, "progress", "🧠 Retrieving organizational memory...")
        retrieved_context = retrieve_context(feature)

        if not retrieved_context:
            retrieved_context = """
General Engineering Standards:
- All APIs must use JWT authentication
- Use event-driven architecture
- All PII data must be encrypted
- Add observability and metrics
- Add retries with exponential backoff
"""

        print(retrieved_context)

        emit_event(event_callback, "memory", retrieved_context)

        retry_count = 0

        _check_stop()
        while retry_count < MAX_RETRIES:
            print_stage(f"STEP 3 - ARCHITECT AGENT (ATTEMPT {retry_count + 1})")

            emit_event(
                event_callback,
                "progress",
                f"🏗️ Designing architecture (attempt {retry_count + 1})...",
            )
            architecture_result = run_architect_agent(
                requirements=state.requirements,
                context=retrieved_context,
                stream_callback=_stream_cb(
                    event_callback, f"architecture_attempt_{retry_count + 1}"
                ),
            )

            state.architecture = str(architecture_result)

            print(state.architecture)

            emit_event(
                event_callback,
                f"architecture_attempt_{retry_count + 1}",
                state.architecture,
            )

            print_stage("STEP 4 - SECURITY REVIEW AGENT")

            emit_event(event_callback, "progress", "🔒 Running security review...")
            security_review = run_security_review_agent(architecture=state.architecture)

            state.security_score = security_review.score
            state.security_feedback = security_review.feedback

            print(f"Security Score: {state.security_score}")

            print(f"Security Feedback:\n{state.security_feedback}")

            emit_event(
                event_callback,
                "security_review",
                f"Score: {state.security_score}\n\n{state.security_feedback}",
            )

            print_stage("STEP 5 - QA REVIEW AGENT")

            emit_event(event_callback, "progress", "🧪 Running QA review...")
            qa_review = run_qa_review_agent(architecture=state.architecture)

            state.qa_score = qa_review.score
            state.qa_feedback = qa_review.feedback

            print(f"QA Score: {state.qa_score}")

            print(f"QA Feedback:\n{state.qa_feedback}")

            emit_event(
                event_callback,
                "qa_review",
                f"Score: {state.qa_score}\n\n{state.qa_feedback}",
            )

            security_passed = state.security_score >= 8

            qa_passed = state.qa_score >= 8

            if security_passed and qa_passed:
                print_stage("ARCHITECTURE REVIEW SUCCESSFUL")

                break

            print_stage("ARCHITECTURE REVIEW FAILED - RETRYING")

            retry_count += 1

            retrieved_context += f"""

Previous Review Feedback:

Security Feedback:
{state.security_feedback}

QA Feedback:
{state.qa_feedback}

Please improve architecture based on above feedback.
"""

        if retry_count >= MAX_RETRIES:
            raise WorkflowRejectedException("Architecture failed after max retries")

        print_stage("STEP 6 - TECH LEAD APPROVAL")

        print(state.architecture)

        emit_event(event_callback, "approval_required", state.architecture)

        if approval_fn is not None:
            approved = approval_fn(state.architecture)
        else:
            answer = input("\nApprove architecture? (y/n): ")
            approved = answer.lower() == "y"

        if not approved:
            raise WorkflowRejectedException("Rejected by Tech Lead")

        state.approved = True

        print("Architecture Approved")

        emit_event(event_callback, "approved", "Architecture approved by Tech Lead.")

        print_stage("STEP 7 - SAVE MEMORY")

        save_architecture(state.architecture)

        print("Architecture saved to ChromaDB")

        emit_event(event_callback, "memory_saved", "Architecture saved to ChromaDB.")

        print_stage("STEP 8 - BA AGENT")

        _check_stop()
        emit_event(event_callback, "progress", "📖 Writing user stories...")
        stories = run_ba_agent(
            architecture=state.architecture,
            stream_callback=_stream_cb(event_callback, "stories"),
        )

        state.stories = str(stories)

        print(state.stories)

        emit_event(event_callback, "stories", state.stories)

        print_stage("STEP 9 - TASK BREAKDOWN AGENT")

        _check_stop()
        emit_event(event_callback, "progress", "📝 Breaking down tasks...")
        tasks_output = str(
            run_breakdown_agent(
                stories=state.stories,
                stream_callback=_stream_cb(event_callback, "tasks"),
            )
        )

        print(tasks_output)

        state.tasks = [
            line.strip() for line in tasks_output.split("\n") if line.strip()
        ]

        emit_event(event_callback, "tasks", tasks_output)

        print_stage("STEP 10 - ESTIMATION AGENT")

        _check_stop()
        emit_event(event_callback, "progress", "⏱️ Estimating story points...")
        estimates = run_estimation_agent(
            tasks="\n".join(state.tasks),
            stream_callback=_stream_cb(event_callback, "estimates"),
        )

        state.estimates = str(estimates)

        print(state.estimates)

        emit_event(event_callback, "estimates", state.estimates)

        print_stage("STEP 11 - JIRA APPROVAL")

        tasks_text = "\n".join(state.tasks)

        emit_event(event_callback, "jira_approval_required", tasks_text)

        create_jira = True
        if jira_approval_fn is not None:
            create_jira = jira_approval_fn(tasks_text)

        if create_jira:
            print_stage("STEP 12 - JIRA TOOL AGENT")

            emit_event(event_callback, "progress", "🎫 Creating Jira tickets...")
            state.jira_ids = run_jira_agent(tasks=tasks_text)

            print(state.jira_ids)

            emit_event(
                event_callback, "jira", "Tickets created:\n" + "\n".join(state.jira_ids)
            )

        else:
            emit_event(
                event_callback, "jira_skipped", "Jira ticket creation was skipped."
            )

        summary = f"""
AI SDLC Workflow Completed Successfully

Feature:
{state.feature}

Security Score:
{state.security_score}

QA Score:
{state.qa_score}

JIRA Tickets:
{state.jira_ids}
"""

        print(summary)

        print_stage("WORKFLOW COMPLETED")

        emit_event(event_callback, "completed", summary)

        return state

    except WorkflowRejectedException as ex:
        print_stage("WORKFLOW FAILED")
        print(str(ex))
        emit_event(event_callback, "error", str(ex))
        raise ex

    except WorkflowStoppedException as ex:
        print_stage("WORKFLOW STOPPED")
        print(str(ex))
        emit_event(event_callback, "stopped", "Workflow was stopped by user.")
