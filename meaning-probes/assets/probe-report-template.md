# Meaning probe report: [agent name]

**Date:** [date]
**Build or version tested:** [commit, version or environment]
**How it was run:** [command, endpoint or harness]
**What could be observed:** [state before and after / tool calls / path / timing. Say what could not be observed.]

## Breaks found

One row per break, worst first.

| # | Question | Request (verbatim) | Expected | Actual | Path, time |
|---|---|---|---|---|---|
| 1 | [1 to 5] | | | | |

## Diagnosis

For each break: which of the four categories, and the evidence.

1. [Pattern interference / Missing context / Missing tool / Verification gap]. [Evidence.]

## Probes that passed

| Base request | Probes passed | Notes |
|---|---|---|
| | [for example 4 of 5] | |

## Tests that would not have caught these

[Any existing test that passes on the wrong state, and the assertion that lets it.]

## Recommended fixes

In order. Each one names the break it addresses.

1.

## Not covered

[Requests, tools or states that were not probed, and why.]
