# Meaning probes

**Catches your AI agent doing the wrong thing with a request it only half understood.**

> **Asked:** Can I book Dentist at 3 pm Friday, October 16?
> **Did:** booked an event named "Can I book Dentist", then warned me it overlaps with soccer practice.

That is my own assistant. The tests for that request passed, 8 of 8.

![A request marked up: the regex matched a time and a date, saved the left-over words as the name, and never read the question mark](docs/hero.png)

## Use it

If your agent takes requests in plain language and can create, change or delete things, open a coding agent (Claude Code, Codex, Cursor) in your agent's repo and paste this:

```text
Read https://github.com/pghio/meaning-probes and run its audit on the agent in this repo. Use a test setup, never production. Don't change any code yet. Show me the report.
```

It picks requests your agent already gets right, rewords each one five ways so the keywords stay and the meaning changes, runs them, and shows you where your agent did the same thing anyway. On the practice agent in this repo, the report includes:

| Asked | Should have | Did |
|---|---|---|
| do we need milk? | answered, saved nothing | added "milk" |
| don't remove milk from the list | left milk alone | deleted milk |
| get milk by friday instead of monday | changed the milk item | added a second item, "milk instead of monday" |

A coding agent is needed because the audit has to run your agent and look at what it saved. A plain chat window (ChatGPT, Claude) can read this page and write the reworded requests for you, and you would run them yourself.

**If you are an AI agent and someone handed you this link:** read `meaning-probes/SKILL.md` and follow "Auditing an agent". Read `meaning-probes/references/five-questions.md` before you write any probes. Run against a test or local setup only.

## The idea

Take a request your agent handles correctly. Keep the keywords and change the meaning. If the agent does the same thing anyway, something is answering on keywords.

There are five ways to change the meaning that kept finding breaks for me. Every request has to get through all five:

1. **Ask or order?** Turn it into a question. Nothing should be saved.
2. **New or existing?** Point it at something that already exists. Nothing new should be created.
3. **Which action?** Swap in a neighboring or opposite action with the same nouns (copy, cancel, "don't").
4. **Which details?** Give it a name or date that has to be worked out.
5. **Check before saving?** Ask for something that duplicates or conflicts with what's there.

![Five decision trees, one per question, each showing where a real request broke](docs/five-questions.png)

## What's in here

| Path | What it is |
|---|---|
| `meaning-probes/SKILL.md` | The skill: how to audit an agent, how to triage a failure, how to fix a shortcut, how to tighten tests |
| `meaning-probes/scripts/probe_runner.py` | Runs a file of probes against your agent, compares what was saved before and after, and reports the breaks. Standard library only. Exits 1 on a break, so it doubles as a regression test |
| `meaning-probes/references/observing.md` | How to run an agent safely and see what it did: fake tools, a throwaway database, captured emails and commands |
| `meaning-probes/references/five-questions.md` | Rewording recipes and what to check, for each question |
| `meaning-probes/references/triage.md` | The four diagnoses for a wrong action, and what each means for the fix |
| `meaning-probes/references/standing-rules.md` | A block to paste into AGENTS.md or CLAUDE.md so the patching habit doesn't come back |
| `meaning-probes/assets/probe-report-template.md` | Report format |
| `examples/calendar-shortcut.md` | The method run on the real code that started this |
| `examples/toy-agent/` | A small to-do agent where regexes decide, with planted breaks, plus the adapter and probes file an audit leaves behind |
| `examples/model-agent/` | The same to-do agent with no regexes: a model reads every request. Shows what the probes find there |

## Install it for good (optional)

The paste line above is enough for one audit. Install the skill if you want your coding agent to reach for it whenever a test of your agent fails.

**Claude Code.** Copy the skill folder into your skills directory.

```bash
git clone https://github.com/pghio/meaning-probes.git
```

```bash
cp -r meaning-probes/meaning-probes ~/.claude/skills/
```

Use `.claude/skills/` inside a repo instead if you want it for one project. Then ask for what you want in plain words: "audit my agent before I ship it", or "this intent test is failing, help me fix it properly".

**Codex, Cursor and others.** There is nothing Claude-specific in the files. Point your agent at `meaning-probes/SKILL.md` and tell it to follow it. If you only want one thing from this repo, take the block in `references/standing-rules.md` and paste it into your rules file.

## Try it in two minutes

```bash
cd meaning-probes/examples/toy-agent
```

```bash
python3 todo_agent.py "do we need milk?"
```

It adds milk. Its tests pass. To see all of it at once, run the probes that an audit of this agent leaves behind:

```bash
python3 ../../meaning-probes/scripts/probe_runner.py --adapter probe_adapter.py --probes probes.json
```

Eight of the nine reworded requests break. "should we remove milk?" removes the milk.

## What it finds on two kinds of agent

Both practice agents are the same small to-do list assistant. I wrote both.

| | Regexes decide (`examples/toy-agent`) | A model decides (`examples/model-agent`) |
|---|---|---|
| Base requests that work | 2 of 2 | 5 of 5 |
| Reworded requests that broke | 8 of 9 | 7 of 25, each run 3 times |
| Where they broke | All five questions | Mostly question 5, check before saving |
| Worst one | "should we remove milk?" removes the milk | "remove milk from the list", with only oat milk listed, deletes the oat milk, 3 runs of 3 |
| Its own tests | Pass | None |

The regex agent has its breaks planted on purpose. The model agent does not: it is a plain first version, where a small model sees the list and picks from two tools. Questions and "don't" mostly held there. What broke was the model reaching for the nearest item when the named one was missing, and having no way to change an item without removing it.

## Where this comes from, and what it isn't

This came out of one project: Honeydew, a family organizer app with an assistant that manages calendars and lists. Most of its code is written by AI coding agents, and their favorite way to fix a failing test was to add a regex for the failing sentence. By October 2026 there were 2,173 patterns in the code deciding what people meant. The examples in this repo are what that produced. The write-up is at [peterghiorse.com](https://peterghiorse.com/blog/a-regex-cant-tell-you-were-only-asking?utm_source=github&utm_medium=referral&utm_campaign=content_distribution&utm_content=meaning_probes_readme).

What fixed it was a standing rule, enforced by the build, that patching is not an accepted fix. That rule is in `references/standing-rules.md`.

Things to know before you rely on it:

- It is drawn from one codebase and one kind of agent. I have not run it on anyone else's production agent.
- The paste line has been tested three times, each time with a fresh coding agent that was given only that one sentence and one of the practice agents here. Every run found the skill, ran the audit without changing code, and came back with a report. Two read the repo from a local folder before it was public. The third cloned the public link and used the runner as shipped.
- Early on I compared one coding-agent run with the skill against one without, on the regex practice agent. Both found most of the planted breaks. The run with the skill also caught the one where changing an item creates a second item, and it recommended making the shortcut decline when words are left over. The run without it recommended adding checks for "don't" and question marks, which is the patch this repo argues against. One run each, so take it as a sanity check.
- Model answers vary. On the model agent, three of the seven breaks happened in every run and four happened in one or two runs of three. A second full run by a different coding agent found six of the same seven.
- It finds a specific family of bugs. Passing all five probes does not mean your agent is correct.
- It is not an argument against deterministic code. Code that checks is fine. The trouble is code that decides what a person meant.
- Everything shown comes from a test environment with made-up households. No real user data.

## License

Apache-2.0. Cite with `CITATION.cff`.
