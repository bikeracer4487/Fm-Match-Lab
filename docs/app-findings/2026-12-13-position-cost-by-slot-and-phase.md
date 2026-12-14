# The striker slot costs about 1.6 times the average and the rest 0.85 at every rating, an attacking midfielder centre belongs with the strikers, defence costs the same as midfield, and the costs of several players add up: the 13 December curve and sizes hold with small changes

**Status:** final
**Study:** docs/studies/48-position-cost-by-slot.md · **Runs:** runs/s48a, s48b, s48c, s48d (not committed) · **Game:** FM27 27.2.0 · **Finished:** 13 December 2026
**Evidence label for the app:** FM27 measured (FM27 Match Lab, Study 48)

## Parameters

Costs are attribute points for one starter who is natural (rated 15 or more) in one other, unrelated position. "The
rest" is every outfield slot that is not a striker slot. The older tactic has two strikers and two wide attackers;
the earlier one has one striker, an attacking midfielder centre and two wide attackers; the current one has three
strikers who are attacking midfielders out of possession.

| Parameter | Now (app) | Now (evidence) | Measured | Suggested | Confidence |
|---|---|---|---|---|---|
| `EngineParameters.familiarityCost.points` at 15 | 0.28 | FM27 measured (Study 47) | 0.25 (SE 0.06) over the ten slots; with Study 47, 0.26 (SE 0.04) | 0.26, or keep 0.28 | solid |
| at 12 | 0.45 (on the line) | the same | 0.43 (SE 0.06); with Study 47, 0.42 | on the line (0.46) | solid |
| at 10 | 0.57 | the same | 0.59 (SE 0.03); with Study 47, 0.59 (SE 0.03) | **0.59** | solid |
| at 5 | 0.71 | the same | 0.81 (SE 0.06); with Study 47, 0.76 (SE 0.04) | **0.76** | likely (the app's value is 1.7 SE under this study's) |
| at 1 | 0.85 | the same | 0.91 (SE 0.03); with Study 47, 0.90 (SE 0.03) | **0.90** | likely (2 SE) |
| `familiarityCost.atStriker` | 1.8 | FM27 measured (Study 47, at a rating of 1 only) | the striker pays 1.82 times the rest (SE 0.16), five ratings pooled; as a size with the ten slots averaging 1: 1.56 (SE 0.09). At 15, 12, 10, 5 and 1 the striker costs 0.69, 0.63, 0.80, 1.18 and 1.50 (SE 0.14 to 0.16). The earlier tactic's lone striker: 1.11 (SE 0.25); both tactics 1.52 (SE 0.08), and 1.58 (SE 0.08) with the attacking midfielder centre counted in | **1.6** | solid that the striker is above the rest (t 5); the size is good to about ±0.1 |
| `familiarityCost.elsewhere` | 0.8 | the same | 0.86 (SE 0.02) with the ten slots averaging 1. The rest pay 0.14, 0.37, 0.53, 0.72 and 0.76 at 15, 12, 10, 5 and 1 (SE 0.05 to 0.07); the app now charges 0.22, 0.36, 0.46, 0.57 and 0.68. Both tactics, every slot but strikers and the attacking midfielder centre: 0.86 (SE 0.04) | **0.85** | likely: the app is 1.5 to 2.1 SE low for the rest at 10, 5 and 1 |
| the striker's size as a multiple, not an amount | a multiple at every rating | Study 47 measured it only at 1 | a multiple (1.82, SE 0.16) and a fixed extra amount (0.46 attribute points, SE 0.07) fit equally well (chi-squared 23.5 and 24.2 on 19) | keep the multiple | weak: not told apart. They differ only at 15 (striker measured 0.69, SE 0.16; the multiple gives 0.46, the amount 0.62) |
| a smaller size for defence (not in the app; left out as weak) | none | — | at a rating of 1, centre back and full back 0.74 against central midfield and wide 0.79: −0.05 (SE 0.14). No difference at 15, 12 or 10 either; at 5 defence is higher (+0.35, SE 0.16) | keep it out | solid that defence is not half the rest |
| a size for each position group (not in the app) | two sizes | — | with the ten slots averaging 1: striker 1.57, centre back 1.03, wide attacker 0.92, central midfield 0.75, full back 0.74 (SE 0.09 each) | keep two sizes (the two rows on attacking midfield below move one slot and offer a third size) | weak: five sizes fit a little better than two, not significantly (chi-squared 17.6 on 16 against 23.5 on 19) |
| how the costs of several players combine | they add | FM27 measured (Study 47) | squared term for 1, 2, 4 or 10 starters at once: t 0.2 at a rating of 1, t 1.9 at 10, t 1.0 over all replays | keep adding | solid at 1; likely at 10 |
| the captain out of position (not in the app) | nothing extra | — | he is the starter whose move lowers every team-mate's number by 4% to 10% at kick-off. In play he costs +0.006 expected points a game against another man of his group (SE 0.005); anything beyond −0.007 is ruled out | add nothing | likely |
| the cost by strength of the favourite (not in the app) | the same in every match | — | a rating of 1 costs 0.91 attribute points in the closer half of the fixtures and 0.91 in the other (SE 0.05 each); 0.60 against 0.56 at 10. Current tactic: 0.52 (SE 0.19) in the three fixtures that are near even or worse (0.91 to 1.36 expected points), 0.54 (SE 0.09) in the other thirteen | keep | solid, for a favourite. Only one saved fixture has the user's club as underdog, too few to price apart |
| how a slot's two positions share the cost | the mean of the two costs (half each) | FM27 measured (Study 47) | current tactic, eight starters with two positions, ratings of 10 and 1 pooled: in-possession rating only 0.15, out-of-possession rating only 0.42, both 0.56 (SE 0.10 each). The two add up to both (difference 0.01, SE 0.16). Out of possession costs 0.27 more (SE 0.13, t 2.2); with Study 47's 0.18 and 0.26: 0.17 and 0.29, a difference of 0.09 (SE 0.03, t 2.8) | **0.4 of the cost on the in-possession rating, 0.6 on the out-of-possession rating**; or keep the mean | likely (t 2.8 from two runs on the same saved matches). The change is small: it moves no player's cost by more than a tenth of the curve times the size |
| one rating low and the other natural | half the curve at that rating: for these eight starters 0.33 at 10 and 0.50 at 1 on average | the same | the same at 10 as at 1: 0.17 and 0.12 in possession, 0.43 and 0.41 out of possession (SE 0.13 each); the two phases average 0.30 at 10 and 0.27 at 1 (SE 0.09). Study 47 had 0.22 at both | **when one of the slot's two ratings is 15 or more, read the other as no lower than 10** | likely: right at 10; at 1 the app is 0.23 high here (2.5 SE) and was a third to a half high in Study 47 |
| which position sets the slot's size | the in-possession position, one size for both phases | Study 47's grouping | strikers who are attacking midfielders out of possession (three starters): striker rating only 0.42, attacking-midfield rating only 0.77, both 0.94 (SE 0.17 each). The other slots: −0.01, 0.21 (SE 0.13) and 0.36 (SE 0.10). The striker slot costs more in both phases: +0.41 (SE 0.22) and +0.65 (SE 0.22, t 2.9) | keep: one size for the slot, picked by the in-possession position | likely. The larger size does not belong to the striker rating alone (the attacking-midfield rating alone costs 0.77 against 0.21 at other slots). An attacking midfielder centre in possession carries a larger size too (row below) |
| the striker slot's size on the current tactic | 1.8 against 0.8 (2.25 times) | the same | 0.94 against 0.36 with both ratings low: 2.6 times (the striker slot +0.60, SE 0.21, t 2.9) | covered by the sizes above | likely |
| the level of the curve on the current tactic | the same curve for every tactic | — | both ratings low, all ten starters: 0.45 at 10 and 0.62 at 1 (SE 0.11), against 0.59 and 0.91 on the older tactic. The app's values give 0.63 and 0.94 for this tactic's slots. The earlier tactic gives 0.59 and 0.95 (SE 0.09), the same as the older one | no change yet | weak to likely: the gap at 1 is 2.5 SE, from 16 saved matches (five friendlies). If it holds, the app overstates a stranger's cost on the current tactic by about a third at a rating of 1 |
| a related natural position (not used by the app) | not used: every out-of-position player pays the unrelated cost | Study 47: 0.59 against 0.85 at a rating of 1 | new seeds, ten starters at once (1,800 replays an arm; SE 0.05): at a rating of 1, 0.78 unrelated and 0.70 related (difference 0.08, t 1.6); at 5, 0.69 and 0.48 (difference 0.22, t 4.3). Ratings 1 and 5 together: 0.15 less (SE 0.04, t 4.2). With Study 47 at a rating of 1: 0.81 and 0.66 | if the app can tell a related natural position: **0.8 times the cost at slot ratings under 10**, nothing at 10 or above | solid that a related position costs less under 10 (t 4.2); the size is likely. Study 47's 0.59 was low by chance |
| natural in two or more other positions (not used by the app) | not used | — | slot ratings 1, natural in one related and one unrelated position: 0.56 (SE 0.05), against 0.70 with the related one alone (t 2.6) and 0.78 with the unrelated one alone (t 4.3) | if the app counts a player's natural positions: **0.7 times the cost at slot ratings under 10 for a man natural in two or more other positions** | likely (one arm, t 2.6 against the related position alone) |
| the closest related pair (a wide midfielder natural as the wide attacker on his side) | not used | — | both slot ratings low: 0.05 (SE 0.23), against 0.29 (SE 0.23) natural in an unrelated position | no change | weak: not told apart from the unrelated cost, which is small at this slot |
| attacking midfield centre as the slot (in possession; central midfield out of possession) | `elsewhere` (0.8) | — | earlier tactic, one slot in ten matches: 1.19 at a rating of 10 and 2.06 at 1 (SE 0.28), which is 2.13 times that tactic's ten-slot average (SE 0.25). At 1 it costs 1.23 more than the other nine starters (SE 0.30, t 4.2) and 0.96 more than the striker (SE 0.40, t 2.4). Moving it to the striker's size improves the fit of two sizes to both tactics from chi-squared 55.6 to 35.8 on 10 | **give a slot whose in-possession position is attacking midfield centre the `atStriker` size** | solid that it costs more than the rest on this tactic; likely for the app (one slot, one tactic) |
| wide attacker as the slot (attacking midfield left or right in possession) | `elsewhere` (0.8) | — | times the ten-slot average: 0.92 (SE 0.09) on the older tactic, 1.49 (SE 0.18) on the earlier one, together 1.03 (SE 0.08); the two tactics are 2.8 SE apart. Against defence and central or defensive midfield (0.80, SE 0.05): +0.24 (SE 0.09, t 2.5) | optional: **a third size of 1.0 for wide attackers, with `elsewhere` 0.8 for the others**; or keep them in `elsewhere` at 0.85 | likely that they cost more than defence and midfield (t 2.5); weak in size (0.9 on one tactic, 1.5 on the other) |
| defensive midfield as the slot | `elsewhere` (0.8) | — | earlier tactic: 0.68 at 10 and 0.25 at 1 with defensive midfield in both phases, 0.67 and 0.59 with central midfield out of possession (SE 0.28 each): 0.51 and 0.76 times the ten-slot average (SE 0.25). With the older tactic's central midfielders: 0.73 (SE 0.08) | keep `elsewhere` | likely |
| wing back as the slot | the rest's size | — | **not measured:** no saved match has a wing back as the in-possession slot | keep | — |

