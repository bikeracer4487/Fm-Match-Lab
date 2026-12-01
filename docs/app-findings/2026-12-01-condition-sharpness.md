# One starter's condition and sharpness: measured costs for the condition and sharpness curves

**Status:** final (seven runs: six on levelled squads, one on the user's own squad).
**Study:** docs/studies/31-player-condition-sharpness.md · **Runs:** runs/study31-level08, -level12, -level16,
-tactic-wolverine, -tactic-gegenpress, -tactic-tikitaka12, -partA (not committed) · **Game:** FM27 27.1.1 · **Finished:** 1 December 2026
**Evidence label for the app:** FM27 measured (FM27 Match Lab, Study 31)

## The number to use: E, the cost in attribute points

E = how many in-game points lower on every attribute an outfield starter would have to be to cost as much as being at
that level instead of 100% (cost in expected points ÷ the measured value of one point on every attribute of that
starter, 0.028-0.036 depending on run and position mix). E is the same in all seven runs: at ability 8, 12 and 16, under
three tactics, and on the user's own squad (Part A, real players, 15,000 replays). That stability is why the app
should take E, not a factor, from the lab.

| Level | E (mean of 7 runs, SE) | Range over the runs | Part A (user's squad) | Cost, Part A, xPts per game (t) |
|---|---|---|---|---|
| condition 90% | 1.1 (0.08) | 1.0-1.6 | 1.0 | −0.033 (−6.9) |
| condition 85% | 1.7 (0.06) | 1.4-1.9 | 1.6 | −0.055 (−11.4) |
| condition 80% | 2.1 (0.05) | 1.9-2.3 | 2.3 | −0.078 (−16.3) |
| condition 70% | 3.2 (0.11) | 2.8-3.6 | 3.3 | −0.113 (−23.8) |
| condition 60% | 4.3 (0.17) | 3.5-4.8 | 4.5 | −0.153 (−31.9) |
| sharpness 90% | 0.2 (0.12) | −0.1-0.9 | 0.2 | −0.007 (−1.5) |
| sharpness 75% | 1.0 (0.13) | 0.5-1.4 | 1.0 | −0.034 (−7.1) |
| sharpness 60% | 1.7 (0.09) | 1.3-2.0 | 1.6 | −0.055 (−11.6) |
| sharpness 50% | 2.1 (0.11) | 1.8-2.6 | 2.2 | −0.075 (−15.4) |
| sharpness 35% | 2.7 (0.08) | 2.4-3.1 | 2.8 | −0.097 (−20.2) |

Per season (× 46), one starter at 60% condition in every game costs the user's squad about 7 expected points; at 80%
about 3.6.

## Parameters

| Parameter | Now (app) | Now (evidence) | Measured (E) | Suggested at R̄ = 50 / 60 | Confidence |
|---|---|---|---|---|---|
| `conditionCurve` 0.90 | 0.94 | derived | 1.1 | 0.88 / 0.90 | solid |
| `conditionCurve` 0.85 (new point) | (interpolated 0.88) | — | 1.7 | 0.82 / 0.85 | solid |
| `conditionCurve` 0.80 | 0.82 | derived | 2.1 | 0.78 / 0.81 | solid |
| `conditionCurve` 0.70 (new point) | (interpolated 0.70) | — | 3.2 | 0.67 / 0.72 | solid |
| `conditionCurve` 0.60 | 0.58 | derived (guess) | 4.3 | 0.55 / 0.62 | solid |
| `conditionCurve` 0.00 | 0.30 | derived (guess) | not tested | keep, label derived | — |
| `sharpnessCurve` 0.90 (new point) | (interpolated 0.97) | — | 0.2 | 0.98 / 0.98 | likely, small |
| `sharpnessCurve` 0.75 | 0.92 | derived | 1.0 | 0.90 / 0.91 | solid |
| `sharpnessCurve` 0.60 (new point) | (interpolated 0.84) | — | 1.7 | 0.82 / 0.85 | solid |
| `sharpnessCurve` 0.50 | 0.78 | derived | 2.1 | 0.78 / 0.82 | solid |
| `sharpnessCurve` 0.35 | 0.70 | derived (guess) | 2.7 | 0.71 / 0.76 | solid |
| `sharpnessCurve` 0.00 | 0.70 | derived (guess) | not tested | keep, label derived | — |
| `conditionFloor` | 0.85 | carried over | 85% costs E = 1.7 | a rule, not a factor: a fully fit backup more than about 1.7 attribute points worse (on the slot's attributes) is the worse choice for this one match | solid |
| `assumedMinutes` | 90 | derived | starters at 100% play 93.8 (stoppage time included); at 60% condition 82.7 (Part A) | 94, or by condition | solid |

R̄ = the average slot rating (0-100) of the starting XI. Under the straight-line scaling, R̄ 50 is a squad of about
10-11 on its slot attributes (the user's squad averages 10.0 over all attributes, so about here), R̄ 60 about 12.
At R̄ about 60 the app's present curve is within about 0.06 of these: too lenient at condition 90% (0.94), a little
harsh at sharpness 35-50%. For a squad like the user's (R̄ about 50), condition costs more than the app assumes at 90
and 80%.

## How to convert

The app multiplies a slot rating R (0-100) by the factor. A factor that makes a tired player's rating equal to the
rating of the same player E points worse on every attribute:

    factor = 1 − E × ΔR / R̄

- **ΔR** = how much the slot rating rises when every attribute is one point higher. Under the straight-line scaling
  ((v − 1)/19) that is 100/19 ≈ 5.26 for every player and slot; under a profile with attribute curves the app computes it
  from its own `RatingProfile` (the curve's slope at the player's values).
- **R̄**: use the average rating of the starting XI, giving one factor per level for the whole team (the app's present
  multiplier form). Using each player's own R instead would give every player the same absolute loss.

**Which of those two is right: in between.** Within a match, a starter whose attributes are higher than his team-mates'
loses more when tired or unsharp, as a multiplier says, but only about half as much more as a full multiplier predicts
(pooled over seven runs, per attribute point: −0.0074 xPts at condition 60%, t −5.8; −0.0078 at 70%, t −6.1; −0.004 to
−0.007 at sharpness 75% and below, t −3.2 to −5.5; nothing at condition 85-90% or sharpness 90%; a multiplier on R̄
predicts about −0.012 to −0.017 at condition 60%). The difference is small in practice: for a starter two points above
his team-mates at 60% condition, about 0.01-0.02 xPts a game. Raising every player in the match (ability 8, 12, 16)
leaves E unchanged, so R̄ belongs in the formula, not a fixed curve for every squad: a stronger squad gets milder factors.

**Per position: no.** No position group has its own curve in any run; where one position's cost differed (DM in Part A,
cheaper at condition 60% and sharpness 35%), its attribute value was lower by the same proportion, so its E was the
same. Keep one outfield curve. `positionConditionLoad` is about condition lost during a match, which this study did not
measure.

**Goalkeeper:** low condition costs points (60%: −0.050 xPts, t −3.2 on the user's squad; −0.062, t −6.1, levelled) and
goals (+0.19 against, t 5.1). Low sharpness costs real goals without more xG against: +0.12 to +0.16 goals a game at
75% and below (t 3.3 to 4.2, user's squad; +0.13 to +0.22 levelled), i.e. worse shot-stopping. Use the outfield curves
for goalkeepers too; expected points understate their cost.

## What was measured

Every starter of the user's team got a random condition (100% half the time, otherwise 90/85/80/70/60), a random
sharpness (100% half the time, otherwise 90/75/60/50/35) and all attributes ±3 at random, in every replay; one
regression with a constant per saved match. Six runs of 5,000 replays on levelled squads (every player of both sides
at 8, 12 and 16 on the saved tactics; at 12 under three tactics with familiarity held at 80) and Part A: 15,000
replays on the user's own squad and opponents as saved (12 matches: League Two, League One, two cups). The assistant
manages substitutions, so the costs include earlier substitutions, as in the game.

## Caveats

- On the user's squad, condition cost a little more in expected points than on the levelled squads (60%: −0.153
  against −0.136; condition levels together p 0.007), but one attribute point was also worth more there (0.034 against
  0.032), so E is the same within its noise. Sharpness costs did not differ (p 0.47).
- Below 60% condition and 35% sharpness: not tested.
- Tactic: condition costs are the same under all three tactics (p 0.81). The two presets pay the same for low
  sharpness (p 0.69); the user's own tactic (WOLVERINE) pays about 0.02-0.03 a game more at sharpness 60-90%
  (p 0.008 against Tiki-Taka, 0.07 against Gegenpress). If the app wants it: for that tactic, about 0.01-0.02 lower
  sharpness factors at 60-90%; otherwise one curve for all tactics.
- One player at a time. The whole squad's cost is about the sum of the players' (Part B), so the factors can be
  applied player by player.
- Individual Stamina and Natural Fitness were moved with all other attributes (±3), not on their own: whether a
  high-Stamina player loses less at the same starting condition is not answered here.

## Not answered

- `matchConditionCost`, `staminaCostPerPoint`, `positionConditionLoad` (condition lost during a match): needs the
  host to report each player's condition at full time.
- Recovery, sharpness gain and decay between matches: outside a single replay.

**History:** 1 December 2026: first version from the six levelled and tactic runs; the same day, Tiki-Taka rerun on
the same 12 matches as the other tactics and every number recomputed with it; then Part A (the user's own squad) added,
the table restated in attribute points (E), the conversion corrected to the app's straight-line scaling (ΔR/R is
1/(v − 1), not 1/v, which made the first version's factors about 0.03 too mild) and to the XI's average rating, and
the form changed from "a multiplier" to "about half-way between a multiplier and a fixed cost".
