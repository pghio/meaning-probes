# Standing rules for the people and agents who maintain your agent

A one-time audit finds today's breaks. The patching habit that caused them comes back unless the project says, in writing, that patching is not an accepted fix. Coding agents in particular will add a pattern for the failing sentence every time unless told not to.

## The block

Paste this into AGENTS.md, CLAUDE.md, .cursorrules or whatever your coding agents read. Change the wording to fit. Keep the four categories and the five rewordings.

```
When a test of the agent fails, or a user reports a wrong result:

1. Do not add a regex, keyword list or sentence template that decides what the
   user's sentence means. That is a patch, not a fix.
2. Before changing code, classify the failure as exactly one of:
   - missing context (the model was not given what it needed)
   - missing tool (there is no action for what was asked)
   - verification gap (the model was right and the save or the check was wrong)
   - pattern interference (deterministic code answered before the model could)
   State which one, and the evidence, before you propose a change.
3. If deterministic code caused the failure, narrow it to the case it was
   proven necessary for, or delete it. Never widen it.
4. Deterministic code may answer a request only when it can account for every
   word and verify its own output. If any words are left over, it hands the
   request to the model.
5. Before calling it fixed, reword the request five ways and re-run: as a
   question, about something that already exists, as a neighboring or opposite
   action with the same nouns, with a detail that needs working out, and with
   a conflict. Report all five results.
6. Tests assert exact saved names and exact counts (created, changed,
   untouched). No "contains" checks on names. No test asserts that a pattern
   fired.
7. Report which code path answered each test request and how long it took.
   List any answer that did not call the model.

Review question for every fix: if someone reworded this in a way the test
author did not think of, would it still work?
```

## Enforcing it in the build

A written rule helps. A build check that fails is what made the difference in the project this came from. The check has three parts.

**A list.** Every place where code decides what a user's sentence means goes in a file in the repo: where it is, what it matches, and one sentence on why it is better than asking the model. "It was faster" is a reason only if someone measured it and the speed matters.

**A count that can only go down.** The build counts those places and compares the number to the one recorded in the repo. If the count is higher, the build fails. If it is lower, the recorded number is updated. Adding a new pattern therefore means editing the list and the number in the same change, where a reviewer will see it.

**A reviewer who asks the question.** For any change that touches the list: if someone reworded this in a way the test author did not think of, would it still work?

How you count depends on the language. Counting regex literals and regex constructor calls in the files that handle user text is a reasonable start. Be honest about what the count misses. Keyword arrays, `includes()` chains and lookup tables decide meaning too, and a regex counter does not see them. A count that is known to be partial is still useful, because what you are watching is the direction.

## What stays deterministic

None of this says "use the model for everything." Keep code in charge of:

- Checking that what was saved is what was intended
- Permissions, limits and anything that must never happen
- Exact formats: an ID, a pasted table, a command with a fixed grammar

The line is between code that checks and code that interprets. Code that decides what a person meant should be on the list with its reason.
