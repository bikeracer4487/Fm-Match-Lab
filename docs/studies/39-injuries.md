# Study 39: injuries in a match

**Status:** done, 2 December 2026, FM27 27.1.1.
- **Part 0:** the engine's injury was found, then counted over 1,995 replays.
- **Part A:** 39,982 random replays.
- **Design:** the lineup app wrote it (its `2026-12-02-fm27-injuries-in-a-match-lab-study-design.md`).

**Question.** Is a tired, jaded, unsharp or injury-prone player injured more often in a match, and by how much?

**In short:**
- **Condition at kick-off drives injuries, but only below about 75%.**
  - Against 95-100%, the risk is ×1.13 at 85-89%, ×1.32 at 75-79% and ×1.49 at 70-74%.
  - Below that it climbs fast: ×2.7 at 65-69%, ×6 at 60-64%, ×24 at 50-54%.
- **Injuries come late, when the in-match condition is low.**
  - 86% are in the second half.
  - A man who kicked off at 50-64% was hurt at a median of 28% in-match condition, at minute 77.
- **Jadedness barely matters:** ×1.12 at 800-1,000 against 0.
- **Sharpness matters only through condition:** 1.01 per 10 points when condition is 75% or more.
- **Injury Proneness matters:** ×1.03-1.05 a point, ×1.5 for 16-20 against 1-5. The engine reads it.
- **The risks multiply** in the app's range.
- **A substitute is hurt at about a fresh starter's rate a minute.**
- **Every injury ended the player's match.** No measure of how long he is out was found in the engine.

## Part 0: the injury

- **How it shows:** the engine records an injury as incident type 6, at its minute.
  - The same minute is in the player's match record (+0xb4 of his match totals).
  - He leaves the pitch for good, keeping his slot, and a replacement comes on within about a minute.
- **How it was found:** with every player at Injury Proneness 20 and 60% condition there were 37 injuries, against 2 at Injury Proneness 1 and 100%.
- **The runner now records each injury:** the player, the minute, whether he started, the minute he left, his replacement and his in-match condition. It counts the replacement as a substitution.
- **The count:** 1,995 of Study 36's configurations were replayed (the tested side at 70-100% condition). 1 starter in 179 was injured a match, so Part A was run (the design's threshold is 1 in 200).
- **No check against the game.** The only engine injury to the user's side among the saved matches is in a friendly from before the app's history.

## Part A: the run

- **Matches:** Study 34's 20 saved matches, as saved, with the assistant managing.
- **Draws for every starter of the tested team:**
  - condition 50-100%;
  - sharpness 35-100%;
  - jadedness 0 (half) or 400-1,000;
  - Injury Proneness 1-20.
- **Pilot (passed):** the written values were in the engine's input. With the XI at Injury Proneness 20 there were 40 injured starters in 320 replays, against 16 at 1.
- **The run:** 439,802 starters and 19,735 injuries, with Poisson fits per minute on the pitch and a constant per match and position group.

| Condition at kick-off | Per 1,000 starters a match (SE) | Ratio |
|---|---|---|
| 95-100 | 8.7 (0.4) | 1.00 |
| 85-89 | 9.8 (0.5) | 1.13 |
| 75-79 | 11.5 (0.5) | 1.32 |
| 70-74 | 13.0 (0.6) | 1.49 |
| 65-69 | 23.2 (0.7) | 2.68 |
| 60-64 | 52.3 (1.1) | 6.0 |
| 50-54 | 208 (2.2) | 24.0 |

**Ratios per step**, fitted over 75-100% condition, the app's range:
- 10 points less condition: 1.16;
- 100 more jadedness: 1.013;
- one point more Injury Proneness: 1.046;
- 10 points less sharpness: 1.01.

**By position:** centre backs are hurt at 0.23 of an attacking midfielder's rate, strikers 0.42, DMs 0.65 and full backs 0.90. The goalkeeper is hurt at 0.04.

**A season of 46 matches for one starter,** from a base of 0.46 injuries:

| Played every match at | Extra injuries a season |
|---|---|
| 80% condition instead of 100% | +0.14 to +0.16 |
| 70% condition | +0.23 |
| 65% condition | +0.8 |
| Jadedness 700 instead of 0 | +0.05 |
| Injury Proneness 15 instead of 5 | +0.15 to +0.26 |

## Interpretation

- **The app's 85% condition floor is stricter than injuries require.** The risk is small down to 70% and steep below it, so a hard floor at 70% with the risk priced above it fits the engine.
- **The jadedness rest rule has no injury basis in a match** (under the design's 1.2). Its basis is the match cost, Study 34.
- **The injury-prone need a higher condition floor,** worth about 3 points of Injury Proneness for every 10 points of condition. A lower jadedness limit would do little: jadedness barely moves the risk.

## Caveats

- **A match only,** not training or recovery.
- **The written values are not the player's own.** Age and Natural Fitness are as saved.
- **Two saves.** The assistant manages.
- **Not checked against the game.**
- **The length of an absence is not measured.**

## Findings for the app

`docs/app-findings/2026-12-02-injuries.md`.

## Reproduce

```sh
P=port/validation/study39_injuries.py
.venv/bin/python $P count runs/study39-part0 --configs 2000     # Part 0: injuries over Study 36's configurations
.venv/bin/python $P build runs/study39-injuries --configs 40000 # Part A: Study 34's 20 matches
.venv/bin/python $P pilot runs/study39-injuries --workers 6     # must print PILOT PASS
.venv/bin/python $P run runs/study39-injuries --workers 6 && .venv/bin/python $P report runs/study39-injuries
```
