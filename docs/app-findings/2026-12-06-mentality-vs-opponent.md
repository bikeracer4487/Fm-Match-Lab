# Mentality sized to the opponent gains nothing: no step for away matches or stronger sides from mentality alone

**Status:** provisional (the instant-result match plans themselves are not yet measured: how the game stores them is
still being worked out)
**Study:** docs/studies/46-mentality-vs-opponent.md · **Runs:** runs/study46-mentality (not committed) · **Game:** FM27 27.1.1 · **Finished:** 6 December 2026
**Evidence label for the app:** FM27 measured (FM27 Match Lab, Study 46), for mentality; the game-plan rules stay carried over

## Parameters

| Parameter | Now (app) | Now (evidence) | Measured | Suggested | Confidence |
|---|---|---|---|---|---|
| `EngineParameters.gamePlanAwaySteps` | 1 | derived | home against away, each mentality's gain over Positive: −0.058 to +0.033 xPts a game (SE about 0.03), none solid (Defensive relatively better away, t −2.1, one of 7); best level per third of strength gap × venue, out of sample: +0.004 (t 0.3) | 0, or keep 1 only if the rules it selects between stay equivalent (they do now: the stronger and similar rules both start with Play for the win) | weak (it measures mentality, not plans) |
| `EngineParameters.gamePlanRules` (by strength) | use Play for the draw / Play for the win against much stronger and stronger, Play for the win / No game plan otherwise | carried over FM26 | gain of each mentality over Positive per 10 CA of strength in the user's favour: −0.018 to +0.011 xPts a game, none solid (largest abs t 2.0 among 7); every opponent was stronger, by 0 to 59 CA | keep for now; do not justify a change of plan by strength from mentality: the mentality part of a plan does not depend on the opponent's strength | weak |
| `gamePlanRules` avoid lists (sit-deep plans) | avoid Settle for a draw, Strangle the game, Smash and grab | carried over FM26 + FM27 lab (defensive presets) | Very defensive held for 90 minutes: −0.015 xPts a game (t −1.0): it cuts xG for by 0.19 and xG against by 0.15. Very attacking: −0.043 (t −2.7) | keep the avoid lists; their cost, if real, comes from the plans' shape, instructions or substitutions, not from a lower mentality | weak |
| a mentality advice (none in the app) | none | — | Very defensive to Attacking within ±0.025 xPts a game of Positive (abs t ≤ 1.6); Very attacking −0.043 (t −2.7), 2.0 a 46-match season | if the app ever advises a mentality: keep one level for every match, never Very attacking | likely for Very attacking, weak for the rest |

Every number is per game for the whole team. A 46-match season is ×46.

## How to convert

- **xPts** is expected points from the match's xG (Poisson), 3 × P(win) + P(draw).
- **Strength gap:** the two starting elevens' average current ability, the user's minus the opponent's. Study 20 found
  CA itself plays no part in the match; here it is only a summary of how much better the opponent's players are.
- **Policies** were chosen on half of each fixture's seeds and scored on the other half, then the reverse, so they
  are not inflated by selection.
- **The assistant's in-match management** (Positive at kick-off, raised when behind) scored −0.003 a game against
  Positive held (t −0.2). If "Play for the win" is what sets that behaviour in instant results (likely, not proven),
  then Play for the win is worth the same as any held level from Very defensive to Attacking.

## What was measured

- The user's current squad and saved tactic (Positive) against all 74 fixtures of the season from the save (41
  opponents, both venues where the season has both), each opponent with its current squad and its AI manager's
  eleven and tactic. Familiarity held at 70, the assistant making substitutions.
- Each mentality from 1 to 7 held for the whole match by the host (the in-match manager otherwise resets it to
  Positive at kick-off), and the assistant managing mentality: 8 conditions × 74 fixtures × 30 seeds, 17,745 replays.

## Caveats

- **Every opponent was stronger** (by 0 to 59 CA). Nothing here covers weaker opponents.
- **One club, one season.**
- **A held mentality is not a game plan.** The plans also change shape, instructions and substitutions with the
  score and the clock; none of that was tested.
- **Familiarity is fixed at 70**, so changing mentality costs nothing here.

## Not answered

- Which instant-result match plan to choose, and whether that depends on the opponent: needs the plan's encoding in the
  saved match, then the plans as conditions on these fixtures.
- The coach's per-match recommendation: not available for these fixtures, so not scored (`--advice` in the study's
  script scores it once it is). The upper bound for any per-match rule here is +0.012 xPts a game (t 0.9).

**History:** 6 December 2026: first version.