**What the suggested values charge** (curve times size), against the measurement:

| Slot rating | Striker: now, suggested, measured (SE) | The rest: now, suggested, measured (SE) |
|---|---|---|
| 15 | 0.50, 0.42, 0.69 (0.16) | 0.22, 0.22, 0.14 (0.07) |
| 10 | 1.03, 0.94, 0.80 (0.14) | 0.46, 0.50, 0.53 (0.05) |
| 5 | 1.28, 1.22, 1.18 (0.16) | 0.57, 0.65, 0.72 (0.07) |
| 1 | 1.53, 1.44, 1.50 (0.14) | 0.68, 0.77, 0.76 (0.05) |

The change is small: the suggested values move no figure by more than 0.09 attribute points. Keeping the app's
present values is defensible; the suggested ones sit nearer the measurement for the eight slots that are not
striker slots. The figures above are the older tactic's.

**The earlier tactic** (one striker, an attacking midfielder centre, two wide attackers), with the attacking
midfielder centre at the striker's size:

| Slot | At 10: now, suggested, measured | At 1: now, suggested, measured | SE |
|---|---|---|---|
| Attacking midfield centre | 0.46, 0.94, 1.19 | 0.68, 1.44, 2.06 | 0.28 |
| Striker | 1.03, 0.94, 0.59 | 1.53, 1.44, 1.10 | 0.28 |
| Wide attacker | 0.46, 0.50, 0.64 | 0.68, 0.77, 1.57 | 0.20 |
| The six behind them | 0.46, 0.50, 0.47 | 0.68, 0.77, 0.54 | 0.12 |

