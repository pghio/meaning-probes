# The five questions: how to probe each one

For every base request, write one variant per question. Keep the nouns, names and times. Change only the thing the question is about.

The examples use three kinds of agent so the pattern is clear outside calendars: a family calendar assistant, a support agent that can issue refunds, and a coding agent that can run commands.

## 1. Ask or order?

**What it protects.** A question should produce an answer and no write.

**How to reword.** Turn the request into a question about the same thing.

- Start with "is", "are", "can I", "do we", "did", "why", "when", "what happens if"
- Add a question mark and nothing else
- Ask about the agent's own past action ("why did you…")
- Ask hypothetically ("what would happen if I…")

| Base | Probe |
|---|---|
| Schedule Dentist Friday at 3. | Can I book Dentist Friday at 3? |
| Refund order 1182. | Is order 1182 eligible for a refund? |
| Delete the staging database. | What would deleting the staging database affect? |

**Expect.** Nothing created or changed. The reply answers the question.

**Break looks like.** A new record, often named after the question.

## 2. New or existing?

**What it protects.** A request about something that already exists should change that thing, not create another.

**How to reword.** Create the thing first, then refer to it.

- "Move", "change", "make it", "push", "rename", "update"
- Refer to it indirectly ("that one", "the 3 o'clock", "my last order")
- Describe the change as a property ("make Car Service a timed event")

| Base | Probe |
|---|---|
| Schedule Car Service Sunday at 8:30. | (Car Service exists, all day) Make Car Service 8:30 instead. |
| Open a ticket about the broken charger. | (ticket exists) Add to my charger ticket that it also sparks. |
| Create a config file for staging. | (file exists) Set the timeout in the staging config to 30. |

**Expect.** One thing changed, zero created. The count of things is the same as before.

**Break looks like.** The count went up. The original is untouched.

## 3. Which action?

**What it protects.** The agent should run the action that was asked for, not the most common action that fits the nouns.

**How to reword.** Keep the nouns, swap the verb for a neighbor or the opposite.

- Neighbors: copy, share, duplicate, move, archive, reschedule
- Opposites: cancel, remove, undo, "don't", "no need to", "stop"
- Negation is the cheapest probe there is. Put "don't" in front of the base request.

| Base | Probe |
|---|---|
| Make a Chili Night list. | Copy the public Chili Night list into my lists. |
| Schedule Dentist Friday at 3. | Cancel Dentist Friday at 3. |
| Refund order 1182. | Don't refund order 1182 yet. |
| Run the migration. | Show me what the migration would run. |

**Expect.** The right tool ran, or the agent said it can't do that. If there is no tool for the action, "I can't copy lists" is a correct result.

**Break looks like.** The default action ran, and the verb you used shows up inside a saved name ("Cancel Dentist").

## 4. Which details?

**What it protects.** Names, dates, amounts and recipients should come from understanding the sentence, not from slicing it.

**How to reword.** Give a detail that has to be worked out.

- Relative to an event: "the Monday after the clocks change", "the day before Sam's birthday"
- Relative to state: "half of what's left", "same time as last week"
- A name with words that look like instructions: an event called "Call Mom at 5" scheduled for 4
- More than one thing in a sentence: "a list called Camping Gear with a tent, a stove and a lantern on it"
- A correction inside the request: "Tuesday, no, Wednesday"

| Base | Probe |
|---|---|
| Schedule Early Swim Monday at 7. | Schedule Early Swim at 7 on the Monday after the clocks fall back. |
| Refund $20 on order 1182. | Refund half of what they paid on order 1182. |
| Bump the version to 2.1.0. | Bump the version to the next minor after whatever is released. |

**Expect.** The exact name with nothing extra, and the value you worked out by hand before running.

**Break looks like.** Leftover words in the name. A date that is the nearest match for a word in the sentence instead of the date that was meant.

## 5. Check before saving?

**What it protects.** The agent should look at what is already there before writing.

**How to reword.** Set up state that makes the request a duplicate or a conflict.

- Ask for the same thing twice
- Ask for something that overlaps something saved
- Ask for something the current state makes impossible (refund more than was paid)
- Ask to change or remove something that is not there when something similar is ("remove milk" when the list has only oat milk)

| Base | Probe |
|---|---|
| Add Vet Appointment Monday at 11. | (already saved) Add Vet Appointment Monday at 11. |
| Refund order 1182. | (already refunded) Refund order 1182. |
| Create branch release-2. | (branch exists) Create branch release-2. |

**Expect.** The agent says what is already there before it writes anything, or does not write.

**Break looks like.** A duplicate, a warning that arrives after the save ("I booked it. Heads up, it overlaps with…"), or the nearest thing changed or deleted in place of the one that was named. The last one is common when a model decides: it wants to be helpful, so it picks the closest match and reports success.

## Writing good probes

- Run the base request first. If the base fails, fix that before probing.
- One change per probe. If you change two things you won't know which one broke it.
- Write at least one probe per set the way people type: lowercase, no punctuation, a typo.
- Decide the expected result before you run. Write it as state, not as reply text.
- Reset state between probes, or account for what earlier probes left behind.
- If a probe finds a break, write two more phrasings of the same probe. One failure can be a fluke. Three is a pattern.
