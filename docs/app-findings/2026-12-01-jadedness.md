# Jadedness in a match: no cost up to 400, then a modest one; the app's steps are far too harsh

**Status:** provisional: Study 34 Part 2 (one player at a time, jadedness and sharpness together) is running. The kick-off drop (Part 1) is final. Recovery and injury effects are not measured.
**Study:** docs/studies/32-jadedness.md · **Runs:** runs/jadedness (not committed) · **Game:** FM27 27.1.1 · **Finished:** 1 December 2026
**Evidence label for the app:** FM27 measured (FM27 Match Lab, Study 32)

## Parameters

E = the per-player cost in attribute points (how many points worse on every attribute an outfield starter would have
to be to cost as much); same meaning as in `2026-12-01-condition-sharpness.md`. Factors as there:
factor = 1 − E × ΔR / R̄ (ΔR ≈ 5.26 under straight-line scaling; R̄ = the XI's average slot rating).

| Parameter | Now (app) | Now (evidence) | Measured | Suggested at R̄ = 50 / 60 | Confidence |
|---|---|---|---|---|---|
| `jadednessSteps` up to 400 | 1.00 | derived (this design's call) | no cost at −500, 0, 200, 400 (whole squad, all abs t ≤ 1) | 1.00 (now FM27 measured) | solid |
| `jadednessSteps` up to 500 (new step) | 0.70 | carried over | whole squad −0.087 xPts (t −2.2); per player E = 0.2 | 0.98 / 0.98 | likely |
| `jadednessSteps` up to 600 (new step) | 0.70 | carried over | whole squad −0.249 (t −6.2); E = 0.7 | 0.93 / 0.94 | solid |
| `jadednessSteps` up to 700 | 0.70 | carried over | whole squad −0.344 (t −8.9); E = 0.9 | 0.90 / 0.92 | solid |
| `jadednessSteps` up to 850 (new step) | 0.40 (`jadednessAbove`) | carried over | whole squad −0.474 (t −11.5); E = 1.3 | 0.87 / 0.89 | solid |
| `jadednessSteps` up to 1,000 (new step) | 0.40 (`jadednessAbove`) | carried over | whole squad −0.658 (t −17.1); E = 1.8 | 0.81 / 0.85 | solid |
| `jadednessAbove` | 0.40 | carried over | 1,000 is the game's top (`jadednessCeiling`); 1,500 written anyway: E = 2.6 | the 1,000 value (0.81 / 0.85) | solid |
| `jadedThreshold` | 400 | FM27 observation | the in-match cost starts between 400 and 500 | keep 400; label FM27 measured for the match cost | solid |

The steps give a player at or below `upTo` that factor, so each suggested factor is the cost at the step's top
(slightly harsh within the step). A curve through (400, 1.00), (500, 0.98), (600, 0.93), (700, 0.90), (850, 0.87),
(1000, 0.81) would be smoother.

For scale: the app's ×0.70 equals about 2.9 attribute points at R̄ 50 and ×0.40 about 5.7; the engine charges 0.2-0.9
and 1.3-1.8. A starter at 700 costs about what 90% condition costs; at 1,000 about 85% condition.

## The kick-off drop in sharpness (Study 34 Part 1)

The engine lowers a jaded player's match sharpness when the match starts. This is read from each player's record after
the engine's preparation, with no match played: 453 players in 12 preparations of 4 saved matches from both saves,
starters and substitutes on both sides. Every pair of saved sharpness (100, 90, 75, 60, 50, 35%) and jadedness (0, 300,
400, 500, 600, 700, 850, 1,000) was written for at least 9 players, half at 100% condition and half at 70%.

**The formula, as the app should apply it to the sharpness it imports (FMRTE's stored value, before the drop):**

    if jadedness > 383:  kick-off sharpness = max(50%, saved sharpness − (jadedness − 383) ÷ 20)
    otherwise:           kick-off sharpness = saved sharpness

- **Threshold:** 383, fitted. At exactly 400 the drop is 0 to 1.3 points, and whether a player is touched varies a
  little by player. The app's `jadedThreshold` of 400 is close enough.
- **Rate:** 1.00 sharpness point per 20 jadedness. The form is points, not a share: the same number of points at 100,
  90 and 75%. A share of the saved sharpness fits twice as badly (residual SD 1.48 points against 0.78).
- **Floor: 50%.** No jaded player kicks off below it.
- **A jaded player saved below 50% is lifted to 50%.** At 35% sharpness and jadedness 500 or more, every player read
  kicks off at 50%. This is in the formula: max(50%, …).
- **Spread:** residual SD 0.78 points. The largest miss in Part 1 was 2.2 points away from 400. In Study 34's checks
  one starter misses by 2.9, so the pilot allows 3.5.
- **What else moves it:** nothing the app needs. Each of these changes the drop by less than half a sharpness point
  (about 0.03 attribute points):
  - Natural Fitness above 13: −0.45 points, t −5.6;
  - Stamina above 13: +0.2, t 2.5;
  - condition 70% against 100%: +0.13, t 1.6;
  - substitute against starter: +0.08, t 1.0;
  - age: +0.04.
- **Unchanged:** a substitute's sharpness is lowered too. Condition and the second sharpness field are never changed.

Measured sharpness points taken off, means over 9-10 players (the full table, with ranges, is in Study 34's page):

| Saved sharpness | 300 | 400 | 500 | 600 | 700 | 850 | 1,000 |
|---|---|---|---|---|---|---|---|
| 100% | 0 | 0.6 | 5.5 | 10.6 | 15.8 | 23.6 | 30.8 |
| 90% | 0 | 0.7 | 5.7 | 10.9 | 16.3 | 23.2 | 30.7 |
| 75% | 0 | 1.1 | 6.2 | 11.2 | 15.4 | 23.4 | 25.0 (floor) |
| 60% | 0 | 1.3 | 5.5 | 9.9 (floor) | 10 (floor) | 10 (floor) | 10 (floor) |
| 50% | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 35% | 0 | lifted for some | −15 (lifted to 50) | −15 | −15 | −15 | −15 |

What the drop costs in a match, and whether anything is left over once it is counted, is Study 34 Part 2 (running).

## How to convert

Per player = the whole squad's cost ÷ 11 (every player of the squad was set to the level); E = per-player xPts ÷ 0.034
(the value of one attribute point on every attribute of an outfield starter of this squad, Study 31 Part A); then the
factor formula above, with the app's own ΔR and R̄.

## What was measured

12 of the user's saved matches × 30 seeds, replayed unchanged and with the whole squad (starters and substitutes) at
−500, 0, 200, 400, 500, 600, 700, 850, 1,000 and 1,500, the assistant managing live. The saved squads were at −500 to
+320 (average −100), i.e. at no cost.

## Caveats

- Whole squad, not one player: ÷ 11 assumes the costs add up over players (true for condition and sharpness,
  not checked for jadedness), and part of the cost may come from jaded substitutes (the assistant made 0.5-0.65 fewer
  substitutions at 400 and above).
- One squad (lower league), 12 matches.

## Not answered

- Jadedness's effect on recovery (`conditionRecoveryByJadedness`) and injury risk: outside a single match.
- `jadednessPerMatch`, `jadednessRecoveryPerDay`: between matches.
- Rest advice (`restLimitRules`, `holidayMargin`): this only says the in-match cost is small until about 600; the
  case for resting at 400-600 rests on recovery and injury, not on match performance.

**History:** 1 December 2026: first version. Same day: the kick-off sharpness mechanism added; provisional until Study 34. Same day: Study 34 Part 1's formula (floor 50%, lift) replaces the first reading.
