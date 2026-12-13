# The familiarity cost's size in play: keep 0.05; any size from 0.0375 to 0.075 plays the same, smaller sizes lose (0.025 −0.012 a game, no cost −0.062); the four emphasis cells worth +0.004 (weak)

**Status:** final for the app at commit 5a1b2b5. The app's later commits up to 8e386ec change only reporting text in
LineupEngine, so the result holds there too.
**Study:** docs/studies/44-familiarity-cost-size.md · **Runs:** runs/study44-cost-size (not committed) · **Game:** FM27 27.1.1 · **Finished:** 3 December 2026
**Evidence label for the app:** FM27 measured (FM27 Match Lab, Study 44)
**App tested:** LineupEngine at commit 5a1b2b5, run through the lab's harness `private/app_select` (not committed).
- `LineupSelector.select` with the tactic built from each saved match's slots, importance high, `isNextFixture` true.
- The profile was `RatingProfile.standard()`; nocells used the same file with `"labEmphasis": {}`.
- The harness refilled slots when the floors left any unfilled (Study 41's rule). That never happened: 0 states in every arm.

## Parameters

| Parameter | Now (app at 5a1b2b5) | Now (evidence) | Measured | Suggested | Confidence |
|---|---|---|---|---|---|
| `familiarityCost.perPoint` | 0.05 | FM27 measured (Studies 35 and 38) | against 0.05, per game: 0 −0.0617 (SE 0.0053, t −11.6); 0.0125 −0.0227 (0.0047, t −4.9); 0.025 −0.0120 (0.0039, t −3.1); 0.0375 −0.0007 (0.0025); 0.075 +0.0024 (0.0030) | **keep 0.05** | solid that it should not be below 0.0375; any size from 0.0375 to 0.075 plays the same |
| `familiarityCost.heldAt` | 5 | FM27 measured (Study 35) | not varied | keep | — |
| `labEmphasis` in `rating_profile_fm27_four_tactics.json` (AM (L) and AM (R) Stamina 1.5; DM Jumping Reach 0.3, Acceleration 1.1; D (C) Stamina 0.5) | as listed | FM27 measured (Study 40) | without the cells: −0.0044 a game (SE 0.0029, t −1.5); tired −0.0088 (0.0044, t −2.0); men missing +0.0001 (0.0036) | keep | weak (in their favour) |

All numbers are for the whole eleven, per game, in expected points (xPts); a season is 46 matches.

**The cost's size, both kinds of state together** (4,896 complete states; each arm against 0.05):

| perPoint | xPts a game (SE) | a season | xGD (SE) | real points (SE) | elevens differ | places changed where they differ |
|---|---|---|---|---|---|---|
| 0 (no cost) | −0.0617 (0.0053) | −2.84 | −0.112 (0.010) | −0.090 (0.012) | 100% | 6.2 |
| 0.0125 | −0.0227 (0.0047) | −1.04 | −0.039 (0.009) | −0.026 (0.011) | 81% | 3.7 |
| 0.025 | −0.0120 (0.0039) | −0.55 | −0.020 (0.007) | −0.016 (0.009) | 56% | 2.9 |
| 0.0375 | −0.0007 (0.0025) | −0.03 | −0.001 (0.005) | −0.002 (0.006) | 25% | 2.6 |
| **0.05 (the app)** | 0 | 0 | 0 | 0 | — | — |
| 0.075 | +0.0024 (0.0030) | +0.11 | +0.005 (0.006) | +0.006 (0.007) | 34% | 2.5 |

**By kind of state** (xPts a game against 0.05, SE):

| perPoint | tired (2,500 states) | men missing (2,500 states) |
|---|---|---|
| 0 | −0.0566 (0.0076) | −0.0667 (0.0074) |
| 0.0125 | −0.0284 (0.0066) | −0.0171 (0.0066) |
| 0.025 | −0.0101 (0.0057) | −0.0139 (0.0054) |
| 0.0375 | +0.0040 (0.0039) | −0.0054 (0.0033) |
| 0.075 | +0.0023 (0.0044) | +0.0026 (0.0041) |
| 0.05 without the emphasis cells | −0.0088 (0.0044) | +0.0001 (0.0036) |

- **Best size:** 0.075 is highest, at +0.0024 against 0.05. Within one SE of it: 0.0375 and 0.05.
  - Tired states alone: 0.0375 is best, at +0.0040. Within one SE of it: 0.075 only (0.05 is at −0.0040, SE 0.0039).
  - Men-missing states alone: 0.075 is best, at +0.0026. Within one SE of it: 0.05.
- **The answer in plain terms:**
  - The cost should be at least 0.0375. Below that the app loses steadily: 0.025 by 0.55 points a season (t −3.1), no
    cost by 2.8 (t −11.6, or 4.1 real points).
  - From 0.0375 to 0.075 the sizes cannot be told apart: all within 0.003 a game of each other, with SE 0.003.
  - 0.05 sits in the middle of that range. Against the best arm it gives up 0.11 points a season (SE 0.14). At the
    95% limit, no size in the range would gain more than 0.4 points a season over 0.05.
- **Where the gain comes from:** goals for. With no cost, xG for falls by 0.099 a game (SE 0.007), and xG against
  rises by only 0.013 (SE 0.007).

## How to convert

No conversion is needed. The arms are the app's own `FamiliarityCost(perPoint:heldAt:)` at each size, in play.

How the app applies the cost (read from `RatingEngine.familiarityFactor` and `FamiliarityCost.points` at 5a1b2b5):
- `points(at: r) = perPoint · (20 − max(r, heldAt))` attribute points.
- The phase's base score is multiplied by `1 − points · (1 − lowered/base)`, never below 0. `lowered` is the score
  with every attribute one point lower.
- At 0.05 a rating of 5 or below costs 0.75 attribute points; at 0.0375, 0.56; at 0.075, 1.1. Study 38 measured
  0.047 to 0.051 a rating point (SE 0.005), so the fit and the play agree.

## Out of position: how many, and whether it pays

**Starters rated under 10 and under 6 at their slot's in-possession position, a match** (all states):

| perPoint | under 10 | under 6 | under 6, tired | under 6, men missing |
|---|---|---|---|---|
| 0 | 3.08 | 3.03 | 3.09 | 2.96 |
| 0.0125 | 1.16 | 1.13 | 1.18 | 1.08 |
| 0.025 | 0.74 | 0.70 | 0.81 | 0.60 |
| 0.0375 | 0.55 | 0.54 | 0.63 | 0.45 |
| **0.05** | 0.41 | 0.39 | 0.50 | 0.28 |
| 0.075 | 0.31 | 0.28 | 0.37 | 0.20 |
| 0.05, no cells | 0.42 | 0.41 | 0.51 | 0.30 |

Almost every starter under 10 is also under 6: the squads' ratings are mostly 1 or 10 and over.

**Fielding a man rated under 6, where an arm and 0.05 field a different number of them** (difference: the eleven with
more of them minus the other, xPts a game):

| Arm | States | xPts a game (SE) | Of which the arm fields more |
|---|---|---|---|
| 0 | 4,771 | −0.0612 (0.0055) | 4,769 |
| 0.0125 | 2,808 | −0.0287 (0.0069) | 2,797 |
| 0.025 | 1,439 | −0.0199 (0.0099) | 1,427 |
| 0.0375 | 738 | −0.0001 (0.0130) | 730 |
| 0.075 | 550 | −0.0118 (0.0163) | 17 |
| 0.05, no cells | 349 | +0.0164 (0.0193) | 216 |

- Below 0.0375, the extra men under 6 that a smaller cost fields cost points.
- From 0.0375 up, the extra men under 6 one size fields and another does not are worth nothing measurable either way.

**Where 0.025 and 0.05 disagree, by the out-of-position man** (his best position → the slot; the man is in 0.025's
eleven unless marked; difference 0.025 − 0.05; rows with at least 100 states or |t| ≥ 2):

| His best position → slot | States | xPts a game (SE) |
|---|---|---|
| MC → DM | 567 | −0.006 (0.016) |
| AMC → AML | 410 | **−0.051 (0.018)** |
| ST → AMR | 348 | −0.023 (0.020) |
| DC → DR | 314 | −0.018 (0.021) |
| MC → DM, in 0.05's eleven | 313 | −0.012 (0.023) |
| DM → AMC | 290 | −0.014 (0.021) |
| ST → AMR, in 0.05's eleven | 280 | −0.036 (0.021) |
| DC → DL | 242 | −0.027 (0.024) |
| ST → AML | 222 | −0.013 (0.023) |
| DM → DC | 158 | **−0.072 (0.028)** |
| AML → AMR | 150 | **−0.064 (0.028)** |
| DR → DC | 148 | −0.020 (0.033) |
| ST → DC | 143 | +0.032 (0.029) |
| ST → AMC | 104 | −0.015 (0.040) |
| AMR → ST | 73 | **−0.089 (0.045)** |
| AMC → AML, in 0.05's eleven | 43 | **−0.112 (0.053)** |
| DC → AMC | 29 | **−0.146 (0.071)** |

- A state can count in several rows, and with 41 rows a few |t| of 2 come by chance.
- No row is solidly positive. The cost does not hold back any move that pays.
- Moves between the attacking midfield places and the wings are where a small cost loses most often.
- Between 0.075 and 0.05 no pair is solid. 0.05 fielding a DC at DM: 0.075 better by +0.090 (SE 0.041). 0.05 fielding a
  DM at DC: 0.075 worse by −0.116 (SE 0.065). Those point opposite ways and are about what chance gives.

## What was measured

- **Matches:** Study 37's 19 saved matches, the saved tactic, the assistant managing, the goalkeeper the match's own.
- **States:** 5,000, each replayed on 4 seeds.
  - **Tired (2,500):** fitness drawn as in Study 41's Part B.
  - **Men missing (2,500):** everyone fit; 2, 3 or 4 of the saved eleven's outfield starters unavailable.
- **Arms:** the app's selection at seven settings: perPoint 0, 0.0125, 0.025, 0.0375, 0.05, 0.075, and 0.05 without the
  emphasis cells. Distinct elevens are shared between arms: 18,511 elevens, 73,939 replays with results.
- **Run size:** set by the pilot (400 states). Its spread of 0.278 a state gave about 4,800 states for an SE of
  0.004 on 0.025 against 0.05. The run gave 0.0039.

## Caveats

- **One squad and its saved tactic.**
- **Missing men:** their records leave the squad, and their bench places hold copies of the match's goalkeeper.
  - The game's squad-size setting does not keep them off the bench (checked in the pilot).
  - So the assistant has fewer outfield substitutes in those states, as a real squad with absences would.
  - No goalkeeper copy came on except to replace the keeper or an injured man.
- **Importance high in every state,** so the jadedness rule never applied.
- **One match at a time.** The planner and fatigue carried between matches are not in the result.
- **104 of the 5,000 states are incomplete** because the engine rejected some replays (0.1%). They are left out of the
  comparisons that need them.
- **A curve through the arms:** a quadratic in perPoint peaks at 0.062 (95% 0.056 to 0.071). But it is driven by the
  no-cost arm and misses 0.0375 by 2.6 SE. The arms themselves show a flat range from 0.0375 to 0.075, and the
  suggestion rests on that.
- **Finishing:** 0.075 scored more goals than its xG (+0.019 a game, SE 0.007, t 2.8). Its real points do not
  follow (+0.006, SE 0.007), and with 7 arms and 3 outcomes this is probably chance.

## Not answered

- The shape of the cost (straight line from 20, held at 5). Only its size was varied.
- `heldAt`, the injury-prone floor and the planner (outside this study).
- Whether the emphasis cells pay on squads other than this one. Here they gain 0.009 a game when players are tired
  (t 2.0) and nothing when men are missing.

**History:** 3 December 2026: first version.
