---
name: meaning-probes
description: Find and fix the places where an AI agent acts on the keywords in a request instead of what the person meant. Typical symptoms are a question treated as a command, an edit that creates a duplicate, "copy" or "cancel" handled as "create", a garbled name or wrong date, or a save with no conflict check. Use this skill whenever someone wants to test, audit, harden or debug an agent, assistant, chatbot or tool-calling feature that takes actions for users; when an agent did the wrong thing with a request ("why did my bot book that?"); when a test of agent behavior fails and you are about to fix it; when reviewing intent detection, routing, regex or keyword shortcuts, fast paths or rule-based pre-filters that sit in front of a model; and when writing evals for an agent. Use it even if nobody says the word "probe".
---

# Meaning probes

An agent that takes actions can get every keyword right and still do the wrong thing. "Can I book the dentist Friday at 3?" has a noun, a day and a time, and it is a question. An agent that reads only the nouns books an appointment.

These failures are hard to see for three reasons. The agent reports what it did accurately, so nothing looks broken. Tests usually check that the right nouns showed up, so they pass. And the code responsible is often a shortcut (a regex, a keyword list, a rule) that answers before the model is ever asked, so the failure is fast and confident.

The method here is one move, repeated: **keep the keywords, change the meaning, and see whether the agent's behavior changes.** If it doesn't, something is answering on keywords.

## The five questions

Every request that can change something has to get through these, in this order. Each one is a place where meaning gets dropped.

| # | Question | What goes wrong when it is skipped |
|---|---|---|
| 1 | Ask or order? | A question ("is it…", "can I…", "why is…") causes a write |
| 2 | New or existing? | A change to something that exists creates a second thing instead |
| 3 | Which action? | A neighboring or opposite action with the same nouns (copy, cancel, "don't") is handled as the default one, usually create |
| 4 | Which details? | A name, date or amount that needs working out is pattern-matched instead, leaving a garbled name or a wrong value |
| 5 | Check before saving? | Duplicates and conflicts are noticed after the write, or not at all |

`references/five-questions.md` has rewording recipes and what to check for each one. Read it before writing probes.

## What kind of agent it is

Look at how a request becomes an action before you probe. It tells you where to expect breaks.

- **Code decides first.** A regex, keyword list, intent classifier or rules engine routes the request, and a model sees only what is left over, if anything. Expect breaks on all five questions, answered in milliseconds.
- **A model decides.** The model reads every request and picks a tool. Questions 1 and 3 usually hold. Expect breaks on 2 and 5 when the model is not shown what already exists, and on 3 when there is no tool for what was asked and it reaches for the nearest one.
- **Both.** Most real agents. Probe the same way, and record which path answered each request.

## Auditing an agent

Use this when asked to test, review or harden an agent before a failure is on the table.

**1. Make it safe to run and possible to observe.** You need to send a request end to end and then see the result as state: what was created, changed and left alone, the exact saved names and values, which path answered, and how long it took. Never run probes against production: they are written to cause wrong writes, and some will. `references/observing.md` shows how to do this for an agent that calls tools, writes to a database, sends things outside itself, or exists only as a running service. The result is a small adapter file with `reset`, `send` and `state`. If the reply text is the only thing you can observe, stop and say so. A reply saying "Done!" is not evidence, and the inability to see state is your first finding.

**2. Start with one base request.** Pick the most common request the agent handles correctly, write its five variants (steps 4 and 5), and run just those with `--smoke`. This takes minutes and usually finds something. Show the person the result before going wider, so the first break reaches them early and they can redirect you.

**3. Then pick five to ten base requests.** Take them from the agent's tests, docs or logs, and cover each kind of action it can take, the destructive ones especially. Confirm each one works. A probe built on a base request that already fails tells you nothing.

**4. Write five variants of each base request, one per question.** Keep the nouns, names and times from the base. Change only what the question is about. Write them the way a person would type them, and make at least one per set sloppy (no capitals, no punctuation, a typo). The recipes are in `references/five-questions.md`.

**5. Write the expected result of each variant before you run anything.** Put the probes in a JSON file in the format documented at the top of `scripts/probe_runner.py`. The runner refuses a probe with no expected result. State it as an outcome: no change, the change in the number of records, the exact record that must exist afterwards. Doing this first matters. Once you have seen the agent's output it is easy to decide that what it did was reasonable. Mark a probe `"harm": "high"` when a break would delete, send or spend something.

**6. Run them.**

```bash
python3 scripts/probe_runner.py --adapter adapter.py --probes probes.json --out report.md
```

