# Attribute values in the saved tactic: the same order as Study 13b and the forum (correlations 0.86 and 0.94); pace and stamina worth more for wide men, full backs and midfielders; the app's emphasis agrees for the striker and the full backs; the DM wants less Jumping Reach and Acceleration than the app gives, the centre back less Stamina, the wide men more; no bend; the weaker foot nothing; finishing and the goalkeeper show only in real points

**Status:** final (corrected 3 December 2026: the comparison with the app's emphasis; see History).
**Study:** docs/studies/40-saved-tactic-values.md · **Runs:** runs/study40-tactic-values (not committed) · **Game:** FM27 27.1.1 · **Finished:** 2 December 2026
**Evidence label for the app:** FM27 measured (FM27 Match Lab, Study 40)

**Data files for the app's own scoring,** in the layout of the design's section 5, with no names (players are numbered
within their match):
- `runs/study40-tactic-values/squads.json`: each match's slots and every player, with attributes 1-20, ratings, feet, the weaker foot, height, age and current ability.
- `runs/study40-tactic-values/configs.jsonl`: one line for each of the 39,960 configurations: the match, the seed, each starter's change in levels to each field (after clamping to 1-20), and xPts, xG for and against, and goals for and against.

## What was measured

- **Matches:** Study 37's 19 saved matches from the two saves.
  - The squads are as saved.
  - Every player of the team is at 100% condition and sharpness, with 0 jadedness.
  - The saved tactic is used with its roles and instructions, and the assistant manages.
- **The draw, in every replay:**
  - Every attribute of every starter moves −4, 0 or +4 levels (a third each), held within 1-20.
  - The goalkeeping attributes move for the goalkeeper only.
  - The hidden and personality fields and the weaker foot are drawn the same way: 60 fields a player.
- **Size:** 39,960 replays (of 40,000), each on its own seed, with a constant per saved match.
- **Pilot (passed):**
  - The validator kept every change in the first 50 configurations.
  - 99.7% of the 300 pilot replays gave results.
  - Six fabricated effects of ±0.010 xPts a game were recovered on the full design, within 3.5 SE.
- **Groups, by the slot in the saved tactic:**

  | Group | Slots over the matches | What it is |
  |---|---|---|
  | GK | 19 | |
  | FB | 38 | DL/DR: wing backs in possession, full backs out |
  | CB | 38 | |
  | W | 38 | AML/AMR |
  | ST | 30 | |
  | MC/DM | 22 | MC in possession, DM out |
  | DM | 8 | |
  | DM/MC | 8 | |
  | AMC/MC | 8 | |

  The last three are from the second layout only, so their standard errors are about twice the others'.
- **Units:**
  - League points a season of **38 matches** for one level in one player of the group, as in Study 13b. For the owner's 46-match leagues, multiply by 1.21.
  - Outcomes are expected points (xPts, from xG) unless marked "real points" (from goals).

## The team's value, beside the forum's four-tactic order

One level in one outfield player, any slot, per season. These are all the fields with |t| ≥ 2, plus the forum's others.

| Attribute | Lab (SE) | Forum base weight (`outfieldBaseWeights`) | Lab ÷ forum × 100 |
|---|---|---|---|
| Pace | 0.223 (0.010) | 49.8 | 0.45 |
| Acceleration | 0.192 (0.010) | 44.4 | 0.43 |
| Jumping Reach | 0.142 (0.009) | 25.9 | 0.55 |
| Stamina | 0.136 (0.010) | 31.5 | 0.43 |
| Anticipation | 0.079 (0.010) | 20.4 | 0.39 |
| Balance | 0.062 (0.010) | 13.0 | 0.48 |
| Dribbling | 0.061 (0.009) | 9.2 | **0.67** |
| Pressure | 0.045 (0.010) | 20.1 | **0.22** |
| Concentration | 0.043 (0.010) | 15.3 | 0.28 |
| Composure | 0.038 (0.010) | 4.6 | **0.82** |
| Vision | 0.031 (0.010) | 3.7 | **0.83** |
| Work Rate | 0.022 (0.010) | 11.3 | **0.19** |
| Strength | 0.021 (0.010) | 15.5 | **0.13** |
| Determination | 0.019 (0.010) | 7.1 | 0.27 |
| Decisions | 0.019 (0.010) | 4.3 | 0.45 |
| Finishing | 0.014 (0.010); on real points see below | 8.8 | 0.16 |
| Agility | 0.007 (0.010) | 6.1 | 0.12 |
| Long Shots | 0.002 (0.010) | 6.4 | 0.04 |
| Dirtiness | −0.031 (0.010) | none | |

- **Agreement:** correlation 0.94 with the forum's weights, rank correlation 0.79. The top five are the same.
- **The top five in the lab's order:** Pace, Acceleration, Jumping Reach, Stamina, Anticipation.
- **For this tactic, the forum weights too much** Strength, Work Rate, Pressure and Long Shots (about a third of the top attributes' rate or less).
- **It weights too little** Dribbling, Composure and Vision.

## Each group's value over the team's value

These are for the attributes whose team value has |t| ≥ 3. A ratio over a team value under 0.05 a season has an SE of 0.5-2
and is not usable.
- **≠1:** the ratio differs from 1 by 2 SE or more.
- These raw ratios are **not** the app's multiplier: the app first divides by the position's overall level (next section).

| Attribute | CB | FB | W | ST | MC/DM | DM | DM/MC | AMC/MC |
|---|---|---|---|---|---|---|---|---|
| Pace | **0.59 (0.10) ≠1** | 1.05 (0.11) | 1.19 (0.11) | **1.25 (0.12) ≠1** | 0.99 (0.13) | 1.12 (0.21) | 0.71 (0.21) | 1.09 (0.21) |
| Acceleration | 1.03 (0.12) | 0.91 (0.12) | 1.02 (0.12) | 1.07 (0.14) | 1.00 (0.15) | 1.25 (0.25) | 0.76 (0.25) | 0.92 (0.25) |
| Jumping Reach | **1.64 (0.18) ≠1** | 1.07 (0.17) | **0.57 (0.15) ≠1** | **1.67 (0.20) ≠1** | **0.21 (0.20) ≠1** | **0.24 (0.33) ≠1** | **0.34 (0.33) ≠1** | 0.38 (0.33) |
| Stamina | **0.41 (0.16) ≠1** | 1.14 (0.18) | **1.46 (0.19) ≠1** | 1.02 (0.19) | 1.27 (0.23) | 1.60 (0.36) | **0.02 (0.34) ≠1** | 0.71 (0.35) |
| Anticipation | 0.68 (0.28) | 1.06 (0.30) | 0.51 (0.28) | 1.35 (0.35) | 1.03 (0.38) | 1.97 (0.64) | 0.97 (0.60) | 1.81 (0.63) |
| Balance | 1.35 (0.40) | 1.57 (0.42) | 0.65 (0.36) | 1.55 (0.46) | 0.29 (0.46) | 1.01 (0.77) | −0.34 (0.76) | **−0.74 (0.76) ≠1** |
| Dribbling | 0.64 (0.36) | 1.19 (0.39) | **1.91 (0.46)** (t 2.0) | 0.81 (0.41) | 0.30 (0.46) | 0.46 (0.77) | 0.85 (0.77) | 0.81 (0.77) |
| Concentration | 0.81 (0.53) | 1.09 (0.55) | 0.99 (0.55) | **2.29 (0.76)** (t 1.7) | 1.06 (0.69) | 1.11 (1.10) | **−1.36 (1.12) ≠1** | −0.44 (1.08) |
| Pressure, Composure, Vision, Dirtiness | within 2 SE of 1 except W Dirtiness −0.61 (0.72) | | | | | | | |

## Against the app's emphasis, on the app's footing

**How the app computes a measured multiplier** (`RatingProfile`, `measuredEmphasis`, at commit 7228d6b):
- The position's overall level = the sum of its values ÷ the sum of the team's values, over the seven measured
  attributes (Acceleration, Pace, Jumping Reach, Stamina, Anticipation, Strength, Finishing).
- The multiplier = the position's value ÷ (the team's value × that level), capped at 2.
- A cell within the position's margin of the team's value × level stays at 1.
- Positions without a measurement (D (L), D (R), M (C), AM (L), AM (R)) take FM26's multipliers: the position's weight
  ÷ the mean over positions, half of the way from 1. These are on a similar footing, not an identical one.

**The lab's values on the same footing:** each group's value ÷ (the team's value × the group's level over the same
seven attributes). Finishing is in expected points, and the SE is by simulation. Using the five attributes below
instead of seven moves no figure by more than 0.1.
- **The owner's full backs** play at D (L) and D (R), so they are set against those positions, not the app's WB.
- **MC/DM** (MC in possession, DM out) is set against both DM and M (C).
- **DM/MC** (8 slots, SE 0.5-1.4) is left out.

| Group → app position | | Pace | Acceleration | Stamina | Jumping Reach | Anticipation |
|---|---|---|---|---|---|---|
| ST → ST (C) | lab | 1.00 (0.09) | 0.86 (0.10) | 0.82 (0.13) | 1.34 (0.13) | 1.08 (0.23) |
| | app | 1.00 | 0.85 | 0.74 | 1.37 | 1.00 |
| CB → D (C) | lab | 0.65 (0.10) | 1.15 (0.12) | **0.45 (0.16)** | 1.82 (0.18) | 0.75 (0.29) |
| | app | 0.77 | 1.00 | 1.00 | 1.82 | 1.00 |
| FB → D (L)/D (R) | lab | 1.02 (0.09) | 0.88 (0.10) | 1.11 (0.14) | 1.04 (0.14) | 1.03 (0.24) |
| | app (FM26) | 1.10 | 0.97 | 1.13 | 1.15 | 1.13 |
| W → AM (L)/AM (R) | lab | 1.16 (0.10) | 0.99 (0.10) | **1.42 (0.15)** | **0.55 (0.14)** | **0.50 (0.26)** |
| | app (FM26) | 1.14 | 1.10 | 0.69 | 0.87 | 1.04 |
| DM (8 slots) → DM | lab | 0.94 (0.18) | **1.05 (0.21)** | 1.35 (0.28) | **0.21 (0.28)** | 1.66 (0.48) |
| MC/DM (22 slots) → DM | lab | 1.16 (0.16) | 1.17 (0.18) | **1.49 (0.24)** | **0.24 (0.22)** | 1.21 (0.39) |
| | app | 1.00 | 1.49 | 1.00 | 1.00 | 1.00 |
| MC/DM → M (C) | app (FM26) | 0.84 | 0.95 | 1.28 | 0.74 | 1.36 |
| AMC/MC (8 slots) → AM (C) | lab | 1.24 (0.28) | 1.05 (0.29) | 0.80 (0.39) | 0.44 (0.37) | 2.05 (0.68) |
| | app | 1.00 | 1.00 | 1.00 | 0.22 | 1.00 |

Bold: the lab's value differs from the app's by 2 SE or more.

**What this says:**
- **The striker agrees.** Every cell is within 1 SE of the app's.
- **The full backs agree** with the app's D (L)/D (R) multipliers, within 1 SE. Nothing to change.
- **The defensive midfielder:** Jumping Reach is about 0.2-0.25 against the app's 1.00 (2.8 SE on the DM slots, 3.5 on
  MC/DM). Acceleration is about 1.05-1.15 against 1.49 (2.1 SE on the DM slots, 1.8 on MC/DM). Pace, Stamina and
  Anticipation are within 2 SE on the DM slots. **Suggest Jumping Reach about 0.25 and Acceleration about 1.1.**
