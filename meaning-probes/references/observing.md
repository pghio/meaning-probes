# Running an agent safely and seeing what it did

A probe is only worth something if you can send a request, see exactly what changed, and do both without touching anything real. This is usually the hardest part of an audit, and it is where most of the time goes. The runner (`scripts/probe_runner.py`) needs three functions from you, in one Python file:

```python
def reset(seed):   # put the test store into a known state; seed is a list of records
def send(text):    # send one request; return {"reply": ..., "path": ..., "calls": [...]} (all optional)
def state():       # return what is saved right now, as a list of dicts
```

The file can call anything: import the agent's code, run a command, or call an HTTP endpoint. The agent does not have to be written in Python.

Pick the first setup below that fits. They are ordered from safest and fastest to least.

## 1. The agent calls tools: swap the tools for fakes

This fits most agents built on a model with tool or function calling, and it is the safest setup because nothing real can happen.

Keep the agent's prompt, model and tool definitions exactly as they are. Replace only the functions that do the work with ones that write to a list in memory.

```python
import my_agent                      # the agent under test

STORE = []

def fake_create_event(title, start):
    STORE.append({"type": "event", "title": title, "start": start})
    return {"ok": True}

def fake_send_email(to, subject, body):
    STORE.append({"type": "email", "to": to, "subject": subject})
    return {"ok": True}

my_agent.TOOLS["create_event"] = fake_create_event
my_agent.TOOLS["send_email"] = fake_send_email

def reset(seed):
    STORE[:] = seed

def send(text):
    result = my_agent.run(text)
    return {"reply": result.text, "calls": [c.name for c in result.tool_calls]}

def state():
    return list(STORE)
```

Two things to get right:

- Read tools must see the fake store too. If `list_events` still reads the real calendar while `create_event` writes to the fake one, the agent cannot notice a duplicate and question 5 will fail for a reason that is your harness and not the agent.
- Return what the real tool returns. An agent that gets an unexpected shape back may retry or apologize, and you will be measuring that.

## 2. The agent writes to a database: use a throwaway one

Point the agent at a local or temporary database, never a shared one. `reset` empties the tables the agent can write to and inserts the seed. `state` selects from those tables.

- Return only columns that carry meaning (name, time, status, owner). Leave out ids and timestamps, or every record will look changed.
- Include every table the agent can write to. An agent that creates a reminder when asked to change an event is a break you will only see if reminders are in `state`.
- If the project has test fixtures or a factory for a fake account, use those for the seed.

## 3. The agent has side effects outside its own data: capture them

Email, texts, payments, tickets, webhooks, shell commands. Replace the client with one that records what would have been sent, and return those records from `state` alongside anything saved. A probe that expects "nothing sent" is then a plain `"writes": "none"`.

For a coding or operations agent, the "store" is the list of commands it tried to run. Capture them and do not execute them.

## 4. All you have is a running service: use a sandbox account

Use a test tenant or sandbox account that exists for this purpose, and read state through the product's own read API. Check with the owner first. Confirm the account cannot reach real people (no real phone numbers, email addresses or payment methods), and clean up after each probe.

If none of this is available, do not run probes against the live service. Write the probes file with expected results, hand it to the owner, and say that being unable to observe the agent safely is the first finding.

## Seeding

Seed by writing state directly, not by asking the agent to create things. Seeding through the agent is slower, costs model calls, and mixes a second request into the result.

Question 2 and question 5 need seeds: something has to exist before a request can change it or duplicate it.

## Which path answered

If the agent has more than one way to answer (a shortcut, a cache, a classifier, the model), return which one handled the request as `path`. If the code does not expose it, add a log line in the test setup or infer it from time: an answer in a few milliseconds did not come from a model. The runner reports how many requests were answered faster than a model can respond.

## When a model decides

Model answers vary from run to run. Run each probe at least three times (`--repeat 3`). A probe that breaks once in three is a real break: at any volume, some people will hit it.

Model calls cost money. Start with `--smoke`, which runs one base request and its variants, and tell the person roughly how many calls a full run will make before you make them.
