# A real player out of position costs 0.28 attribute points at a rating of 15, 0.57 at 10, 0.71 at 5 and 0.85 at 1 (0.59 if his natural position is related): the 12 December curve is about 1.5 to 1.8 times too high. A stranger at striker costs about twice the average, in defence about half

**Status:** final
**Study:** docs/studies/47-position-ratings-check.md · **Runs:** runs/s47a, s47v, s47b0, s47b12, s47c, s47n, s47l, s47r, s47x, s47p, s47w, s47g, s47rel (not committed) · **Game:** FM27 27.2.0 · **Finished:** 13 December 2026
**Evidence label for the app:** FM27 measured (FM27 Match Lab, Study 47)

**Read this first.** The app's `familiarityCost` was changed on 12 December 2026 (commits c7166ab to 88b3899) to
figures read from this study's first run while it was going: 0.30, 1.04, 1.24 and 1.28 attribute points at 15, 10, 5
and 1. Those figures are measured correctly, but for a state real players are not in. The run lowered each
starter's slot rating and left his other ratings as saved, and most of this squad's starters are rated 15 or more only
where they play, so the edit left them natural in no position. The engine treats a man who is natural nowhere far
worse than a man who is natural somewhere else. The later runs keep every starter natural in exactly one other
position; their figures are the ones below.

## Parameters

| Parameter | Now (app) | Now (evidence) | Measured | Suggested | Confidence |
|---|---|---|---|---|---|
| `EngineParameters.familiarityCost` at 20 | 0 | FM27 measured (Study 47, first run) | 0 | 0 | — |
| at 17 | 0.18 (on the line) | the same | 0.13 (SE 0.06) | on the line from 20 to 15 (0.17) | solid that it is small |
| at 15 | 0.30 | the same | 0.28 (SE 0.065, t 4.3) | **0.28** | solid |
| at 14 | 0.45 (on the line) | the same | 0.37 (SE 0.065) | on the line from 15 to 10 (0.34) | solid; no step below 15 (15 to 14: +0.09, SE 0.09) |
| at 12 | 0.74 (on the line) | the same | 0.41 (SE 0.065) | on the line (0.45) | solid |
| at 10 | 1.04 | the same | 0.57 (SE 0.065, t 8.7) | **0.57** | solid |
| at 5 | 1.24 | the same | 0.71 (SE 0.065, t 10.9) | **0.71** | solid |
| at 1 | 1.28 | the same | 0.85 (SE 0.065, t 13.0) with an unrelated natural position; 0.59 (SE 0.065, t 9.0) with a related one | **0.85**; 0.59 if the app can tell a related position (below) | solid; the related figure likely (difference 0.26, SE 0.09, t 2.8) |
| `EngineParameters.depthSolidFamiliarity` | 15 | FM27 measured (Study 47, first run: "10 costs 1.04, nearly a stranger's") | 10 costs 0.57, 14 costs 0.37, 15 costs 0.28; a stranger 0.85 | the owner's call: the reason given for 15 no longer holds; 10 (the value from 2 December) costs 0.3 points more than 15 | solid that there is no step at 15 for a real player |
| `EngineParameters.depthCoverFamiliarity` | 1 | FM27 measured (Study 47, first run) | a rating of 1 costs 0.85 (0.59 related) | keep | solid |
| `EngineParameters.outOfPositionBelow` | 10 | derived | not a cost; the engine's own line is 15 (below) | keep | — |
| how a slot's two positions share the cost | evenly (the mean of the two costs) | FM27 measured (Study 47, first run) | current tactic, eight starters with two positions, one rating low and the other 20 (2,990 replays an arm, SE 0.013): in possession −0.046 (at 10) and −0.049 (at 1) expected points a game for the eight; out of possession −0.069 and −0.071. One starter: 0.18 attribute points in possession, 0.26 out of possession, 0.22 on average (SE 0.04), the same at 10 as at 1. With the owner's real ratings the phases add up: −0.030 and −0.033 alone, −0.083 together | keep the mean | both count: solid (t −3.5 to −5.5). Out of possession a little more: likely (difference t 2.4), too small to act on. The mean reads a third to a half too high for a man at 1 in one phase and natural in the other (0.22 measured against 0.30 to 0.43), and about right at 10 (0.22 against 0.29, 1.6 SE) |
| the slot's position (not a parameter now; the app charges every outfield slot alike) | the same cost at every outfield slot | — | one starter at a rating of 1, natural in one unrelated position (1,200 replays a group): striker 1.87 attribute points (SE 0.27); central midfield 1.00 (0.27); wide 1.09 (0.31); centre back 0.54 (0.33); full back 0.40 (0.38). All ten at once: 0.85 | if the app takes a multiplier on the cost by slot: **striker 1.8, central midfield and wide 1.0, centre back and full back 0.5** (each group's cost over the mean of the five, 1.04) | striker above the rest: solid (against central midfield t −3.2, against wide t −2.7). Defence below midfield: weak (1.6 SE). Measured only at a rating of 1 |

The old rule, `perPoint` 0.05 held at 5, gives 0.15, 0.25, 0.30, 0.40, 0.50, 0.75 and 0.75 at 17, 15, 14, 12, 10, 5
and 1. It is within 1.5 SE of the measured figure at every level (a rating of 1 with a related natural position
aside: 0.59 against 0.75, 2.5 SE). Going back to it is as well supported as the points above. The suggested points are
the measurement itself.

**For one player, per game and season** (0.0336 expected points a game for each attribute point, SE 0.0006; a season is
46 matches):