- **The centre back:** Stamina 0.45 (0.16) against 1.00. **Suggest about 0.5.**
- **The wide attacking midfielders** (FM26's AM (L)/AM (R)) want Stamina 1.42 (0.15) against 0.69. Jumping Reach
  (0.55) and Anticipation (0.50) are lower than FM26's at 2.1-2.3 SE. **Suggest Stamina about 1.4;** the other two
  are likely but less sure.
- **MC/DM against M (C):** Jumping Reach 0.24 (0.22) against FM26's 0.74 (2.3 SE). Pace 1.16 (0.16) against 0.84
  (2.0 SE).
- **The attacking midfielder** (8 slots): nothing beyond 2 SE.

## League points a season for a level, by group (`resultsWorthRules`)

Per 38 matches, one level in one player of the group, SE in brackets. These are expected points except Finishing and
the goalkeeper, which are real points (below). The SE is about 0.02 for CB, FB, W and ST, 0.03 for MC/DM, and 0.05 for DM,
DM/MC and AMC/MC.

| Attribute | ST | W | FB | CB | MC/DM | DM | AMC/MC | App now (ST / AMC / WB / CB / DM) |
|---|---|---|---|---|---|---|---|---|
| Pace | 0.28 | 0.27 | 0.23 | 0.13 | 0.22 | 0.25 | 0.24 | 0.60 / 0.29 / 0.29 / 0.15 / – |
| Acceleration | 0.21 | 0.20 | 0.17 | 0.20 | 0.19 | 0.24 | 0.18 | 0.48 / 0.21 / 0.24 / 0.24 / 0.17 |
| Jumping Reach | 0.24 | 0.08 | 0.15 | 0.23 | 0.03 | 0.03 | 0.05 | 0.49 / – / 0.09 / 0.25 / – |
| Stamina | 0.14 | 0.20 | 0.16 | 0.06 | 0.17 | 0.22 | 0.10 | 0.25 / 0.13 / 0.19 / 0.10 / – |
| Anticipation | 0.11 | 0.04 | 0.08 | 0.05 | 0.08 | 0.16 | 0.14 | 0.24 / 0.12 / 0.12 / 0.09 / – |
| Balance | 0.10 | 0.04 | 0.10 | 0.08 | 0.02 | 0.06 | −0.05 | 0.17 / 0.08 / – / – / – |
| Concentration | 0.10 | 0.04 | 0.05 | 0.04 | 0.05 | 0.05 | −0.02 | 0.18 / – / – / – / – |
| Dribbling | 0.05 | 0.12 | 0.07 | 0.04 | 0.02 | 0.03 | 0.05 | – / 0.09 / – / – / – |
| Pressure | 0.05 | 0.03 | 0.04 | 0.04 | 0.04 | 0.07 | 0.07 | 0.10 / – / – / – / – |
| Strength | 0.03 | 0.02 | 0.02 | 0.05 | 0.00 | 0.00 | −0.01 | – / 0.18 / 0.11 / – / – |
| Finishing (real points) | 0.23 (0.06) | 0.22 (0.05) | −0.02 | −0.01 | −0.05 | 0.15 (0.11) | 0.24 (0.11) | 0.22 / 0.08 / – / – / – |
| One level on every attribute (xPts) | 1.45 (0.16) | 1.38 (0.14) | 1.16 (0.14) | 1.06 (0.14) | 0.76 (0.18) | 1.44 (0.30) | 1.04 (0.30) | |

- **The striker is about half the app's table.** The app's striker row is Purity's, from one club and one tactic.
  - Pace 0.28 against 0.60, Acceleration 0.21 against 0.48, Jumping Reach 0.24 against 0.49.
  - The other rows are close.
- **Suggest the lab's figures** for ST, CB and the full backs (the app's WB rows), and new rows for W and MC/DM.
- **The goalkeeper's attributes** (real points a season, one level):

  | Attribute | Lab (SE) | App |
  |---|---|---|
  | Agility | +0.63 (0.07) | 0.50 |
  | Reflexes | +0.47 (0.07) | 0.45 |
  | Aerial Reach | +0.23 (0.07) | 0.19 |
  | Acceleration | +0.16 (0.07) | 0.07 |
  | Concentration | +0.11 (0.07) | 0.13 |
  | Handling | −0.01 | 0.07 |
  | Command of Area | +0.05 | 0.07 |

  The app's table stands. Agility could rise to about 0.6.

