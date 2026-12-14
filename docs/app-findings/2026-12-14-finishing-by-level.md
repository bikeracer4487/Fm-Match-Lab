# Finishing is worth 0.13 real points a season a level in a striker and 0.06 to 0.07 in a wide attacking midfielder; a straight line from 8 to 20 fits and the app's curve shape does not; Strength (both groups) and Composure (strikers) add goals too

**Status:** final
**Study:** docs/studies/50-finishing-by-level.md · **Runs:** runs/s50 (not committed) · **Game:** FM27 27.2.0 · **Finished:** 14 December 2026
**Evidence label for the app:** FM27 measured (FM27 Match Lab, Study 50: 82,160 replays of Study 40's 19 saved matches, paired arms)

## Parameters

Figures are for one level in one player over a 38-match season, the unit of `resultsWorthRules` (multiply by 1.21
for 46). "Goals" is goals minus xG. "Direct" is the fit on real points; "through goals" is goals × 0.46, the real
points one more goal at the same xG was worth in these replays (SE 0.003).

| Parameter | Now (app) | Now (evidence) | Measured | Suggested | Confidence |
|---|---|---|---|---|---|
| `resultsWorthRules.pointsPerLevel` striker, Finishing | 0.22 | FM27 measured (Study 40: 0.23, SE 0.06) | goals +0.274 (SE 0.036, t 7.7); real points direct 0.128 (SE 0.033), through goals 0.126 (SE 0.017). With Study 40's goals (+0.34, SE 0.06): 0.29 goals, 0.13 points | **0.13** | solid that it is real and between 0.09 and 0.17; Study 40's 0.23 is 1.5 SE above |
| `resultsWorthRules.pointsPerLevel` AM (L) and AM (R), Finishing | 0.22 | FM27 measured (Study 40: 0.22, SE 0.05) | goals +0.125 (SE 0.039, t 3.2); real points direct 0.070 (SE 0.035), through goals 0.058 (SE 0.018). Study 40's goals were +0.16 (SE 0.05), which cannot carry 0.22 points | **0.07** | solid that it is real; likely for the size. The present 0.22 is 2.5 SE too high |
| `resultsWorthRules.pointsPerLevel` every other outfield position, Finishing | none (AM (C) 0.08, from Purity) | | goals +0.037 (SE 0.016, t 2.3); real points direct 0.018 (SE 0.014), through goals 0.017 (SE 0.007). All of it is in the lone-striker tactic, where the group includes an attacking midfielder behind the striker | keep none; keep AM (C) 0.08 | weak: the attacking midfielder was not measured on his own |
| `resultsWorthRules.pointsPerLevel` striker, Strength | none | | goals +0.268 (SE 0.074, t 3.6), goals for +0.339 (SE 0.087, t 3.9); real points direct 0.085 (SE 0.069), through goals 0.12; expected points +0.028 (SE 0.030) | add **0.12** | likely: solid in goals, the size in points rests on the goals conversion |
| `resultsWorthRules.pointsPerLevel` AM (L) and AM (R), Strength | none | | goals +0.160 (SE 0.059, t 2.7), the third study to find it (Study 40 +0.20, SE 0.05; Study 13b +0.19); real points direct 0.070 (SE 0.054), through goals 0.074 (SE 0.027); expected points −0.006 (SE 0.023) | add **0.08** | likely (solid in goals over the three studies) |
| `resultsWorthRules.pointsPerLevel` striker, Composure | none | | goals +0.165 (SE 0.079, t 2.1; Study 40 +0.17, SE 0.06), goals for +0.285 (SE 0.093, t 3.1); expected points +0.082 (SE 0.032, t 2.6); real points direct 0.063 (SE 0.073), from goals for 0.13 | add **0.12** | likely |
| `curveSlopesPerPoint` Finishing, bands 8-12, 12-16, 16-20 | 0.42, 0.17, 0.88 | FM27 measured (harvestgreen22's four-tactic test, per-band table by a third party, SE two to three points a band) | goals a level, strikers: +0.44, +0.23, +0.18 (SE 0.12 each); wide: +0.18, +0.06, +0.20 (SE 0.13 each). A straight line fits both (chi-squared 3.0 and 0.4 on 2). The app's shape is rejected for strikers (9.7 on 2, p 0.008) | **0.49, 0.49, 0.49** (a straight line with the same total over 8 to 20) | likely |
| `curveSlopesPerPoint` Finishing, bands 1-4 and 4-8 | 0.03, 0.70 | the same | not measured (no level under 8) | keep | not measured |
| Finishing's emphasis at ST (C) (`measuredEmphasis`, or a `labEmphasis` cell) | 0.27 against the team's 0.07, cut to the cap of 2.0 | Purity | the striker's value over the team's 3.0 (SE 0.5); on the app's footing (÷ the striker's level, 1.25) **2.4** (SE 0.4) | keep (the cap of 2.0 is within 1 SE) | solid |
| Finishing's emphasis at AM (L) and AM (R) (a `labEmphasis` cell) | from the FM26 tables (FM26 weight 0.035 against the striker's 0.1; the multiplier was not read from the app) | carried over from FM26 | the wide attacking midfielder's value over the team's 1.4 (SE 0.35); on the app's footing (÷ the wide men's level, 1.03) **1.3** (SE 0.35) | a cell of 1.3, or none: it is within 1 SE of 1 | likely that it is between 0.6 and 2 |
| Finishing's emphasis at the other outfield positions | from the FM26 tables and Purity (AM (C) 0.14, DM 0.04, D (C) 0 against the team's 0.07) | carried over from FM26; Purity | 0.4 of the team's value (SE 0.14) as one group | no cell; the group mixes six positions | weak |
| `outfieldBaseWeights` Finishing | 8.8 | FM27 measured (four-tactic test) | the team's value is 0.042 real points a season a level in one player; over the weight that is 0.48, in line with Stamina (0.43), Balance (0.48) and Anticipation (0.39) in Study 40 | keep 8.8 | likely |

