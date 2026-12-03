# Stamina does not change what low condition costs: keep one condition curve for every player

**Status:** final
**Study:** docs/studies/43-stamina-condition.md · **Runs:** runs/study43-stamina-condition (not committed) · **Game:** FM27 27.1.1 · **Finished:** 3 December 2026
**Evidence label for the app:** FM27 measured (FM27 Match Lab, Study 43)

## Parameters

| Parameter | Now (app) | Now (evidence) | Measured | Suggested | Confidence |
|---|---|---|---|---|---|
| `conditionCost` 0.90 | 1.1 | FM27 measured (Study 31) | 1.11 attribute points (SE 0.13) | keep 1.1 | solid |
| `conditionCost` 0.80 | 2.1 | FM27 measured (Study 31) | 2.41 (SE 0.13) | keep 2.1 (the two studies weighted by 1/SE² give 2.1) | solid |
| `conditionCost` 0.70 | 3.2 | FM27 measured (Study 31) | 3.36 (SE 0.13) | keep 3.2, or 3.3 to average the two studies | solid |
| `conditionCost` 0.60 | 4.3 | FM27 measured (Study 31) | 4.60 (SE 0.13) | keep 4.3, or 4.5 to average the two studies | solid |
| a Stamina term on `conditionCost` (none in the app) | none | — | −0.015 attribute points per Stamina level per 10 points below 100% (SE 0.006, t −2.3); per level at each condition: +0.05, −0.05, −0.02, −0.07 (each SE 0.03) | **do not add one**: no discount for high Stamina | solid (the largest effect allowed is under 0.3 attribute points over ±5 levels) |
| `staminaCostPerPoint` | 0.025 | FM27 measured (Study 36) | not measured here (condition loss during the match) | keep | — |

Every value in the table is for one outfield starter.

**Stamina's own value**, at any condition, is +0.0048 xPts a game per level (SE 0.0005): 0.14 attribute points, or
+0.22 a 46-match season. This agrees with Study 40, where Stamina is among the four most valuable attributes at 0.14 a
38-match season (0.0037 a game). Nothing new for the app's rating profile.

## How to convert

Nothing to convert: the suggestion is to leave the app as it is.

- E = cost in xPts ÷ 0.0338, the value of one point on every attribute of one starter (Study 34).
- The SE of E is the SE of the cost (0.0043) ÷ 0.0338.
- If the app wants one curve from both studies, it can average Study 31's seven runs and this one, weighting by
  1/SE² (Study 31's SEs: 0.08, 0.05, 0.11, 0.17). That moves 0.70 to 3.3 and 0.60 to 4.5; 0.90 and 0.80 stay at 1.1
  and 2.1. These are within the noise either way.

## What was measured

- Study 37's 19 saved matches, 15,968 replays, each with its own random configuration and seed.
- Each outfield starter independently got condition 100% (half) or 90/80/70/60%, and Stamina −5, 0 or +5 levels.
- One regression with a constant per match: the condition levels, Stamina, and Stamina × each condition level.

## Caveats

- **Condition 60-100% and Stamina ±5 levels around each player's own.**
- **Sharpness 100% and jadedness 0 throughout.**
- **The assistant manages substitutions,** so the cost includes tired players being taken off earlier: about 81
  minutes at 60% against 93 at 100%. Stamina adds at most about 2 minutes.

## Not answered

- Whether Stamina changes what low sharpness or jadedness costs.
- Natural Fitness was not varied (Study 36 found it has no effect on condition lost in a match).

**History:** 3 December 2026: first version.