The suggested sizes still charge this tactic's wide attackers half of what they cost at a rating of 1 (a size of
1.0 would charge 0.90) and its lone striker more than he costs. No fixed set of sizes fits both tactics.

**For one player, per game and season** (0.0306 expected points a game for each attribute point, SE 0.0004; 46
matches):

| Slot rating | Striker: a game, a season | Another outfield slot: a game, a season |
|---|---|---|
| 15 | −0.021, −1.0 | −0.004, −0.2 |
| 10 | −0.024, −1.1 | −0.016, −0.8 |
| 5 | −0.036, −1.7 | −0.022, −1.0 |
| 1 | −0.046, −2.1 | −0.023, −1.1 |

On the earlier tactic the attacking midfielder centre costs −0.034 a game at a rating of 10 (1.6 points a season)
and −0.059 at 1 (2.7 a season); a wide attacker −0.018 (0.8) and −0.045 (2.1).

## How to convert

- **The figures are attribute points for one player,** in the unit the app's `FamiliarityCost` uses: the cost in
  expected points divided by the value of one point on every attribute of one outfield starter, averaged over the ten
  outfield slots (0.0306 in this run).
- **Curve and sizes go together.** The sizes are scaled so that ten outfield slots with two strikers average 1:
  (2 × `atStriker` + 8 × `elsewhere`) / 10 = 1. The suggested curve is the ten-slot average (this study and Study 47
  weighted by their SEs). If the curve is kept as it is, the sizes can still move to 1.6 and 0.85.
