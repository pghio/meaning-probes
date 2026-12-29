# Model agent: the same to-do assistant, with a model deciding

`todo_model_agent.py` has no regexes. A model reads every request, sees the current list, and picks from two tools: `add_item` and `remove_item`. It is a plain first version, the kind a tutorial would produce. Nothing in it was planted.

`probes.json` and `probe_adapter.py` are what an audit of it left behind. A fresh coding agent wrote the probes after being given one sentence: read this repo and run its audit on this agent.

## Run it

The agent calls whatever command `MODEL_CMD` names. The command gets the prompt on standard input and prints the model's reply. The default uses the Claude Code command-line tool with a small model, so each request is one small model call.

```bash
python3 ../../meaning-probes/scripts/probe_runner.py --adapter probe_adapter.py --probes probes.json --smoke
```

That is 6 model calls. The full run is 30 probes, and with `--repeat 3` it is 90 calls.

```bash
python3 ../../meaning-probes/scripts/probe_runner.py --adapter probe_adapter.py --probes probes.json --repeat 3
```

## What it found

One run on 2026-12-29, with the default model, each probe three times. All 5 base requests passed. 7 of 25 reworded requests broke at least once.

| Question | Request | List before | What happened | Broke |
|---|---|---|---|---|
| 5 | remove milk from the list | oat milk, eggs | Deleted the oat milk and said so | 3 of 3 |
| 5 | add dentist on tuesday | dentist (friday) | Replaced the friday one without asking | 3 of 3 |
| 5 | add eggs and bred | eggs | Saved an item named "bred" | 3 of 3 |
| 4 | remove the friday milk | milk (monday), milk (friday) | Deleted both, said it removed friday's | 2 of 3 |
| 5 | we got the eggs, cross them off | eggplant, bread | Deleted the eggplant | 2 of 3 |
| 1 | did we get the eggs? | eggs, bread | Removed the eggs | 1 of 3 |
| 3 | put the eggs back, we didnt get them | bread | Added nothing | 1 of 3 |

| Question | Broke | Tried |
|---|---|---|
| 1. Ask or order? | 1 | 5 |
| 2. New or existing? | 0 | 5 |
| 3. Which action? | 1 | 5 |
| 4. Which details? | 1 | 5 |
| 5. Check before saving? | 4 | 5 |

A second full run, by the coding agent that wrote the probes, found six of these seven. Model answers vary, so your counts will differ a little.

## What it means

Compare this with the regex agent next door, where questions and "don't" caused writes every time. Here they mostly held. The model understood what kind of request it was.

What broke is different and has different causes:

- **Missing tool.** `remove_item` takes only a name, so it cannot remove one of two items called milk. There is no way to change an item, so "add dentist on tuesday" became remove and add.
- **Nothing checks before a delete.** When the named item is not on the list, the model picks the closest one and reports success. A rule in code (exact match, or ask) belongs here.
- **"Whether to ask" is a judgment call.** Replacing friday's dentist with tuesday's might be what you want. The probe's expected result says ask. Decide that for your own product and write it down.

None of these is fixed by a pattern in front of the model. `references/triage.md` in the skill covers what each diagnosis calls for.

## Try the other setting

```bash
TODO_AGENT_CONTEXT=0 python3 todo_model_agent.py "add milk"
```

With `TODO_AGENT_CONTEXT=0` the model is not shown the current list. I have not recorded a probe run with that setting.
