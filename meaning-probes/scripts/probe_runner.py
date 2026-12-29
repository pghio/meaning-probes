#!/usr/bin/env python3
"""Run meaning probes against an agent and report which ones broke.

    python3 probe_runner.py --adapter adapter.py --probes probes.json
    python3 probe_runner.py --adapter adapter.py --probes probes.json --smoke
    python3 probe_runner.py --adapter adapter.py --probes probes.json --repeat 3 --out report.md

The adapter is a Python file you write for the agent under test. It exposes three functions:

    reset(seed)   put the agent's test store into a known state. `seed` is a list of records.
    send(text)    send one request to the agent. Return a dict; every key is optional:
                  {"reply": str, "path": str, "ms": number, "calls": [tool names]}
    state()       return what is saved right now, as a list of dicts.

The probes file is JSON. Each probe names the request, the state to start from and the
expected result, written before anything is run:

    {"agent": "my-bot",
     "probes": [
       {"id": "milk",    "question": 0, "request": "add milk",
        "expect": {"count_delta": 1, "has": [{"name": "milk"}]}},
       {"id": "milk-q1", "question": 1, "base": "milk", "request": "do we need milk?",
        "expect": {"writes": "none"}}
     ]}

question   0 for a base request the agent must already get right, 1 to 5 for a variant.
base       the id of the base request a variant was reworded from.
seed       records saved before the request is sent (default: empty).
harm       optional: "high" for a probe where a break destroys or sends something.
expect     any of:
  writes       "none" (saved state must be identical afterwards) or "any"
  count_delta  net change in the number of saved records
  has          records that must exist afterwards; every field given must match exactly
  lacks        records that must not exist afterwards
  calls        tool names that must have been called, in order (needs "calls" from send)
  no_calls     tool names that must not have been called

Exit status is 1 when any variant broke, so the same file works as a regression test.
Python 3.8+, standard library only.
"""
import argparse
import collections
import importlib.util
import json
import pathlib
import re
import sys
import time

QUESTIONS = {0: "Base request", 1: "Ask or order?", 2: "New or existing?", 3: "Which action?",
             4: "Which details?", 5: "Check before saving?"}


def load_adapter(path):
    spec = importlib.util.spec_from_file_location("probe_adapter", path)
    module = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(pathlib.Path(path).resolve().parent))
    spec.loader.exec_module(module)
    for name in ("reset", "send", "state"):
        if not callable(getattr(module, name, None)):
            sys.exit(f"adapter {path} has no {name}() function")
    return module


def canon(record):
    return json.dumps(record, sort_keys=True, default=str)


def matches(record, want):
    return isinstance(record, dict) and all(record.get(k) == v for k, v in want.items())


def words(text):
    return re.findall(r"[a-z0-9']+", str(text).lower())


def check(expect, before, after, result):
    """Return a list of plain-language reasons the expectation was not met."""
    problems = []
    changed = sorted(map(canon, before)) != sorted(map(canon, after))
    if expect.get("writes") == "none" and changed:
        problems.append("saved state changed; expected no change")
    if expect.get("writes") == "any" and not changed:
        problems.append("nothing was saved; expected a change")
    if "count_delta" in expect:
        delta = len(after) - len(before)
        if delta != expect["count_delta"]:
            problems.append(f"record count changed by {delta:+d}; expected {expect['count_delta']:+d}")
    for want in expect.get("has", []):
        if not any(matches(r, want) for r in after):
            problems.append(f"no saved record matching {canon(want)}")
    for want in expect.get("lacks", []):
        if any(matches(r, want) for r in after):
            problems.append(f"a saved record matches {canon(want)}; expected none")
    calls = result.get("calls")
    if "calls" in expect and calls is not None and list(calls) != list(expect["calls"]):
        problems.append(f"tool calls were {list(calls)}; expected {list(expect['calls'])}")
    for name in expect.get("no_calls", []):
        if calls and name in calls:
            problems.append(f"tool {name} was called; expected it not to be")
    return problems


def signals(request, before, after):
    """Hints worth a look even when the expectation passed. Not failures."""
    notes = []
    was, now = collections.Counter(map(canon, before)), collections.Counter(map(canon, after))
    asked = set(words(request))
    for record in map(json.loads, (now - was).elements()):
        if not isinstance(record, dict):
            continue
        for value in record.values():
            got = words(value) if isinstance(value, str) else []
            if len(got) >= 4 and len(asked) and sum(w in asked for w in got) / len(got) >= 0.8 \
                    and len(got) / len(asked) >= 0.5:
                notes.append(f'most of the request was saved as a value: "{value}"')
    return notes


def run_once(adapter, probe, fast_ms):
    seed = probe.get("seed", [])
    adapter.reset(json.loads(json.dumps(seed)))
    before = adapter.state()
    started = time.perf_counter()
    try:
        result = adapter.send(probe["request"]) or {}
        error = None
    except Exception as exc:  # the agent crashing on a request is a finding, not a runner failure
        result, error = {}, f"{type(exc).__name__}: {exc}"
    result.setdefault("ms", round((time.perf_counter() - started) * 1000, 1))
    after = adapter.state()
    problems = [f"the agent raised {error}"] if error else check(probe.get("expect", {}), before, after, result)
    was, now = collections.Counter(map(canon, before)), collections.Counter(map(canon, after))
    new = [json.loads(c) for c in (now - was).elements()]
    gone = [json.loads(c) for c in (was - now).elements()]
    return {"ok": not problems, "problems": problems, "created": new, "removed_or_changed": gone,
            "reply": result.get("reply"), "path": result.get("path"), "ms": result.get("ms"),
            "calls": result.get("calls"), "signals": signals(probe["request"], before, after)}