## How to convert

- **`resultsWorthRules`:** the suggested values are already in its unit (league points over a 38-match season for
  one level in one player). Finishing, Strength and Composure here are real points, as Finishing already is in the
  table; the other cells are expected points.
- **The team's value** behind the emphasis ratios is the average over the ten outfield starters of these matches:
  1.58 strikers at 0.274 goals, 2 wide attacking midfielders at 0.125, 6.42 others at 0.037, which is 0.092 goals or
  0.042 real points.
- **The app's footing for an emphasis** (as in `2026-12-02-saved-tactic-values.md`): the group's value ÷ (the team's
  value × the group's level). The levels are Study 40's over the app's seven attributes, 1.25 for the striker and
  1.03 for the wide attacking midfielders; they count Finishing in expected points, where it is near zero.
- **The curve:** the three bands from 8 to 20 take one slope. If the app wants the strikers' lean instead (more per
  level at the bottom, t 1.7), the measured proportions are 0.76, 0.39, 0.32 for the same total; I do not suggest it
  on this evidence.
- **Expected points do not see any of this.** A selector that scores in expected points alone will value Finishing
  at nothing; the rating has to carry it by the weight.

## What was measured

Study 40's 19 saved matches (two saves, the user's club: 11 matches with two strikers, 8 with a lone striker; two
wide attacking midfielders in all), everyone at full condition and sharpness, the saved tactic, the assistant
managing. Sixteen arms, each setting one attribute to one level for every starter of one group: Finishing for
strikers and for wide attacking midfielders at 8, 12, 16 and 20, for every other outfield starter at 8 and 16;
Strength for each forward group at 8 and 16; Composure for strikers at 8 and 16; and the unchanged squad. 7,590
replays an arm for the strikers' Finishing, 3,985 for the rest, the same seeds in every arm.

Expected points did not move with Finishing in any group (strikers −0.007 a season a level, SE 0.014; wide +0.003,
SE 0.016; others 0.000, SE 0.006). Shots and xG were the same at Finishing 8 and 20.

## Caveats

- **The real-points figures are for a strong favourite** (2.1 points a game, 2.4 goals for and 1.15 against). In
  closer matches a goal is worth more than 0.46 points, so Finishing would be worth more points there. The goals
  figures are the safer ones to carry to another club.
- **By tactic, a lead:** with two strikers a striker's level is +0.30 goals (SE 0.04) and a wide man's +0.07
  (SE 0.05); with a lone striker +0.15 (SE 0.09) and +0.21 (SE 0.06). No one difference reaches 2 SE; together
  p 0.02. If it holds, the suggested 0.13 and 0.07 are averages over two tactics and the right figure follows who
  takes the shots.
- **Every starter of a group moved together;** the per-player figure assumes the effects add.
- **Study 40 ran on 27.1.1, this study on 27.2.0.** Study 49 found no change in attribute values between them.

## Not answered

- Finishing under 8; Strength and Composure outside 8 and 16, so no curve for them.
- The attacking midfielder behind a lone striker on his own.
- The user's current tactic (three forwards in striker and attacking-midfield slots): not among these matches.
- Which players take the shots (the results carry team totals only).

## History

- 14 December 2026: first version. Refines the Finishing rows of `2026-12-02-saved-tactic-values.md` (Study 40):
  the striker's real-points value falls from 0.23 to 0.13 and the wide attacking midfielder's from 0.22 to 0.07.
