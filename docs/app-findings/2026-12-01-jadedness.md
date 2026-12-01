# Jadedness in a match: no cost up to 400, then a modest one; the app's steps are far too harsh

**Status:** final for the in-match cost (one run). Recovery and injury effects are not measured.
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

**History:** 1 December 2026: first version.
