# Between real forwards the better man is not worth more at a striker slot (one yardstick: 1.09 times the other forward slots, SE 0.15; Study 13b's position values 0.64, current ability 0.51); Finishing shows among real forwards in goals beyond xG (+0.21 a season a level at striker)

**Status:** final for the lab's yardsticks; the app's own rating slope is for the app to compute from the data files below
**Study:** docs/studies/51-real-forwards.md · **Runs:** runs/s51 (not committed) · **Game:** FM27 27.2.0 · **Finished:** 14 December 2026
**Evidence label for the app:** FM27 measured (FM27 Match Lab, Study 51: 59,940 replays of 73 saved matches, real forwards' attributes drawn into the forward slots)

**Data files for the app's own scoring** (`tools/lab_scoring`), in Study 38's format with each starter's minutes and
no names (players are numbered within their match):
- `runs/s51/squads.json`: 73 matches, each with its eleven slots and the outfield players of the match-day squad.
- `runs/s51/configs.jsonl`: one line for each of the 59,940 configurations (`attributes_of` by slot;
  `ratings_and_feet_of` is always the slot's own man; xPts, xGF, xGA, GF, GA, minutes).

## Parameters

| Parameter | Now (app) | Now (evidence) | Measured | Suggested | Confidence |
|---|---|---|---|---|---|
| a larger weight for rating differences at striker slots (none in the app; Study 40's scoring gave 1.35, SE 0.08) | none | Study 40 (1.35), Study 38 (0.75, SE 0.16; forwards alone 0.91, SE 0.22) | striker slots ÷ the other forward slots, expected points: Study 13b's position values 0.64 (SE 0.08, t −3.3); one value an attribute for every position 1.09 (SE 0.15); current ability 0.51 (SE 0.13, t −3.0). The same in both sets of fixtures (0.65 and 0.61) | **none** | solid that there is no premium at striker for real forwards; whether striker slots deserve less depends on the yardstick, so the app's own slope decides |
| the same, in the three-striker tactic | none | | Study 13b's position values at striker slots: 1.46 (SE 0.25) with three strikers, 0.91 (SE 0.12) with two, 0.88 (SE 0.28) with one; three against two t 2.0. Current ability: 0.012 (SE 0.004) against 0.008 (SE 0.003) a game for 10 points | none | weak: a lead |
| the size of a forward's quality (any forward slot) | the rating's scale (0.0338 expected points a game for an attribute point) | Study 34, Study 40 | Study 13b's position values: 1.00 (SE 0.10) at striker slots, 1.58 (SE 0.14) at wide and central attacking midfield (wide 1.52, SE 0.15; central 2.05, SE 0.43); blind values 1.28 (SE 0.12) and 1.18 (SE 0.12) | no change from the lab's side; compare with the app's slope at each kind of slot | solid for the lab's values; says nothing yet about the app's |
| `resultsWorthRules.pointsPerLevel` striker, Finishing | 0.22 | Study 40 | among real forwards, goals minus xG +0.21 a season a level (SE 0.065, t 3.2), and the same with Study 13b's prediction in the fit; Study 50's experiment +0.27 (SE 0.04) | 0.13, as in `2026-12-14-finishing-by-level.md` | solid in goals (three studies) |
| `resultsWorthRules.pointsPerLevel` AM (L), AM (R), Finishing | 0.22 | Study 40 | wide and central together +0.10 (SE 0.07); Study 50 +0.13 (SE 0.04) | 0.07, as in that file | likely |
| current ability as a guide to a forward's worth (if the app shows or uses it) | not used in the rating | | 10 points are 0.35 expected points a season (SE 0.08) at a striker slot, 0.66 (SE 0.08) wide, 1.40 (SE 0.27) central; in real points 0.50 (SE 0.18) and 1.14 (SE 0.18) | for information | solid at striker and wide; weak at centre (8 matches) |

## How to convert

- **The app's own check:** rate each configuration's forwards with the standard profile and fit expected points on
  the change in rating with one slope for striker slots and one for the other forward slots (in-possession
  position), a constant for each saved match, as `fit.py` did for Study 38. A slope near 1 at both means no slot
  weight is wanted. Each configuration changes only attributes, so the familiarity cost does not enter.
- **Seasons are 38 matches** here, as in Studies 38 and 40.

## What was measured

73 saved matches of the user's club: Study 38's 19 and 54 newer league and cup fixtures (in all 54 with two strikers
and two wide attacking midfielders, 8 with a lone striker, two wide attacking midfielders and an attacking
midfielder, 11 with three strikers). Everyone at full condition and sharpness, the saved tactic, the assistant
managing. Each forward slot, independently, was unchanged half the time and otherwise took the attributes and
profile of another squad member rated 15 or more at striker or an attacking midfield position (6 to 11 a match),
keeping its own man's position ratings and feet. 61,282 changed striker slots, 51,064 wide, 3,275 central; 574 donor
and match pairs.

**Finishing among real forwards does not show in total goals or points** (+0.08 goals a season a level at striker,
SE 0.08; real points +0.06, SE 0.06): the forwards with more Finishing in these squads bring fewer chances
(expected points −0.05 a season a level at striker, −0.13 at the other slots, t −4.3). That is a fact about these
men, not about Finishing: Study 50 holds everything else fixed.

## Caveats

- **Two saves' forwards.** The SEs are for replay luck, not for how another club's forwards would differ.
- **The lab's yardsticks are not the app's rating.** Study 40's 1.35 was the app's rating on one-attribute changes;
  the like-for-like figure needs the app's rating on these replays.
- **No familiarity:** donors keep the slot's position ratings. A forward who cannot play the slot pays Study 48's
  cost on top.
- **The attacking midfield centre slot** is in 8 matches of one tactic.

## Not answered

- The app's rating slope by kind of slot on these replays.
- Why Study 13b's attacking-midfield values are half again too small for real men here.
- Slots outside the forward line.

## History

- 14 December 2026: first version.
