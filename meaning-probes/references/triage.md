# Triage: four diagnoses, and what each one means for the fix

When an agent does the wrong thing, classify the failure before changing code. There are four categories. "Add a pattern for this sentence" is not one of them.

The first thing to establish is which path answered. Check the logs, a trace, or the response time. If the model was not called, it is pattern interference and you can skip the rest.

## Pattern interference

**What happened.** Deterministic code (a regex, keyword list, rule or cache) answered before the model was asked.

**How to tell.**
- The response came back much faster than a model call takes
- No model call in the trace
- The same wrong behavior on every run, with no variation
- Saved names contain leftover words from the request

**Fix.** Make the shortcut decline when it can't account for every word, narrow it to the case it was proven necessary for, or delete it. Then re-run, because the model may have its own problem underneath.

## Missing context

**What happened.** The model was asked, and it did not have what it needed.

**How to tell.**
- The model created a duplicate because it was never shown the existing items
- It got a relative date wrong because it was not told today's date or the time zone
- It asked a clarifying question whose answer was in the system already
- Giving it the missing fact by hand in the prompt makes the failure go away

**Fix.** Put the fact in front of the model: existing state, the current date, the user's identity and permissions, the previous turn. Do not add a rule that covers for the gap.

## Missing tool

**What happened.** There was no action for what the person asked, so the agent used the nearest one.

**How to tell.**
- The request was to copy, and the tool list has create and no copy
- The agent's reasoning or reply mentions wanting to do something it has no tool for
- The result is a plausible stand-in ("I made a new list with that name")

**Fix.** Add the tool, or have the agent say plainly that it can't do that. A stand-in action that looks like success is worse than a refusal.

## Verification gap

**What happened.** The model chose the right action with the right details, and the result was still wrong, or a wrong result was accepted.

**How to tell.**
- The tool call in the trace is correct and the saved state is not
- The save failed and the reply said it worked
- The test passed on wrong state because it checked for a keyword

**Fix.** Fix the save or the check. Read the state back after writing and compare it to what was intended. Tighten the test to exact names and counts.

## When it looks like more than one

Fix them in this order: pattern interference, missing tool, missing context, verification gap. A shortcut hides everything behind it, so remove it first and look again.

## Write it down

Record the diagnosis and the evidence with the fix. A sentence is enough:

> Pattern interference. Trace shows no model call, response in 0.4 s. The date shortcut matched "at 10" and saved the remaining words as the title.

Over a few weeks these notes show which category you keep landing in, and that is where the foundation needs work.