- **A striker's attribute point is worth more** (0.0403 expected points against 0.0250 to 0.0302 for the other
  groups). In his own attribute points a striker at a rating of 1 loses 1.14 (SE 0.11), against 0.60 to 0.97 for the
  others. The app's sizes are in ten-slot attribute points, so they already carry this; no further step is needed.
- **"Striker" in the main run is a striker in both phases** (the older tactic). On the current tactic the strikers
  are attacking midfielders out of possession, and the slot keeps its larger size in both phases.
- **The attacking midfielder centre** is picked like the striker, by the slot's in-possession position
  (`assignment.ipPosition` in `costSize(of:)`). With him counted in, the two tactics give 1.58 (SE 0.08) for
  `atStriker` and 0.86 (SE 0.04) for `elsewhere`, which is the 1.6 and 0.85 already suggested.
- **The earlier tactic's sizes** are each slot's costs at 10 and 1 over the ten-slot costs (0.59 and 0.95), the two
  ratings fitted together.
- **The phase shares** are each phase's cost with only that rating low, over their sum: 0.17 and 0.29 (this study and
  Study 47 weighted by their SEs), so 0.37 and 0.63, rounded to 0.4 and 0.6. In the app this would replace the two
  halves in `sharedFamiliarityCost`.

- **Related positions** are the engine's pairs listed in
  `2026-12-13-position-rating-cost-real-players.md` (full back and centre back; defensive and central midfield;
  central midfield with wide midfield and with attacking midfield centre; wide attacker with wide midfield on his side
  and with attacking midfield centre; wide midfield and the wing back on his side; a striker has none). A position
  counts as natural at a rating of 15 or more. The 0.8 is the related cost over the unrelated one: 0.66 over 0.81 at a
  rating of 1 (both studies), 0.48 over 0.69 at 5. The 0.7 is 0.56 over 0.78.

