# Attribute values in the saved tactic: the same order as Study 13b and the forum (correlations 0.86 and 0.94); pace and stamina worth more for wide men, full backs and midfielders; the app's striker emphasis too steep and its DM emphasis too flat; full backs want Jumping Reach; no bend; the weaker foot nothing; finishing and the goalkeeper show only in real points

**Status:** final.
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

## Each group's value over the team's value (the app's multiplier)

These are for the attributes whose team value has |t| ≥ 3. A ratio over a team value under 0.05 a season has an SE of 0.5-2
and is not usable.
- **≠1:** the ratio differs from 1 by 2 SE or more.
- **App:** the app's present multiplier for the matching position (`measuredEmphasis`: the position's value ÷ the team's, capped at 2), where it has one.

| Attribute | CB | FB | W | ST | MC/DM | DM | DM/MC | AMC/MC |
|---|---|---|---|---|---|---|---|---|
| Pace | **0.59 (0.10) ≠1**; app 0.68 | 1.05 (0.11); app (WB) 1.18 | 1.19 (0.11) | **1.25 (0.12) ≠1**; app 2.0 | 0.99 (0.13) | 1.12 (0.21); app 0.32 | 0.71 (0.21) | 1.09 (0.21); app (AMC) 1.15 |
| Acceleration | 1.03 (0.12); app 1.00 | 0.91 (0.12); app 0.97 | 1.02 (0.12) | 1.07 (0.14); app 2.0 | 1.00 (0.15) | 1.25 (0.25); app 0.68 | 0.76 (0.25) | 0.92 (0.25); app 0.88 |
| Jumping Reach | **1.64 (0.18) ≠1**; app 1.59 | 1.07 (0.17); app 0.45 | **0.57 (0.15) ≠1** | **1.67 (0.20) ≠1**; app 2.0 | **0.21 (0.20) ≠1** | **0.24 (0.33) ≠1**; app 0.41 | **0.34 (0.33) ≠1** | 0.38 (0.33); app 0.23 |
| Stamina | **0.41 (0.16) ≠1**; app 0.74 | 1.14 (0.18); app 1.47 | **1.46 (0.19) ≠1** | 1.02 (0.19); app 1.79 | 1.27 (0.23) | 1.60 (0.36); app 0.47 | **0.02 (0.34) ≠1** | 0.71 (0.35); app 1.05 |
| Anticipation | 0.68 (0.28); app 0.93 | 1.06 (0.30); app 1.00 | 0.51 (0.28) | 1.35 (0.35); app 2.0 | 1.03 (0.38) | 1.97 (0.64); app 0.13 | 0.97 (0.60) | 1.81 (0.63); app 1.00 |
| Balance | 1.35 (0.40) | 1.57 (0.42) | 0.65 (0.36) | 1.55 (0.46) | 0.29 (0.46) | 1.01 (0.77) | −0.34 (0.76) | **−0.74 (0.76) ≠1** |
| Dribbling | 0.64 (0.36) | 1.19 (0.39) | **1.91 (0.46)** (t 2.0) | 0.81 (0.41) | 0.30 (0.46) | 0.46 (0.77) | 0.85 (0.77) | 0.81 (0.77) |
| Concentration | 0.81 (0.53) | 1.09 (0.55) | 0.99 (0.55) | **2.29 (0.76)** (t 1.7) | 1.06 (0.69) | 1.11 (1.10) | **−1.36 (1.12) ≠1** | −0.44 (1.08) |
| Pressure, Composure, Vision, Dirtiness | within 2 SE of 1 except W Dirtiness −0.61 (0.72) | | | | | | | |