## Real points and expected points

- **xPts is computed from expected goals,** so it cannot see an attribute that changes how often a shot goes in.
- **Two kinds of attribute show only in real points:**
  - **The goalkeeper's shot-stopping:**
    - Agility −0.89 goals conceded a season (t −14) and Reflexes −0.74 (t −12), with no change in xG against.
    - Their xPts values are 0.
    - One level on every attribute of the goalkeeper is worth 1.7 real points (SE 0.6) against 0.3 xPts.
  - **Finishing:** 0.01 xPts for a striker, against 0.23 real points (SE 0.06).
- **For everything else the two agree** within their errors. Real points are 2.5-3 times noisier.

## Study 13b against this tactic

- **The comparison:** 13b's values on its synthetic Premier League squad (Gegenpress, 27.0.1) for its ten attributes in five groups. W is set against 13b's AM, MC/DM against its DM.
- **Agreement:** correlation 0.86 and slope 1.05.
- **14 of the 50 differ by more than 2 SE,** all but two in one direction: **pace and stamina are worth more here for wide players, full backs and midfielders.**

| Group | Attribute | This tactic (SE) | 13b |
|---|---|---|---|
| W | Pace / Acceleration / Stamina / Dribbling / Vision | 0.27 / 0.20 / 0.20 / 0.12 / 0.05 (0.02) | 0.17 / 0.15 / 0.10 / 0.07 / 0.01 |
| FB | Pace / Stamina / Jumping Reach | 0.23 / 0.16 / 0.15 (0.02) | 0.17 / 0.10 / 0.08 |
| MC/DM | Pace / Stamina | 0.22 / 0.17 (0.03) | 0.12 / 0.09 |
| ST | Pace / Stamina | 0.28 / 0.14 (0.02) | 0.21 / 0.07 |
| CB | Jumping Reach / Anticipation | 0.23 / 0.05 (0.02) | 0.32 / 0.10 |

