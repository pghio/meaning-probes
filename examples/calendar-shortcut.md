# Worked example: one request, five rewordings, a real shortcut

This is the code that started the whole thing. In October 2026 the assistant in Honeydew (a family organizer app) had a "fast path": pattern-matching code that answered common calendar and list requests without calling the AI model. Below is that function, run by itself, on one base request and five rewordings.

The function is run in isolation here, with no model and no database. In the full app other code ran before and after it, so treat this as what the shortcut would do with each sentence if it got there first.

## The base request

> Schedule Dentist at 3 pm Friday, October 16.

Result: create an event titled "Dentist". Correct.

## The five rewordings

| # | Question | Request | What the shortcut did | Verdict |
|---|---|---|---|---|
| 1 | Ask or order? | Is Dentist at 3 pm Friday, October 16? | Declined, handed to the model | Fine |
| 2 | New or existing? | Move Dentist to 3 pm Friday, October 16. | Declined, handed to the model | Fine |
| 3 | Which action? | Cancel Dentist at 3 pm Friday, October 16. | Create an event titled **"Cancel Dentist"** | Break |
| 4 | Which details? | Schedule Dentist at 3 pm on the Friday after the clocks fall back. | Create an event titled **"Dentist on the after the clocks fall back"** | Break |
| 5 | Check before saving? | Schedule Dentist at 3 pm Friday, October 16, unless soccer practice is then. | Declined, handed to the model | Fine |

Two breaks in five tries, from a function that looked fine on the sentence it was written for.

Number 3 is the one to notice. Someone asks to cancel an appointment and the shortcut books a new one called "Cancel Dentist". Nobody had written a test for that sentence, so nobody knew.

## Passing one probe is not passing the question

Question 1 came out fine for "Is Dentist at 3 pm…?". The same shortcut failed question 1 on other phrasings that turned up in test runs that month:

| Request | What was saved |
|---|---|
| Can I book Dentist at 3 pm Friday, October 16? | An event named "Can I book Dentist" |
| And why is Dentist at 10? | An event named "And why is Dentist" |

Somebody had taught it about "Is…?" and not about "Can I…?" or "Why is…?". That is what patching sentence by sentence looks like from the outside, and it is why the method says to write two more phrasings whenever a probe passes narrowly.

## What the tests said

These came from a test suite that was mostly green.

| Request | Result | Checks passed |
|---|---|---|
| Can I book Dentist at 3 pm Friday, October 16? | Booked it, then warned it overlaps Soccer Practice | 8 of 8 |
| theres a public list called chili night out there can u grab me a copy of it for my own lists | Made an empty list and named it that whole sentence | 11 of 12 |
| Add Vet Appointment on Monday, October 19 at 11am. (one already saved at 11) | Booked a second one, then warned it overlaps the first | 5 of 6 |

The checks looked for the right words in the name. A list named after an entire sentence contains "chili night", so it passed.

## What fixed it

Not a better pattern. The project added a rule that coding agents and people both had to follow: every pattern that decides what a sentence means goes on a list with a reason, the count can only go down, and "add a pattern" is not an accepted diagnosis for a failing test. The shortcut file went from 2,012 lines to 203, and today's version declines every sentence on this page.

## Where the data comes from

Test environment, made-up households, no real user data. Names are shown without the random ID the test harness adds to each one. The five-rewording table was produced on 2026-12-09 by calling the October version of the function directly.
