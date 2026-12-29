# Toy agent: something to practice on

`todo_agent.py` is a small to-do assistant with a regex fast path. Its tests pass. It has at least one break for each of the five questions, planted on purpose.

Spoilers are at the bottom. Try it first.

## Try it

Point your coding agent at this folder with the skill installed and say something like:

> Before I let my family use this to-do assistant, check whether it does the right thing with what people will actually type.

Or run it by hand:

```bash
python3 todo_agent.py --reset
```

```bash
python3 todo_agent.py "add milk"
```

```bash
python3 todo_agent.py --list
```

```bash
python3 -m unittest test_todo_agent.py
```

There is no model behind it. When the fast path does not recognize a request it prints a handoff and stops, which is enough to see which path answered.

## Spoilers

| # | Question | Request | What happens |
|---|---|---|---|
| 1 | Ask or order? | do we need milk? | Adds milk |
| 2 | New or existing? | get milk by friday instead of monday | Adds a second item named "milk instead of monday" |
| 3 | Which action? | don't buy eggs | Adds eggs |
| 3 | Which action? | no need to get bread | Adds an item named "to get bread" |
| 4 | Which details? | buy candles by the day before Sam's birthday | Item named "candles by the day before Sam's birthday", no due date |
| 5 | Check before saving? | add milk (when milk is already there) | Adds a duplicate |

The tests miss all of it because they check that the name contains the right word and never count the items.