**A plain statement:**
- **Same order:** the owner's tactic values the same attributes in the same order as Study 13b and the forum.
- **Different sizes:**
  - pace and stamina are worth more for everyone who runs the flanks or the middle;
  - centre backs gain less from Jumping Reach and Anticipation.
- **Against the app's emphasis** (on the app's own footing, above):
  - the striker and the full backs agree;
  - the defensive midfielder wants less Jumping Reach and Acceleration than the app gives;
  - the centre back wants less Stamina;
  - the wide attacking midfielders want more Stamina than FM26's tables give.

## The bend

The value per level from −4 to the saved value, against the saved value to +4 (team, per season):

| Attribute | −4 → 0 | 0 → +4 | Difference (t) |
|---|---|---|---|
| Pace | 0.249 | 0.197 | +0.052 (+1.6) |
| Acceleration | 0.203 | 0.182 | +0.022 (+0.7) |
| Stamina | 0.147 | 0.125 | +0.021 (+0.7) |
| Jumping Reach | 0.138 | 0.146 | −0.008 (−0.2) |
| Anticipation | 0.082 | 0.077 | +0.005 (+0.1) |
| Dribbling | 0.030 | 0.092 | −0.062 (−1.9) |
| Balance, Concentration, Pressure | within 0.013 | | |

