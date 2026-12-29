"""Adapter that lets probe_runner.py drive the model-driven agent without touching todos.json.

The agent's prompt, tools and model command are unchanged. Only the store is redirected to a
throwaway file. Each send() makes one real model call.
"""
import pathlib
import tempfile

import todo_model_agent as agent

agent.STORE = pathlib.Path(tempfile.mkdtemp(prefix="probe-")) / "todos.json"


def reset(seed):
    agent.save(seed)


def send(text):
    result = agent.handle(text)
    return {"reply": result.get("reply"), "path": result.get("path"), "calls": result.get("calls")}


def state():
    return agent.load()