## What was measured

- **Matches:** the user's club, the assistant managing, condition and sharpness 100%. Main run: 50 saved fixtures
  with the older tactic (friendlies left out), 79,863 replays. Current tactic: its 16 saved matches, 29,915 replays.
  Earlier tactic: its 10 saved matches, 23,909 replays, each starter natural, at 10 or at 1. Each replay is a
  different configuration on its own seed.
- **Related positions:** the 24 newest fixtures that are not friendlies, 75 new seeds, all ten starters at once in
  paired arms against everyone natural, 10,789 replays.
- **Current tactic's configurations:** each starter with two positions natural, or with his in-possession rating,
  his out-of-possession rating or both at 10 or 1, the other rating and one unrelated third position at 20.
- **Configurations:** each outfield starter natural (rated 20 in his slot) or lowered to 15, 12, 10, 5 or 1 with one
  unrelated other position at 20 and every other rating at 1; a quarter of them with exactly 1, 2, 4 or 10 starters
  lowered. Every starter's attributes also move by −2, 0 or +2, which gives the attribute-point value on the same
  replays.
- **Analysis:** one regression with a constant for each saved match. The captain: each starter put out of position
  in turn in all 50 fixtures and the engine's kick-off number read, then a term for him in the regression.

## Caveats

- **One squad,** the favourite in every fixture but one (0.91 to 2.64 expected points with nobody out of position).
- **The current tactic's figures** rest on 16 saved matches, five of them friendlies; a group's figure there has an
  SE of 0.17 to 0.30.
- **The curve is for one other natural position, unrelated,** which is the dearest case for a real player. A related
  natural position, or two natural positions, cost a fifth to a third less at low ratings (rows above).
- **The related-position rows** put all ten starters in the state at once and use Study 47's attribute-point value
  (0.0336) for those 24 fixtures.
- **The earlier tactic's rows** rest on 10 saved matches (two friendlies) and one slot each for the attacking
  midfielder centre, the striker and the two defensive midfielders, at ratings of 10 and 1 only.
- **Slot sizes differ between tactics** for attacking midfield and centre back (0.92 and 1.49 for wide attackers,
  1.03 and 0.43 for centre backs). The sizes are averages over the tactics measured.
- **The aim of SE 0.15 a group and rating** was met at 10 and 1 (0.14) and just missed at 15, 12 and 5 (0.16).
- **The captain is a defender in 47 of the 50 fixtures,** so his row is mostly about a defender as captain.
- **Goalkeepers** are outside this file.

## Not answered

- A multiple or an amount for the striker.
- Wing back as the slot: no saved match has one.
- An underdog's costs: no saved fixture has the user's club as underdog.
- Why a stranger costs less on the current tactic than on the older one, and whether that holds on more matches.
- Whether a related natural position helps at slot ratings of 10 to 14 (Study 47 found not; not rerun).
- What makes an attacking-midfield slot dearer on one tactic than another (the number of strikers, the roles or the
  instructions).
- The attacking midfielder centre at ratings other than 10 and 1, and on a second tactic.

**History:** 13 December 2026: first version, from the main run. Later the same day: the current tactic's run added
(the two phases, which position sets the size, the closest pair, the closest fixtures), then the related-positions
run, then the earlier tactic's run (attacking midfield centre, wide attackers and defensive midfield as slots);
status final.