SE 0.019 for each half.
- **There is no bend within ±4 levels of these players' own values** (no |t| ≥ 2).
- Pace and Acceleration lean a little toward less gain at the top, as the app's curves do above 12.
- The app's curves are not contradicted, nor tested at the ends of the scale. The starters' values of these attributes sit mostly at 9-14 (10th to 90th percentile).

## The weaker foot

**By group,** one level a season:

| Group | Value (t) |
|---|---|
| GK | −0.03 (−1.0) |
| FB | −0.01 (−0.3) |
| CB | +0.02 (+0.8) |
| W | −0.02 (−1.1) |
| ST | +0.00 (+0.1) |
| MC/DM | −0.02 (−0.6) |
| DM | +0.02 (+0.5) |
| DM/MC | +0.08 (+1.8) |
| AMC/MC | +0.09 (+2.0) |

- **On the flanks:**
  - with the stronger foot on the flank's side: −0.017 (t −0.9);
  - with it on the other side: −0.011 (t −0.4).
- **The team's value is 0.008 (SE 0.010).** The app's weight (5.3 against Pace's 49.8) implies about 0.024, which is within 2 SE.
- **Nothing measurable, by group or flank.** The weaker foot is worth less than a tenth of Pace, if anything.

## Goals for and against

**Attackers' attributes act on goals scored, defenders' on goals conceded.** A season, one level:
- **Pace:** xGF +0.54 for a striker and +0.44 for a winger. Against: −0.18 for a centre back and −0.25 for a full back (xGA).
- **Acceleration:** xGA −0.30 for a centre back (t −12), with xGF +0.06.
- **Stamina:** both ends for full backs (+0.15 / −0.16) and midfielders (+0.11 / −0.20). Mostly attack for wingers (+0.33 / −0.08).
- **Jumping Reach:** both ends for centre backs (+0.26 / −0.18) and full backs (+0.16 / −0.13). Attack for strikers (+0.41).
- The full list is in the run's `report.md`.

## Parameters

| Parameter | Now (app) | Now (evidence) | Measured | Suggested | Confidence |
|---|---|---|---|---|---|
| `measuredEmphasis` ST (C) (Pace, Acc, Stamina, JR, Ant) | 1.00, 0.85, 0.74, 1.37, 1.00 | FM27 measured (Purity) | 1.00 (0.09), 0.86 (0.10), 0.82 (0.13), 1.34 (0.13), 1.08 (0.23), on the app's footing | Unchanged | solid (agrees) |
| `measuredEmphasis` DM (Pace, Acc, Stamina, JR, Ant) | 1.00, 1.49, 1.00, 1.00, 1.00 | FM27 measured (Purity) | DM (8 slots): 0.94, 1.05 (0.21), 1.35, 0.21 (0.28), 1.66; MC/DM (22): 1.16, 1.17 (0.18), 1.49, 0.24 (0.22), 1.21 | Jumping Reach about 0.25, Acceleration about 1.1; the rest unchanged | likely (JR solid on MC/DM, Acc about 2 SE) |
| FM26 emphasis for D (L)/D (R), the owner's full backs (Pace, Acc, Stamina, JR, Ant) | 1.10, 0.97, 1.13, 1.15, 1.13 | carried over | 1.02 (0.09), 0.88 (0.10), 1.11 (0.14), 1.04 (0.14), 1.03 (0.24) | Unchanged | solid (agrees) |
| `measuredEmphasis` D (C) (Pace, Acc, Stamina, JR, Ant) | 0.77, 1.00, 1.00, 1.82, 1.00 | FM27 measured (Purity) | 0.65 (0.10), 1.15 (0.12), 0.45 (0.16), 1.82 (0.18), 0.75 (0.29) | Stamina about 0.5; the rest unchanged | solid |
| `measuredEmphasis` AM (C) (Pace, Acc, Stamina, JR, Ant) | 1.00, 1.00, 1.00, 0.22, 1.00 | FM27 measured (Purity) | 1.24, 1.05, 0.80, 0.44, 2.05 (SE 0.3-0.7, 8 slots) | Unchanged | weak (8 slots) |
| FM26 emphasis for AM (L)/AM (R) and M (C) | AM (L/R) Stamina 0.69, JR 0.87, Ant 1.04; M (C) JR 0.74, Pace 0.84 | carried over | W: Stamina 1.42 (0.15), JR 0.55 (0.14), Ant 0.50 (0.26); MC/DM: JR 0.24 (0.22), Pace 1.16 (0.16), on the app's footing | AM (L/R) Stamina about 1.4; the others where they differ by more than 2 SE | solid for W Stamina; likely for the rest |
| `outfieldBaseWeights` | forum four-tactic | forum | Correlation 0.94, rank 0.79; Strength, Work Rate, Pressure and Long Shots a third or less of the rate of the top attributes; Dribbling, Composure and Vision more | For this tactic: Strength about 5, Work Rate about 5, Pressure about 10, Dribbling about 14, Composure about 8 (on the forum's scale, Pace 49.8) | likely (one tactic a save) |
| Curves (`curveSlopesPerPoint`) | forum | forum | No bend within ±4 levels (no |t| ≥ 2) | Unchanged | likely (middle of the scale only) |
| `weakerFootWeights` | 5.3 | forum | 0.008 a season a level (SE 0.010); no group or flank effect | Unchanged or lower; not worth more on a flank | likely |
| `resultsWorthRules` | Purity's table | forum (one club, one tactic) | Table above, per 38 matches | The lab's figures for ST, CB, WB (full backs), and new rows for W and MC/DM; the goalkeeper as now (Agility 0.6); ×1.21 for 46-match seasons | solid for ST, CB, FB, W; likely for MC/DM |

**What would not change the app:** a group value within 2 SE of the team's value. That covers most cells above, and every
Acceleration cell.

## How to convert

1. **The multiplier for a position** is the group's value ÷ (the team's value × the group's level), as the app computes `measuredEmphasis`. The raw ratio table (group ÷ team) is not the multiplier.
2. **League points a season:** the table's value × (season length ÷ 38).
3. **Attribute points:** a season's value ÷ 38 ÷ 0.0338 gives one level's value as a share of one point on every attribute of an outfield starter (Study 34). For example, Pace for a striker: 0.28 ÷ 38 ÷ 0.0338 = 0.22.
4. **The app's own test:**
   - for each line of `configs.jsonl`, rate the eleven with its profile: the saved attributes from `squads.json` plus the line's changes;
   - fit xPts on the rated total with a constant per `match`;
   - a slope near 1 with a good fit says the app's weights follow the engine on these squads.

## What was changed from the design, and why

- **Groups follow the slots of the two saved layouts:**
  - the second layout's midfield gives three small groups (DM, DM/MC, AMC/MC: 8 slots each);
  - the first layout's two midfielders are one group (MC/DM, 22 slots);
  - there is no separate central attacking midfielder group in the first layout.
- **Study 13b's comparison** uses its ten attributes by group (W against 13b's AM, MC/DM against its DM) and its team table. 13b has values for nothing else.
- **Real points are reported beside expected points** for the goalkeeper and finishing. The xG-based measure is blind to shot-stopping and finishing, and the app's `resultsWorthRules` are real points.
- **The forum's order** is taken as the app's `outfieldBaseWeights` (harvestgreen22's four-tactic test).
- **40 of the 40,000 configurations** did not finish (host exits). They are left out.

## Caveats

- **Two saves, one tactic each.** The values are for these roles in these shapes.
- **Every attribute moves at once,** so each value is measured among ten other changed players.
- **The levels are ±4 around the players' own values,** which are mostly mid-scale.
- **Fitness is full.** The assistant manages.
- **The small midfield groups (8 slots)** have SEs of 0.2-0.6 on their ratios.

**History:** 2 December 2026: first version (final). 3 December 2026: corrected the comparison with the app's emphasis.
The first version took the app's multiplier to be the position's value ÷ the team's. The app divides by the
position's overall level first, and leaves a cell within the margin at 1. The first version also set the owner's full
backs against the app's WB, when they play at D (L)/D (R).
- The striker and full-back suggestions are withdrawn: both agree.
- The DM's differences are Jumping Reach and Acceleration, not Pace, Stamina and Anticipation.
- The centre back's Stamina and the wide men's Stamina are added on the same footing.
- The "Now (app)" columns are as at commit 7228d6b. The app's commits of 3 December (e886617, fd9edbd) have since set DM Jumping
  Reach 0.3 and Acceleration 1.1, D (C) Stamina 0.5 and AM (L)/AM (R) Stamina 1.5, and taken its league points from
  this study.
- 14 December 2026: Study 50 measured Finishing again in paired arms (`2026-12-14-finishing-by-level.md`): 0.13 real points a
  season a level for a striker and 0.07 for a wide attacking midfielder, in place of this file's 0.23 and 0.22.