**Which the app has the other way:**
- **None of the ratios that differ from 1 by 2 SE is the other way in the app.** CB Pace, CB Jumping Reach, CB Stamina, ST Pace and ST Jumping Reach all lie on the same side of 1 as the app's.
- **The app's multipliers differ from the measured ones by more than 2 SE in three places:**
  - **The striker:** the app gives 2.0 (the cap) for Acceleration, Pace, Jumping Reach and Anticipation, and 1.79 for Stamina. The measured values are 1.07, 1.25, 1.67, 1.35 and 1.02. The forum's striker figures are about twice the team's for everything, which these squads and tactics do not show. **Suggest about 1.1, 1.25, 1.65, 1.35 and 1.0.**
  - **The defensive midfielder:** the app gives 0.68 (Acceleration), 0.32 (Pace), 0.47 (Stamina) and 0.13 (Anticipation). The owner's DM measures 1.25, 1.12, 1.60 and 1.97, with SE 0.2-0.6 from 8 slots. The 22 MC/DM slots, which defend as DMs, give 1.00, 0.99, 1.27 and 1.03. **The midfielders of this tactic want pace, acceleration and stamina at the team's rate or above.** Suggest 1.0 for all four.
  - **The full back** (the app's wing back): Jumping Reach 1.07 (0.17) against the app's 0.45. Suggest 1.0.
- **Positions the app takes from FM26:**
  - **The wide attacking midfielders (W)** want Stamina (1.46) and Dribbling (1.91), not Jumping Reach (0.57).
  - **The midfielders (MC/DM, DM/MC)** want little Jumping Reach (0.21-0.34).
  - The app should check its FM26 tables for AML/AMR and MC against these.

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
- **The kinds of player the app does not now favour enough:**
  - a quick, high-Stamina central or defensive midfielder (the app's DM emphasis gives pace 0.32 of the team's value; the tactic gives it 1.0-1.1);
  - a full back who can jump (the app's wing back gives Jumping Reach 0.45; the tactic gives it 1.07).
- **The app favours the striker's physical attributes too much:** twice the team's rate, against 1.1-1.7 measured.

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
| `measuredEmphasis` ST (C) | 2.0 (capped) for Acc, Pace, JR, Ant; Stamina 1.79 | forum (Purity) | 1.07 (0.14), 1.25 (0.12), 1.67 (0.20), 1.35 (0.35), 1.02 (0.19) | 1.1, 1.25, 1.65, 1.35, 1.0 | solid |
| `measuredEmphasis` DM | Acc 0.68, Pace 0.32, Stamina 0.47, Ant 0.13, JR 0.41 | forum | DM (8 slots): 1.25, 1.12, 1.60, 1.97, 0.24; MC/DM (22): 1.00, 0.99, 1.27, 1.03, 0.21 | 1.0, 1.0, 1.2, 1.0, 0.25 | likely (DM slots few; MC/DM agrees) |
| `measuredEmphasis` WB (L/R), for the owner's full backs | JR 0.45; others 0.97-1.47 | forum | JR 1.07 (0.17); Pace 1.05, Acc 0.91, Stamina 1.14, Ant 1.06 | JR 1.0; others unchanged (within 2 SE) | solid |
| `measuredEmphasis` D (C) | 1.00, 0.68, 1.59, 0.74, 0.93 | forum | 1.03, 0.59, 1.64, 0.41, 0.68 | Unchanged, or Stamina 0.5 | solid (agrees) |
| `measuredEmphasis` AM (C) | 0.88, 1.15, 0.23, 1.05, 1.00 | forum | 0.92, 1.09, 0.38, 0.71, 1.81 (8 slots) | Unchanged | weak (8 slots) |
| FM26 emphasis for AML/AMR and MC | FM26 | carried over | W: Stamina 1.46 (0.19), Dribbling 1.91 (0.46), JR 0.57 (0.15); MC/DM: JR 0.21 (0.20) | Use these where the FM26 tables differ by more than 2 SE | likely |
| `outfieldBaseWeights` | forum four-tactic | forum | Correlation 0.94, rank 0.79; Strength, Work Rate, Pressure and Long Shots a third or less of the rate of the top attributes; Dribbling, Composure and Vision more | For this tactic: Strength about 5, Work Rate about 5, Pressure about 10, Dribbling about 14, Composure about 8 (on the forum's scale, Pace 49.8) | likely (one tactic a save) |
| Curves (`curveSlopesPerPoint`) | forum | forum | No bend within ±4 levels (no |t| ≥ 2) | Unchanged | likely (middle of the scale only) |
| `weakerFootWeights` | 5.3 | forum | 0.008 a season a level (SE 0.010); no group or flank effect | Unchanged or lower; not worth more on a flank | likely |
| `resultsWorthRules` | Purity's table | forum (one club, one tactic) | Table above, per 38 matches | The lab's figures for ST, CB, WB (full backs), and new rows for W and MC/DM; the goalkeeper as now (Agility 0.6); ×1.21 for 46-match seasons | solid for ST, CB, FB, W; likely for MC/DM |

**What would not change the app:** a group value within 2 SE of the team's value. That covers most cells above, and every
Acceleration cell.

## How to convert

1. **The multiplier for a position** is the group's value ÷ the team's value, as in the ratio table.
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

**History:** 2 December 2026: first version (final).
