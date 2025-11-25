# tools.py
import datetime
from typing import List, Dict, Any, Optional

# Super simple in-memory task store
TASKS: List[Dict[str, Any]] = []


def create_task(
    title: str,
    priority: str = "medium",
    due_date: Optional[str] = None,
) -> Dict[str, Any]:
    task = {
        "id": len(TASKS) + 1,
        "title": title,
        "priority": priority,
        "due_date": due_date,
        "completed": False,
        "created_at": datetime.datetime.utcnow().isoformat(),
    }
    TASKS.append(task)
    return task


def list_tasks(include_completed: bool = True) -> List[Dict[str, Any]]:
    if include_completed:
        return TASKS
    return [t for t in TASKS if not t["completed"]]


def complete_task(task_id: int) -> Optional[Dict[str, Any]]:
    for t in TASKS:
        if t["id"] == task_id:
            t["completed"] = True
            t["completed_at"] = datetime.datetime.utcnow().isoformat()
            return t
    return None


def task_insights() -> Dict[str, Any]:
    total = len(TASKS)
    completed = sum(1 for t in TASKS if t["completed"])
    by_priority: Dict[str, int] = {}
    for t in TASKS:
        p = t["priority"]
        by_priority[p] = by_priority.get(p, 0) + 1

    return {
        "total_tasks": total,
        "completed_tasks": completed,
        "open_tasks": total - completed,
        "by_priority": by_priority,
    }


def summarize_notes(notes: str, llm) -> Dict[str, str]:
    """
    notes: raw text from the user
    llm: a callable that takes a prompt string and returns a response string
    """
    prompt = f"""
You are a helpful assistant. Summarize the following notes.

Return:
1) A concise summary in 3–5 bullet points.
2) A list of action items starting with verbs.

Notes:
{notes}
"""
    summary = llm(prompt)
    return {"summary": summary}