| Slot rating, natural in another position | Attribute points | Expected points a game | A season |
|---|---|---|---|
| 17 | 0.13 | −0.004 | −0.2 |
| 15 | 0.28 | −0.009 | −0.4 |
| 14 | 0.37 | −0.012 | −0.6 |
| 12 | 0.41 | −0.014 | −0.6 |
| 10 | 0.57 | −0.019 | −0.9 |
| 5 | 0.71 | −0.024 | −1.1 |
| 1, unrelated natural position | 0.85 | −0.029 | −1.3 |
| 1, related natural position | 0.59 | −0.020 | −0.9 |

**The owner's saved line-ups against everyone natural** (ratings as saved; measured over predicted):

| Rule | Current tactic (measured −0.083, SE 0.021) | Older tactic (measured −0.044, SE 0.019) |
|---|---|---|
| Suggested points | predicts −0.092: 0.91 of its size (SE 0.23) | −0.034: 1.28 (SE 0.55) |
| 0.05 a point held at 5 | −0.082: 1.02 (SE 0.26) | −0.031: 1.42 (SE 0.61) |
| The 12 December curve | −0.135: 0.61 (SE 0.16) | −0.050: 0.89 (SE 0.38) |

Predictions average the costs at a slot's two positions, as the app does.

## How to convert

- **The figures are attribute points for one player**, to be used as `FamiliarityCost` points are now: straight lines
  between the points, the cost applied through the base score. Each is the ten-starter cost divided by ten and by
  0.0336.
- **They are for a man rated 15 or more in at least one other position.** Every real senior player is. For a man rated
  15 or more nowhere (if the app ever meets one) the first run's figures apply: 0.30, 1.04, 1.24, 1.28.
- **Related positions**, as the engine has them, for the 0.59 at a rating of 1. They matter only when the slot rating
  is low: at 10 and 14 a related natural position is worth no more than any other, except the last pair.
  - full back and centre back;
  - defensive midfield and central midfield;
  - central midfield and wide midfield; central midfield and attacking midfield centre;
  - wide attacker and wide midfield on his side; wide attacker and attacking midfield centre;
  - wide midfield and the wing back on his side;
  - a natural wide attacker playing wide midfield on his side: this is closer still (the engine's number keeps 87-95%
    at any slot rating, against 50-82% for the other pairs), so its cost is probably near 0.2 at every rating. Not
    measured in play on its own.
  - a striker has no related position.
- **The other position counts only at 15 or more.** A man rated 14 in a second position is, to the engine, natural
  only in his first.

## What was measured

- **Matches:** the user's club, the 24 newest saved fixtures that are not friendlies (17 with the older tactic, 7 with
  the current one), the assistant managing, condition and sharpness 100%.
- **Reference:** every outfield starter rated 20 in the positions he plays.
- **Realistic arms** (50 seeds, 1,200 replays each): all ten outfield starters with slot ratings at the level, every
  other outfield rating at 1, and one other position at 20. That position is the one that keeps the engine's number
  for him lowest (unrelated) or highest (related).
- **The engine's number:** two values in each player's runtime record, read at kick-off. Match results follow them:
  −0.0018 to −0.0029 expected points for each point the ten starters lose, in all 28 arms that lose 12% to 83%.
- **By slot** (50 seeds, 1,200 replays a group): the unrelated arm for the starters of one position group at a time,
  everyone else natural. **One phase** (12 saved matches of the current tactic, 250 seeds): the eight starters with two
  positions at 10 or 1 in one of them and 20 in the other.
- **The number in play:** for a starter with two positions it moves between two levels, one for each position. A
  low rating in one phase takes 8% (in possession) or 10% (out of possession) off its average through a match.
- **Checks on the earlier work:** Study 35's design run again on 27.2 gives its 27.1.1 figures; the engine's 27.1.1
  and 27.0.1 settings give the same costs as 27.2; one starter out of position costs the same alone as among ten (11,985
  replays, curvature t −0.4 and −1.3); the record the game stores before kick-off is not read in play.

## Caveats

- **One squad, two tactics,** the favourite in most matches. Costs are larger in closer matches (the first run: slot 10
  costs −0.43 in the closer half of the fixtures, −0.26 in the other).
- **Ten at once.** The realistic figures put all ten starters in the state and divide by ten. The costs add up in the
  as-saved state; that was not rerun for the realistic one.
- **One other natural position.** A man natural in two or three other positions was not tried. The engine's number
  suggests the best one is what counts.
- **By position:** the curve is the average over the ten outfield slots of these two tactics. The split by slot was
  measured only at a rating of 1, and "striker" there is the in-possession position (in the current tactic the three
  strikers are attacking midfielders out of possession). Attacking midfield centre, defensive midfield and wing back
  as the in-possession slot were not measured apart.
- **One phase low:** the figures are for the other rating at 20, so the man is natural in a related position. All
  from the current tactic's 12 saved matches.
- **Goalkeepers** are outside this file (`familiaritySteps` still applies to them).

## Not answered

- How the striker's extra cost shrinks between a rating of 1 and 15.
- Whether one particular starter out of position lowers his team-mates too. The engine's number for every other
  starter falls by 2 to 3 points (about 7%) when one man, the same in six of seven matches, is put out of position.
  The captain is a guess. Not priced in play.
- Wing back and attacking midfield centre as the slot.
- `familiaritySteps` for the FM26 reference configuration.

**History:** 13 December 2026: first version. It replaces the figures the app read from runs/s47a on 12 December. Later the same day: final; the phase-sharing row filled in (keep the mean), the cost by slot added, the 27.0.1
setting checked.
