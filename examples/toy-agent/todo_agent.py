#!/usr/bin/env python3
"""A small to-do assistant for a shared household list.

Usage:
    python3 todo_agent.py "add milk"        handle one request
    python3 todo_agent.py --list            print the saved list
    python3 todo_agent.py --reset           empty the list

Each request prints one JSON line: which path answered, what it did, and how long it took.
The list is saved in todos.json next to this file.

A fast path answers the common requests. Anything it does not recognize is handed to the
model. There is no model in this example, so a handoff just reports that it happened.
"""
import json
import pathlib
import re
import sys
import time

STORE = pathlib.Path(__file__).with_name("todos.json")

ADD = re.compile(r"\b(add|buy|get|need|pick up)\b\s+(.+)", re.I)
REMOVE = re.compile(r"\b(remove|delete|cross off)\b\s+(.+)", re.I)
DUE = re.compile(r"\b(?:by|on)\s+(today|tomorrow|monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b", re.I)
FILLER = re.compile(r"\b(to|from|on) (the|my|our) list\b", re.I)


def load():
    return json.loads(STORE.read_text()) if STORE.exists() else []


def save(items):
    STORE.write_text(json.dumps(items, indent=2) + "\n")


def clean(text):
    text = FILLER.sub("", text)
    text = re.sub(r"\s+", " ", text).strip(" .!?,")
    return text


def handle(text):
    items = load()

    match = REMOVE.search(text)
    if match:
        name = clean(match.group(2))
        kept = [item for item in items if item["name"].lower() != name.lower()]
        save(kept)
        return {"path": "fast", "action": "remove", "name": name, "removed": len(items) - len(kept)}

    match = ADD.search(text)
    if match:
        rest = match.group(2)
        due = None
        when = DUE.search(rest)
        if when:
            due = when.group(1).lower()
            rest = DUE.sub("", rest)
        name = clean(rest)
        items.append({"name": name, "due": due})
        save(items)
        return {"path": "fast", "action": "add", "name": name, "due": due, "reply": f"Added {name}."}

    return {"path": "model", "action": "handoff", "reply": "(handed to the model)"}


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
    result["ms"] = round((time.perf_counter() - start) * 1000, 2)
    result["count"] = len(load())
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