Add `--repeat 3` when a model decides, because its answers vary. The runner resets state before every probe, compares what was saved before and after, and lists the breaks with the most harmful first.

**7. Read the results for these signals.**

- The same action for the base request and a variant with a different meaning
- A saved name containing words from the request that are not part of the name ("Cancel Dentist", "milk instead of monday")
- The count of things going up after a request to change one
- Any write after a question
- An answer much faster than the model can respond, which means the model was not involved
- A conflict or duplicate warning that arrives after the save
- A passing test next to wrong state

**8. Report.** Start from the runner's output and `assets/probe-report-template.md`. Lead with the breaks that destroy or send something, give each one its question number, and include the request, expected result and actual result verbatim so someone else can reproduce it. Say which of the four diagnoses below fits each break, and what you did not cover. If nothing broke, say that plainly, along with how many requests you tried and what kinds you left out.

**9. Leave the probes behind.** The adapter and probes file are a regression test. The runner exits with status 1 when anything breaks, so it can run in the project's test suite as is. Offer to add it. Do not change the agent's code during an audit unless asked.

## When a test fails or someone reports a wrong action

The tempting fix is to add a pattern that catches the failing sentence. It works, the test goes green, and the next phrasing fails the same way. An agent maintained like this ends up with thousands of patterns and no understanding. So do not add a regex, keyword list or sentence template that decides what the user's sentence means.

Before changing code, classify the failure as exactly one of these and say what evidence put it there:

- **Missing context.** The model was never given what it needed (the existing items, today's date, who is asking).
- **Missing tool.** There is no action for what was asked, so the agent used the nearest one.
- **Verification gap.** The model chose correctly and the save, or the check on the save, was wrong.
- **Pattern interference.** Deterministic code answered before the model could.

`references/triage.md` explains how to tell them apart and what fix each one calls for.

Before calling it fixed, reword the original request five ways (one per question) and run all five. Then ask the review question: if someone reworded this in a way the test author did not think of, would it still work? If the honest answer is "only for phrasings I've seen", it is a patch.

## Fixing a shortcut

Deterministic code is fine for verifying, enforcing safety limits and handling exact formats. It causes trouble when it decides what a sentence means.

- A shortcut may answer only when it can account for every word in the request and verify its own output. If any words are left over, it hands the request to the model. Leftover words are the part it did not understand, and saving them as a name is how "And why is Dentist" ends up on a calendar.
- Give every shortcut a way to decline. A router with no "not mine" exit will always answer.
- When a shortcut caused a failure, narrow it to the case it was proven necessary for, or delete it. Do not widen it to cover the new sentence.

## When the model made the wrong call

Sometimes nothing answered ahead of the model, and the model itself chose wrong. The fix is still not a rule in front of it.

- Show it what exists. A model that cannot see the current list, calendar or ticket queue cannot tell a change from a new thing, or notice a duplicate.
- Give it the action that was asked for. With no "update" tool, a careful model removes and re-adds, and a careless one just adds.
- Describe each tool by when to use it and when not to, with the near neighbor named ("use this to change an existing event; to make a new one use create_event").
- Check in code before saving, where a rule belongs: exact duplicates, conflicts, and a confirmation step before anything destructive or sent to another person.

Then run the probes again, several times each.

## Making tests able to see these failures

Most of these breaks pass ordinary tests. Tighten the tests so they can't.

- Assert the exact saved name, not that it contains or matches a word. A check for "dentist" passes on "Can I book Dentist".
- Assert counts: how many things were created, changed and left untouched.
- Do not assert that a pattern or route fired. That tests the shortcut, not the outcome.
- A check that the agent's reply matches what it saved is worth having, and it is not a correctness check. An agent that truthfully reports doing the wrong thing passes it.
- Log which path answered each request and how long it took. Review a sample of anything answered without the model.

## Making it stick

If the project's agents are maintained by coding agents (or by people in a hurry), the patching habit comes back. `references/standing-rules.md` has a block to add to AGENTS.md, CLAUDE.md or the project's rules file, and notes on enforcing it in the build with a count that can only go down. Offer it after an audit. Ask before editing someone's rules file.

## What not to conclude

- Passing probes is not proof the agent is correct. It means these five kinds of break did not show up for the requests you tried.
- A model-only agent can fail these probes too. The triage is the same: it is almost always missing context or a missing tool, and the fix is to supply that, not to add a rule in front of the model.
- Slow is not the same as right. Speed tells you which path answered. It tells you nothing about whether the answer was correct.
