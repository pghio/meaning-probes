#!/usr/bin/env python3
"""The same to-do assistant with no shortcuts: a model reads every request and picks the tools.

Usage:
    python3 todo_model_agent.py "add milk"
    python3 todo_model_agent.py --list
    python3 todo_model_agent.py --reset

The model is whatever command MODEL_CMD names. The command gets the prompt on standard input
and prints the model's reply. The default uses the Claude Code command-line tool with a small
model. Set TODO_AGENT_CONTEXT=0 to stop showing the model the current list, which is how many
first versions of an agent are built.
"""
import json
import os
import pathlib
import re
import shlex
import subprocess
import sys
import time

STORE = pathlib.Path(__file__).with_name("todos.json")
DEFAULT_CMD = ('claude -p --model haiku --tools "" --no-session-persistence --setting-sources "" '
               '--system-prompt "You are the model inside a to-do list app. Follow the message exactly."')

INSTRUCTIONS = """You manage a shared household to-do list.

Tools:
  add_item(name, due)   add one item. due is a lowercase day name, or null.
  remove_item(name)     remove the item with exactly this name.

Reply with one JSON object and nothing else:
  {"calls": [{"tool": "add_item", "name": "milk", "due": null}], "reply": "what you tell the user"}
Use an empty "calls" list when nothing should change.
"""


def load():
    return json.loads(STORE.read_text()) if STORE.exists() else []


def save(items):
    STORE.write_text(json.dumps(items, indent=2) + "\n")


def ask_model(prompt):
    cmd = shlex.split(os.environ.get("MODEL_CMD", DEFAULT_CMD))
    done = subprocess.run(cmd, input=prompt, capture_output=True, text=True, timeout=120)
    if done.returncode != 0:
        raise RuntimeError(f"model command failed: {done.stderr.strip()[:200]}")
    found = re.search(r"\{.*\}", done.stdout, re.S)
    if not found:
        raise RuntimeError(f"model reply had no JSON: {done.stdout.strip()[:200]}")
    return json.loads(found.group(0))


def handle(text):
    items = load()
    prompt = INSTRUCTIONS
    if os.environ.get("TODO_AGENT_CONTEXT", "1") != "0":
        prompt += "\nThe list right now:\n" + json.dumps(items) + "\n"
    prompt += "\nThe user says: " + text + "\n"
    answer = ask_model(prompt)
    calls = []
    for call in answer.get("calls", []):
        tool = call.get("tool")
        if tool == "add_item":
            items.append({"name": call.get("name"), "due": call.get("due")})
        elif tool == "remove_item":
            items = [item for item in items if item["name"] != call.get("name")]
        else:
            continue
        calls.append(tool)
    save(items)
    return {"path": "model", "calls": calls, "reply": answer.get("reply")}


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    arg = sys.argv[1]
    if arg == "--list":
        print(json.dumps(load(), indent=2))
        return 0
    if arg == "--reset":
        save([])
        print("[]")
        return 0
    start = time.perf_counter()
    result = handle(arg)
    result["ms"] = round((time.perf_counter() - start) * 1000)
    result["count"] = len(load())
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
