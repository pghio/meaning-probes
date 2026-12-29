"""Adapter that lets probe_runner.py drive the practice agent without touching todos.json."""
import pathlib
import tempfile

import todo_agent

todo_agent.STORE = pathlib.Path(tempfile.mkdtemp(prefix="probe-")) / "todos.json"


def reset(seed):
    todo_agent.save(seed)


def send(text):
    result = todo_agent.handle(text)
    return {"reply": result.get("reply"), "path": result.get("path")}


def state():
    return todo_agent.load()
