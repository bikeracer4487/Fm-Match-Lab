# The app's eleven in play: +0.18 expected points a game over a pick by rating when players are tired, almost all from fitness; the 70% floor confirmed (+0.03); the familiarity cost earns its place; the role share does not matter

**Status:** final for the app at commit 7228d6b. The app's commits of 3 December (fd9edbd) are tested only where
noted.
**Study:** docs/studies/41-app-lineup.md · **Runs:** runs/study41-app-lineup (not committed) · **Game:** FM27 27.1.1 · **Finished:** 3 December 2026
**Evidence label for the app:** FM27 measured (FM27 Match Lab, Study 41)
**App tested:** LineupEngine at commit 7228d6b, run through the lab's harness `private/app_select` (not committed).
- `LineupSelector.select` with the tactic built from each saved match's slots, importance high, `isNextFixture` true.
- When the condition floor left slots unfilled, the harness filled them by a second call with the floor at 0, keeping the
  first call's picks.

## Parameters

| Parameter | Now (app at 7228d6b → now at fd9edbd) | Now (evidence) | Measured | Suggested | Confidence |
|---|---|---|---|---|---|
| `conditionFloor` | 0.85 → **0.70** | carried over → FM27 measured (Study 39) | 0.70 against 0.85, in play: +0.029 xPts a game (SE 0.010, t 3.0), +1.3 a season; where 0.85 left enough players +0.037 (SE 0.012, t 3.2); with saved fitness the same eleven | keep 0.70; the app's change is confirmed | solid |
| `familiarityCost` | `FamiliarityCost(perPoint: 0.05, heldAt: 5)` | FM27 measured | switched off: −0.051 a game (SE 0.011, t −4.4) with drawn fitness; −0.060 (SE 0.030, t −2.0) with saved fitness | keep; its size was not varied | solid |
| `RatingProfile.roleShare` (outfield) | 0.30 → **0.05** | derived → FM27 measured (the app's scoring of Studies 38 and 40) | 0.08 against 0.30: −0.002 a game (SE 0.009); half the elevens change (54%, 1.6 places) | keep 0.05: the selection's results do not depend on it in this range | solid that it does not matter (95% limits ±0.02 a game) |
| `injuryProneFloor` | (none) → `InjuryProneFloorRule(fromInjuryProneness: 15, floor: 0.75)` | derived | not tested | — | — |
| the fitness costs as a whole (`conditionCost`, `sharpnessCost`, `kickOffSharpness`) | as at 7228d6b | FM27 measured | the app against the app picking as if everyone were fit: +0.151 a game (SE 0.011, t 13.2), +7.0 a season, with drawn fitness; +0.010 below the app (SE 0.022) with saved fitness | keep | solid |
| the rating as a whole (`RatingProfile` standard) | as at 7228d6b | mixed | the app picking as if everyone were fit, against a pick by in-possession position rating that also ignores fitness: +0.023 a game (SE 0.011, t 2.2) with drawn fitness; −0.005 (SE 0.020) as saved | no change suggested; the rating adds little over a pick by position rating | likely |

All costs are for the whole eleven, per game, and the season is 46 matches.

**The app against the alternatives, with fitness drawn** (1,140 states):
- against a pick by position rating: +0.176 a game (SE 0.011, t 15.7), +8.1 a season;
- against the saved eleven: +0.170 (SE 0.011, t 15.1), +7.8 a season.

**With fitness as saved** (19 matches), the app, the saved eleven and the pick by position rating are within ±0.025 a
game of each other (SE 0.020-0.026).

## How to convert

No conversion is needed: every number is already the app's own selection, played.

- The floor and the role share the app adopted on 3 December are what this study supports.
- The 70% floor's gain comes from picking sharper men in the 70-84% condition band. The cost curve
  (`conditionCost`) then decides instead of the floor.
  - With the 70% floor the starters averaged 94.7% condition and 85.2% sharpness, against 95.7% and 82.6% with the 85% floor.
  - It fielded 0.22 starters a match below 75% condition, against 0.13.
- The injury price of the 70% floor is about 0.0004 extra injuries a match: 0.09 more starters below 75% condition,
  at Study 39's extra 4.3 injuries per 1,000 such starters. It does not change the verdict.

## What was measured

- Study 37's 19 saved matches, the saved tactic, the assistant managing; the goalkeeper the match's own.
- **Part A:** the squad's fitness as saved, 40 seeds a match.
- **Part B:** 1,140 states (60 a match, 4 seeds each). Every outfield squad member got:
  - condition 100% (35%) or 65-99%;
  - sharpness 100% (35%) or 40-99%;
  - jadedness 0 (60%) or 250-900.
- **Arms:** seven picks per state, each eleven replayed on the state's seeds. 32,406 replays.
  - The pick by position rating is the lab app's "Pick by position": each slot in turn takes the best unused player
    by his rating for the slot's in-possession position.
- **Placing an eleven:** a chosen man's whole record is moved into the slot's roster place. The place keeps its name,
  id and cohesion.

## Caveats

- **One squad and its saved tactic.**
- **Importance high in every state,** so the jadedness rule (`jadedThreshold`) never applied.
- **One match at a time.** The planner, fatigue carried between matches and injury absences are not in the result.
- **The refill was the harness's, not the app's.** In 363 of 1,140 states the 85% floor left too few players (one to
  six slots). The 70% floor's gain is measured where this did not happen.
- **Not tested from the app's commits of 3 December:** the injury-prone floor, the four new emphasis cells (Study 40)
  and the league-points changes.

## Not answered

- The best size of `familiarityCost`. Only on and off were tested.
- Whether the app's rating beats the user's own choice of eleven when the whole squad is fit. Part A cannot tell them
  apart: the margin is ±0.05 a game.
- A rerun on the app's current commit (fd9edbd) would check the injury-prone floor and the emphasis cells together.
  It needs about 2 hours on 10 workers.

**History:** 3 December 2026: first version.
