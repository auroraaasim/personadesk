# agent.py
import json
from typing import Dict, Any, List

from openai import OpenAI

from tools import (
    create_task,
    list_tasks,
    complete_task,
    task_insights,
    summarize_notes,
)


def init_client() -> OpenAI:
    """
    Initialize the OpenAI client.
    Make sure OPENAI_API_KEY is set in your environment.
    """
    return OpenAI()


SYSTEM_PROMPT = """
You are PersonaDesk, a personal AI assistant that can:
- Manage tasks via tools:
  - create_task(title, priority, due_date)
  - list_tasks(include_completed)
  - complete_task(task_id)
  - task_insights()
- Summarize and structure notes via:
  - summarize_notes(notes)

Behave like a smart, reliable assistant for a busy knowledge worker.
Keep answers concise and practical.
When you use tools, briefly explain what you did in user-friendly language.
"""


def call_llm(system_prompt: str, messages: List[Dict[str, str]], client: OpenAI) -> str:
    """
    Basic wrapper around the OpenAI chat completion API.
    """
    response = client.chat.completions.create(
        model="gpt-4o-mini",  # you can change this to another available model
        messages=[{"role": "system", "content": system_prompt}] + messages,
        temperature=0.2,
    )
    return response.choices[0].message.content


def route_and_respond(user_message: str, client: OpenAI) -> str:
    """
    Very lightweight "agent":
    1. Ask the LLM how to handle the message (which tool, if any).
    2. Execute the tool (Python function).
    3. Return a natural language response.
    """

    planner_prompt = f"""
User message: {user_message}

Decide if you need to call a tool.

Reply ONLY in valid JSON with fields:
- "action": one of ["chat", "create_task", "list_tasks", "complete_task", "task_insights", "summarize_notes"]
- "params": object of parameters for the action

Examples:
{{"action": "chat", "params": {{"response": "Small talk answer here"}}}}
{{"action": "create_task", "params": {{"title": "Finish report", "priority": "high", "due_date": "2025-11-30"}}}}
{{"action": "complete_task", "params": {{"task_id": 3}}}}
{{"action": "summarize_notes", "params": {{"notes": "paste the user's notes here"}}}}
"""

    planner_response = call_llm(
        SYSTEM_PROMPT,
        [{"role": "user", "content": planner_prompt}],
        client,
    )

    try:
        plan = json.loads(planner_response)
    except Exception:
        # If parsing fails, just fall back to simple chat.
        return call_llm(
            SYSTEM_PROMPT,
            [{"role": "user", "content": user_message}],
            client,
        )

    action = plan.get("action", "chat")
    params: Dict[str, Any] = plan.get("params", {})

    # ---- Tool execution layer ----
    if action == "create_task":
        task = create_task(
            title=params.get("title", "Untitled task"),
            priority=params.get("priority", "medium"),
            due_date=params.get("due_date"),
        )
        return (
            f"Got it! I created a new task #{task['id']}: \"{task['title']}\" "
            f"with priority **{task['priority']}**."
        )

    if action == "list_tasks":
        tasks = list_tasks(include_completed=params.get("include_completed", True))
        if not tasks:
            return "You don’t have any tasks yet. Try saying something like: `Add a task to finish my report tomorrow`."
        lines = []
        for t in tasks:
            status = "✅" if t["completed"] else "⬜"
            due = f" (due: {t['due_date']})" if t["due_date"] else ""
            lines.append(
                f"{status} **#{t['id']}** – {t['title']} "
                f"(priority: {t['priority']}){due}"
            )
        return "Here are your tasks:\n\n" + "\n".join(lines)

    if action == "complete_task":
        task = complete_task(task_id=params.get("task_id", -1))
        if task:
            return f"Nice! I marked task **#{task['id']} – {task['title']}** as completed. ✅"
        return "I couldn’t find a task with that ID. Try listing tasks first."

    if action == "task_insights":
        stats = task_insights()
        return (
            f"Here are your task insights:\n"
            f"- Total tasks: **{stats['total_tasks']}**\n"
            f"- Completed: **{stats['completed_tasks']}**\n"
            f"- Open: **{stats['open_tasks']}**\n"
            f"- By priority: `{stats['by_priority']}`"
        )

    if action == "summarize_notes":
        notes = params.get("notes", "")
        result = summarize_notes(
            notes,
            llm=lambda p: call_llm(
                SYSTEM_PROMPT,
                [{"role": "user", "content": p}],
                client,
            ),
        )
        return f"Here’s your summary and action items:\n\n{result['summary']}"

    # Default: just chat.
    return call_llm(
        SYSTEM_PROMPT,
        [{"role": "user", "content": user_message}],
        client,
    )
