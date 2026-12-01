# Findings for the lineup app

One file per finding that changes a number in the lineup app (the FM27 lineup optimizer, a separate repository that
reads this clone). Each file is written to be ingested as it stands: it names the app's parameters, says what they
are now and what the lab measured, and how to turn the measurement into the app's value. The study pages in
`docs/studies/` keep the full results; these files carry only what the app needs.

Name: `YYYY-MM-DD-<topic>.md`, dated the day the runs finished. Update a file in place when a later run refines it, and
say what changed in its **History** line. Mark a file **superseded** in its first line, with a link, rather than
deleting it.

## Layout

```markdown
# <Finding in one line>

**Status:** final | provisional (what is still running) | superseded by <file>
**Study:** docs/studies/NN-<page>.md · **Runs:** runs/<folders> (not committed) · **Game:** FM27 <version> · **Finished:** <date>
**Evidence label for the app:** FM27 measured (FM27 Match Lab, Study NN)

## Parameters

| Parameter | Now (app) | Now (evidence) | Measured | Suggested | Confidence |
|---|---|---|---|---|---|
| `EngineParameters.<name>` <point> | <value> | carried over / derived / … | <number, SE or t> | <value for the app> | solid (abs t ≥ 3) / likely (2-3) / weak |

## How to convert
<the formula from the measured cost to the app's value, with every constant and its source; what the app must compute
itself (e.g. its own ratings)>

## What was measured
<design in three lines: matches, replays, what was varied>

## Caveats
<what the numbers do not cover; levels not tested>

## Not answered
<parameters the study bears on but could not settle>

**History:** <date>: <what changed>
```

Rules: no names from a save (players, the manager); clubs only as "the user's club". Costs are per game and per
season (× 46) for ONE player unless the file says otherwise. Give the standard error or t of every measured number.