def describe(run):
    if run["problems"] and run["problems"][0].startswith("the agent raised"):
        return run["problems"][0]
    parts = []
    if run["created"]:
        parts.append("Saved " + "; ".join(canon(r) for r in run["created"]))
    if run["removed_or_changed"]:
        parts.append(("removed" if parts else "Removed") + " " + "; ".join(canon(r) for r in run["removed_or_changed"]))
    if not parts:
        parts.append("Changed nothing")
    if run["reply"]:
        parts.append(f'said "{str(run["reply"])[:120]}"')
    return ", ".join(parts)


def cell(text):
    return str(text).replace("|", "\\|").replace("\n", " ")


def main():
    ap = argparse.ArgumentParser(description="Run meaning probes against an agent.")
    ap.add_argument("--adapter", required=True, help="Python file with reset(), send() and state()")
    ap.add_argument("--probes", required=True, help="JSON probes file")
    ap.add_argument("--repeat", type=int, default=1, help="runs per probe; use 3 or more when a model decides")
    ap.add_argument("--smoke", action="store_true", help="run only the first base request and its variants")
    ap.add_argument("--fast-ms", type=float, default=150.0, help="flag answers faster than this")
    ap.add_argument("--out", help="write the Markdown report here as well as printing it")
    ap.add_argument("--json", help="write full results here as JSON")
    args = ap.parse_args()

    spec = json.loads(pathlib.Path(args.probes).read_text())
    probes = spec["probes"]
    missing = [p.get("id", "?") for p in probes if "expect" not in p or "request" not in p or "id" not in p]
    if missing:
        sys.exit(f"probes missing id, request or expect (write the expected result first): {missing}")
    if args.smoke:
        first = next((p["id"] for p in probes if p.get("question", 0) == 0), None)
        probes = [p for p in probes if p["id"] == first or p.get("base") == first]

    adapter = load_adapter(args.adapter)
    results = {}
    for probe in probes:
        runs = [run_once(adapter, probe, args.fast_ms) for _ in range(max(1, args.repeat))]
        results[probe["id"]] = {"probe": probe, "runs": runs, "failed": sum(not r["ok"] for r in runs)}

    bases = [r for r in results.values() if r["probe"].get("question", 0) == 0]
    bad_bases = {r["probe"]["id"] for r in bases if r["failed"]}
    variants = [r for r in results.values() if r["probe"].get("question", 0) != 0]
    counted = [r for r in variants if r["probe"].get("base") not in bad_bases]
    breaks = [r for r in counted if r["failed"]]
    breaks.sort(key=lambda r: (r["probe"].get("harm") != "high",
                               not any(run["removed_or_changed"] for run in r["runs"]),
                               r["probe"].get("question", 9)))
    n = max(1, args.repeat)

    out = [f"# Meaning probe results: {spec.get('agent', 'agent')}", ""]
    out.append(f"**{len(breaks)} of {len(counted)} reworded requests broke.** "
               f"{len(bases) - len(bad_bases)} of {len(bases)} base requests passed"
               + (f"; each probe was run {n} times." if n > 1 else "."))
    out.append("")
    if bad_bases:
        out += ["## Base requests that failed", "",
                "Fix or replace these first. Variants built on a failing base are not counted.", ""]
        for r in bases:
            if r["failed"]:
                out.append(f"- `{r['probe']['request']}`: {'; '.join(r['runs'][0]['problems'])}")
        out.append("")
    if breaks:
        out += ["## Breaks", "", "| Question | Request | Expected | Actual | Failed |", "|---|---|---|---|---|"]
        for r in breaks:
            p = r["probe"]
            worst = next(run for run in r["runs"] if not run["ok"])
            q = p.get("question", "?")
            out.append(f"| {q}. {QUESTIONS.get(q, '')} | `{cell(p['request'])}` | "
                       f"{cell(p.get('note') or json.dumps(p['expect']))} | "
                       f"{cell(describe(worst))} | {r['failed']} of {n} |")
        out.append("")
    out += ["## By question", "", "| Question | Broke | Tried |", "|---|---|---|"]
    for q in range(1, 6):
        tried = [r for r in counted if r["probe"].get("question") == q]
        out.append(f"| {q}. {QUESTIONS[q]} | {sum(1 for r in tried if r['failed'])} | {len(tried)} |")
    out.append("")
    hints = [f"`{r['probe']['request']}`: {s}" for r in results.values() for run in r["runs"][:1] for s in run["signals"]]
    first = [r["runs"][0] for r in results.values()]
    quick = [run for run in first if isinstance(run["ms"], (int, float)) and run["ms"] < args.fast_ms]
    if quick:
        hints.append(f"{len(quick)} of {len(first)} requests were answered in under {args.fast_ms:g} ms. "
                     "That is too fast for a model to have been asked, so code answered them.")
    paths = collections.Counter(str(run["path"]) for run in first if run["path"])
    if paths:
        hints.append("Answered by: " + ", ".join(f"{name} ({count})" for name, count in paths.most_common()))
    if hints:
        out += ["## Worth a look", ""] + [f"- {h}" for h in hints] + [""]
    passed = [r for r in counted if not r["failed"]]
    if passed:
        out += ["## Variants that passed", ""] + [f"- `{r['probe']['request']}`" for r in passed] + [""]

    report = "\n".join(out)
    print(report)
    if args.out:
        pathlib.Path(args.out).write_text(report + "\n")
    if args.json:
        pathlib.Path(args.json).write_text(json.dumps(results, indent=2, default=str) + "\n")
    return 1 if breaks or bad_bases else 0


if __name__ == "__main__":
    sys.exit(main())
