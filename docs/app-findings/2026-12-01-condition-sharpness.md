# One starter's condition and sharpness: measured costs for the condition and sharpness curves

**Status:** provisional: Part A (the user's own squad, 15,000 replays) is running and will refine the values; the
curve shape and the form below will not change.
**Study:** docs/studies/31-player-condition-sharpness.md · **Runs:** runs/study31-level08, -level12, -level16,
-tactic-wolverine, -tactic-gegenpress, -tactic-tikitaka12 (not committed) · **Game:** FM27 27.1.1 · **Finished:** 1 December 2026
**Evidence label for the app:** FM27 measured (FM27 Match Lab, Study 31)

## Parameters

Cost C = expected points per game lost when ONE outfield starter is at that level instead of 100%, pooled over six
runs (about 30,000 replays; standard error 0.003 for each). E = the same cost in attribute points: how many in-game
points lower on every attribute the player would have to be to cost as much (C ÷ 0.032, the measured value of one
point on every attribute of an outfield starter).

| Parameter | Now (app) | Now (evidence) | Measured C | E | Suggested (level-12 starter) | Confidence |
|---|---|---|---|---|---|---|
| `conditionCurve` 0.90 | 0.94 | derived | −0.037 (t −12) | 1.2 | 0.90 | solid |
| `conditionCurve` 0.85 (new point) | (interpolated 0.88) | — | −0.054 (t −18) | 1.7 | 0.86 | solid |
| `conditionCurve` 0.80 | 0.82 | derived | −0.067 (t −22) | 2.1 | 0.83 | solid |
| `conditionCurve` 0.70 (new point) | (interpolated 0.70) | — | −0.100 (t −33) | 3.1 | 0.74 | solid |
| `conditionCurve` 0.60 | 0.58 | derived (guess) | −0.136 (t −45) | 4.3 | 0.65 | solid |
| `conditionCurve` 0.00 | 0.30 | derived (guess) | not tested | — | keep, label derived | — |
| `sharpnessCurve` 0.90 (new point) | (interpolated 0.97) | — | −0.008 (t −2.7) | 0.3 | 0.98 | likely, small |
| `sharpnessCurve` 0.75 | 0.92 | derived | −0.031 (t −10) | 1.0 | 0.92 | solid |
| `sharpnessCurve` 0.60 (new point) | (interpolated 0.84) | — | −0.055 (t −18) | 1.7 | 0.86 | solid |
| `sharpnessCurve` 0.50 | 0.78 | derived | −0.067 (t −22) | 2.1 | 0.83 | solid |
| `sharpnessCurve` 0.35 | 0.70 | derived (guess) | −0.087 (t −29) | 2.7 | 0.77 | solid |
| `sharpnessCurve` 0.00 | 0.70 | derived (guess) | not tested | — | keep, label derived | — |
| `conditionFloor` | 0.85 | carried over | 85% costs E = 1.7 | — | a rule, not a factor: a fully fit backup more than about 2 attribute points worse is the worse choice | solid |
| `assumedMinutes` | 90 | derived | starters at 100% play 93.5 (stoppage time included); at 60% condition 82 | — | 93.5, or by condition | solid |

## How to convert

The app multiplies a slot rating R (0-100) by the factor. To make the app value a tired player the way the engine does:

    factor = 1 − E × ΔR / R

where ΔR is how much the app's rating of that player in that slot rises when every attribute is one point higher
(the app computes it from its own `RatingProfile`), and E is from the table. The "Suggested" column assumes the rating
is proportional to the attribute level, so ΔR / R = 1/12 for a level-12 player: a first approximation only. With the
app's own ΔR / R the factors will move a little; recompute them rather than copying the column.

**The form (multiplier or subtracted cost) is settled: keep the multiplier.** Within a match, a starter whose
attributes are better than the others' loses more when tired or unsharp, close to what a multiplier predicts: per
attribute point −0.008 xPts at condition 60% (t −5.1; a multiplier predicts −0.011) and −0.008 at sharpness 35%
(t −5.2; predicted −0.007); five of the six runs show it on their own. Raising every player in the match (ability 8, 12, 16) does not change the cost (p 0.11),
so what matters is quality relative to the others on the pitch, which is what the app compares.

**Per position: no.** No position group has its own curve (the outlier changed from run to run); keep one outfield
curve. `positionConditionLoad` is about condition lost during a match, which this study did not measure.

**Goalkeeper:** low condition costs points like an outfield player (60%: −0.062 xPts, t −6.1). Low sharpness costs
real goals without more xG against (+0.13 to +0.22 goals a game at 75% and below, t 4.5 to 7.5): use the outfield
sharpness curve for goalkeepers too; expected points understate their cost.

## What was measured

Every starter of the user's team got a random condition (100% half the time, otherwise 90/85/80/70/60), a random
sharpness (100% half the time, otherwise 90/75/60/50/35) and all attributes ±3 at random, in every replay; one
regression with a constant per saved match. Six runs of 5,000 replays: every player of both sides levelled to 8, 12
and 16 on the saved tactics, and at 12 under three tactics (the user's WOLVERINE, Gegenpress, Tiki-Taka) with
familiarity held at 80. The assistant manages substitutions, so the costs include earlier substitutions, as in the game.

## Caveats

- Levelled squads: typical players in an even match. Part A (the user's own squad) is running.
- Below 60% condition and 35% sharpness: not tested.
- Tactic: condition costs are the same under all three tactics (p 0.81). The two presets pay the same for low
  sharpness (p 0.69); the user's own tactic (WOLVERINE) pays about 0.02-0.03 a game more at sharpness 60-90%
  (p 0.008 against Tiki-Taka, 0.07 against Gegenpress). If the app wants it: for that tactic, about 0.01-0.02 lower
  sharpness factors at 60-90%; otherwise one curve for all tactics.
- One player at a time. The whole squad's cost is about the sum of the players' (Part B), so the factors can be
  applied player by player.

## Not answered

- `matchConditionCost`, `staminaCostPerPoint`, `positionConditionLoad` (condition lost during a match): needs the
  host to report each player's condition at full time.
- Recovery, sharpness gain and decay between matches: outside a single replay.

**History:** 1 December 2026: first version from the six levelled and tactic runs; the same day, Tiki-Taka rerun on
the same 12 matches as the other tactics and every number recomputed with it.
