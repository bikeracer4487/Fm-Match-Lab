# Study 48: the cost of a player out of position, by slot and by phase

**Status:** done, 13 December 2026, FM27 27.2.0. Four runs: the main run (79,863 replays), the current tactic's
(29,915), related positions (10,789) and the earlier tactic's (23,909).

**Question.** Study 47 priced a real player out of position on average (0.28 attribute points at a slot rating of 15,
0.57 at 10, 0.85 at 1) and, at a rating of 1 only, by position group (striker about twice the average, defence about
half). The lineup app now charges a striker slot 1.8 times the curve and every other outfield slot 0.8 times. This
study asks whether that split holds at every rating, whether defence really is cheaper, which of a slot's two
positions sets its size, whether several such players add up, who the team-mate is whose move lowers everyone else,
and whether any of it depends on how strong the favourite is.

**In short:**
- **Study 47's curve holds on new seeds and a different design.** One starter out of position, natural in one
  unrelated position, costs on average 0.25 attribute points at a slot rating of 15, 0.43 at 12, 0.59 at 10, 0.81 at 5
  and 0.91 at 1 (SE 0.03 to 0.06). Study 47 had 0.28, 0.41, 0.57, 0.71 and 0.85.
- **Per game and season, for one player:** at striker a rating of 10 costs −0.024 expected points a game (1.1 points
  a season) and a rating of 1 costs −0.046 (2.1 a season). At any other outfield slot it is −0.016 (0.8) and −0.023
  (1.1).
- **The striker costs 1.8 times the rest at every rating** (SE 0.16, five ratings pooled). A fixed extra amount
  (0.46 attribute points at every rating, SE 0.07) fits equally well, so the run cannot tell a multiple from an amount.
  The two differ only at 15, where the striker measures 0.69 (SE 0.16): the multiple predicts 0.46, the amount 0.62.
- **Defence is not cheaper than midfield.** At a rating of 1: centre back 0.92 attribute points, full back 0.56, central
  midfield 0.65, wide attacker 0.92 (SE 0.14 each). Defence minus midfield and wide: −0.05 (SE 0.14). Study 47's
  "defence about half" was noise (it was 1.6 SE there).
- **Attacking midfielders behind a lone striker cost the most.** On the earlier tactic the attacking midfielder
  centre costs 1.19 attribute points at a rating of 10 and 2.06 at 1 (SE 0.28), the two wide attackers 0.64 and 1.57
  (SE 0.20), the striker 0.59 and 1.10, and the six behind them 0.47 and 0.54 (SE 0.12). The three attacking
  midfielders cost 1.7 times the average slot there (SE 0.15); on the older tactic the wide attackers cost 0.9 times
  (SE 0.09). So an attacking-midfield slot's size depends on the tactic. Counting the attacking midfielder centre
  with the strikers fits both tactics better than the app's split: 1.58 times the average for those slots (SE 0.08)
  and 0.86 for every other (SE 0.04). Wide attackers are 1.03 over both tactics (SE 0.08), 2.5 SE above defence and
  central or defensive midfield (0.80, SE 0.05).
- **Defensive midfield costs what the rest cost:** 0.5 to 0.8 times the average slot (SE 0.25 each for the two
  slots).
- **The level of the curve repeats on a third tactic:** 0.59 at a rating of 10 and 0.95 at 1 over the earlier
  tactic's ten slots (SE 0.09), against 0.59 and 0.91 on the older one.
- **Several at once add up.** With 1, 2, 4 or 10 starters out of position, the squared term is +0.0001 a starter pair
  at a rating of 1 (t 0.2) and +0.0009 at 10 (t 1.9); over all replays t 1.0. Ten cost ten times one at a rating of 1
  (−0.293 against −0.303).
- **The team-mate is the captain, and his effect does not show in play.** In all 50 fixtures one starter's move out
  of position lowers every team-mate's number by 4% to 10%; naming another starter captain moves the effect to him.
  In play the captain out of position costs no more than another man of his group: +0.006 expected points a game
  (SE 0.005).
- **The strength of the favourite does not change the cost in attribute points.** A rating of 1 costs 0.91 in the
  closer half of the fixtures and 0.91 in the other half (SE 0.05 each), each divided by its own half's attribute
  point. In expected points the closer half costs more (−0.030 against −0.026), because every attribute point is
  worth more there. There are no underdog fixtures: the user's club is expected to take at least 1.40 points in every
  one of the 50.
- **Both of a slot's ratings count, and they add up; the out-of-possession one counts for more.** On the current
  tactic, one starter with only his in-possession rating low costs 0.15 attribute points, with only his
  out-of-possession rating low 0.42, with both low 0.56 (SE 0.10 each; ratings of 10 and 1 pooled). The difference
  between the phases is 0.27 (t 2.2); Study 47 found the same direction (t 2.4). The two together put about 60% of
  the cost on the out-of-possession rating.
- **One rating low costs the same at 10 as at 1,** as in Study 47: 0.17 and 0.12 in possession, 0.43 and 0.41 out of
  possession.
- **The striker's size belongs to the slot, not to the striker rating.** For the current tactic's strikers, who are
  attacking midfielders out of possession, the striker rating alone costs 0.42 and the attacking-midfield rating
  alone 0.77 (SE 0.17 each); the other slots' single ratings cost −0.01 and 0.21. The slot's extra cost shows in both
  phases, so one size for both phases, chosen by the in-possession position as the app does, is right.
- **A stranger costs less on the current tactic than on the older one:** 0.45 attribute points at a rating of 10 and
  0.62 at 1 (SE 0.11), against 0.59 and 0.91 (the difference at 1 is 2.5 SE). The striker slots still cost about 2.6
  times the rest there.
- **A related natural position takes about a fifth off the cost at low ratings.** On new seeds, ten starters at a
  slot rating of 1 cost 0.78 attribute points each when natural in an unrelated position and 0.70 in a related one
  (difference 0.08, SE 0.05; Study 47 had 0.85 and 0.59). At a rating of 5: 0.69 and 0.48 (difference 0.22, SE 0.05,
  t 4.3). Both ratings and both studies together: about 0.15 less, a fifth.
- **Natural in two other positions costs less again:** 0.56 at a rating of 1 (SE 0.05), against 0.70 natural in the
  related one alone (t 2.6) and 0.78 in the unrelated one alone (t 4.3). The app's curve is for a man natural in one
  unrelated position, the dearest real case.
- **Wing back was not measured.** None of the 96 saved matches has a wing back as the in-possession slot.

## Design

Every lowered starter is in Study 47's "realistic" state: his slot rating (both ratings, for a slot with two
positions) at the level, one unrelated other position at 20, every other outfield rating at 1. Nobody is left natural
nowhere. Natural starters are rated 20 in their slots. Condition and sharpness are 100% and the assistant manages.

The designs are random: each replay is one configuration on its own seed, and one regression with a constant for
each saved match gives every cost. Every replay also moves each starter's attributes by −2, 0 or +2 in-game points
(0 twice as likely), so the value of an attribute point comes from the same replays, for each position group.
`port/validation/study48_position_slots.py`; the related-positions run uses Study 47's paired arms.

| Run | Saved matches | Design | Replays | Parts |
|---|---|---|---|---|
| Main (`runs/s48a`) | 50 fixtures with the older tactic, friendlies left out | 70%: each starter lowered with probability 0.6 to 15, 12, 10, 5 or 1; 25%: 1, 2, 4 or 10 starters at random, all at 10 or all at 1; 5%: nobody | 79,863 | 1, 2, 5, 7, 8 |
| Current tactic (`runs/s48b`) | 16 matches (8 league, 3 cup, 5 friendlies) | starters with two positions: natural (40%), or the in-possession rating, the out-of-possession rating or both at 10 or 1, the other rating 20; wide midfielders also with both low and natural as the wide attacker on their side; the two centre backs natural, 10 or 1 | 29,915 | 4, 6 (closest pair), 8 |
| Related positions (`runs/s48d`) | the 24 newest fixtures that are not friendlies (16 older tactic, 8 current), 75 new seeds | Study 47's paired arms against everyone natural, all ten starters at once: slot ratings 1 or 5 with a related or an unrelated natural position; slot ratings 1 and natural in both | 10,789 | 6 |
| Earlier tactic (`runs/s48c`) | 10 matches (8 league, 2 friendlies) | each starter natural, at 10 or at 1 | 23,909 | 3, 8 |

**The tactics.** The older tactic has two strikers, two wide attackers, two central midfielders (defensive midfield
out of possession), two centre backs and two full backs. The current one has three strikers who are attacking
midfielders out of possession, two wide midfielders who are full backs out of possession, two central midfielders, a
defensive midfielder who is a centre back out of possession and two centre backs. The earlier one has one striker,
an attacking midfielder centre (central midfield out of possession), two wide attackers, two defensive midfielders
(one of them central midfield out of possession) and a back four.

**Unrelated position.** The one position rated 20 is chosen so that it is not related to the slot, as Study 47 found
the engine's relations: defensive midfield for a defender, right back for a midfielder, wide attacker or striker.

**Replays lost:** 137 of the main run's 80,000 configurations did not finish (0.17%), spread over the fixtures.

## Results

Costs are for one starter. "Attribute points" divides by the value of one point on every attribute of one outfield
starter on the same replays: 0.0306 expected points a game (SE 0.0004) in the main run. A season is 46 matches.

### 1. Every group at every rating

The value of an attribute point by group (expected points a game for one starter): striker 0.0403, centre back
0.0302, wide attacker 0.0291, full back 0.0287, central midfield 0.0250 (SE 0.0010 each).

| Slot rating | Striker | Central midfield | Wide attacker | Centre back | Full back | All ten slots |
|---|---|---|---|---|---|---|
| 15 | 0.69 | −0.07 | 0.30 | 0.20 | 0.14 | 0.25 (0.06) |
| 12 | 0.63 | 0.32 | 0.51 | 0.27 | 0.39 | 0.43 (0.06) |
| 10 | 0.80 | 0.57 | 0.59 | 0.51 | 0.46 | 0.59 (0.03) |
| 5 | 1.18 | 0.62 | 0.47 | 1.07 | 0.72 | 0.81 (0.06) |
| 1 | 1.50 | 0.65 | 0.92 | 0.92 | 0.56 | 0.91 (0.03) |

Attribute points; SE 0.16 for each group at 15, 12 and 5, and 0.14 at 10 and 1. The aim was 0.15.

In expected points a game the striker costs −0.021, −0.019, −0.024, −0.036 and −0.046 at 15, 12, 10, 5 and 1, and the
other four groups on average −0.004, −0.011, −0.016, −0.022 and −0.023.

**Mechanism.** A striker out of position loses chances made: expected goals for fall by 0.09 a game at a rating of 1
and expected goals against barely move. A centre back at 1 loses at both ends (−0.03 for, +0.03 against). The other
groups lose mostly chances made.

**A multiple or an amount?** Three ways of describing the 25 figures fit about equally well:

| Model | Fit (chi-squared) | Striker |
|---|---|---|
| One curve for every slot | 61.9 on 20 | — |
| The striker pays a multiple of the rest | 23.5 on 19 | 1.82 times (SE 0.16) |
| The striker pays an extra amount | 24.2 on 19 | +0.46 attribute points (SE 0.07) |
| Both | 22.6 on 18 | 1.44 times (SE 0.38) and +0.23 (SE 0.21) |

- The slot matters beyond doubt (the first row against the others).
- The multiple and the amount cannot be told apart. The striker's multiple of the rest is 1.5 at 10, 1.6 at 5 and
  2.0 at 1; his extra amount is 0.26, 0.45 and 0.74. At 15 the striker costs 0.69 against 0.14 for the rest, which
  leans towards an amount, but that is one figure with an SE of 0.16.
- With the multiple, the rest pay 0.25, 0.36, 0.49, 0.69 and 0.79 at 15, 12, 10, 5 and 1 (SE 0.05 to 0.07) and the
  striker 1.82 times that.

**In his own attribute points** the striker stands out less, because each of his attribute points is worth more:
1.14 of his own points at a rating of 1 (SE 0.11), against 0.97 for a wide attacker, 0.93 for a centre back, 0.80 in
central midfield and 0.60 at full back.

### 2. Defence against midfield

| Slot rating | Centre back and full back | Central midfield and wide | Difference (SE) |
|---|---|---|---|
| 15 | 0.17 | 0.12 | +0.05 (0.16) |
| 12 | 0.33 | 0.41 | −0.08 (0.16) |
| 10 | 0.49 | 0.58 | −0.09 (0.14) |
| 5 | 0.90 | 0.54 | +0.35 (0.16) |
| 1 | 0.74 | 0.79 | −0.05 (0.14) |

Defence costs the same as midfield. Giving each of the five groups its own size improves the fit a little and not
significantly (chi-squared 17.6 on 16 against 23.5 on 19): wide attacker 0.92 of the average, centre back 1.03, full
back 0.74, central midfield 0.75, striker 1.57 (SE 0.09 each). Full back and central midfield are each about 2.8 SE
below the average, so they may be somewhat cheaper; centre back is not.

### 3. Attacking midfield centre, defensive midfield, wing back

The earlier tactic's 10 saved matches, each starter natural, at 10 or at 1 (23,909 replays). The attribute point is
worth 0.0287 expected points a game here (SE 0.0007); by group: wide attacker 0.0339, striker 0.0327, attacking
midfield centre 0.0293, defensive midfield 0.0275, centre back 0.0274, full back 0.0263, the defensive midfielder who
is a central midfielder out of possession 0.0219.

| Slot (in possession / out) | Starters | At 10 | At 1 | SE | Size: times the ten-slot average (SE) | Expected points a game at 10, at 1 |
|---|---|---|---|---|---|---|
| Attacking midfield centre / central midfield | 1 | 1.19 | 2.06 | 0.28 | 2.13 (0.25) | −0.034, −0.059 |
| Wide attacker | 2 | 0.64 | 1.57 | 0.20 | 1.49 (0.18) | −0.018, −0.045 |
| Striker | 1 | 0.59 | 1.10 | 0.28 | 1.11 (0.25) | −0.017, −0.032 |
| Defensive midfield | 1 | 0.68 | 0.25 | 0.28 | 0.51 (0.25) | −0.019, −0.007 |
| Defensive midfield / central midfield | 1 | 0.67 | 0.59 | 0.28 | 0.76 (0.25) | −0.019, −0.017 |
| Full back | 2 | 0.58 | 0.74 | 0.20 | 0.84 (0.18) | −0.017, −0.021 |
| Centre back | 2 | 0.15 | 0.47 | 0.20 | 0.43 (0.18) | −0.004, −0.013 |
| All ten slots | 10 | 0.59 | 0.95 | 0.09 | 1 | −0.017, −0.027 |

Attribute points for one starter. The size is the slot's two costs over the ten-slot costs, both ratings together.

- **The attacking midfielder centre costs the most:** 1.23 attribute points more than the other nine starters at a
  rating of 1 (SE 0.30, t 4.2) and 0.67 more at 10 (t 2.3). Against the striker of this tactic: +0.96 at 1 (SE 0.40,
  t 2.4). A season at a rating of 1: 2.7 points, against 1.3 for the average slot.
- **It is not his attributes.** One of his attribute points is worth what anyone's is (0.0293 against 0.0287). In
  his own attribute points he still loses 2.02 at a rating of 1 (SE 0.31).
- **The front four against the six behind them:** 0.77 against 0.47 at a rating of 10 (difference 0.30, SE 0.18) and
  1.58 against 0.54 at 1 (difference 1.03, SE 0.18, t 5.7).
- **Mechanism.** The attackers lose chances made: expected goals for fall by 0.10 a game with the attacking
  midfielder centre at 1, 0.08 with a wide attacker, 0.08 with the striker, and expected goals against barely move.
  The six behind them lose 0.01 to 0.02 at each end.
- **Defensive midfield** costs 0.68 at 10 and 0.25 at 1 (two positions the same), and 0.67 and 0.59 with central
  midfield out of possession. Neither is told apart from the back four (defence minus the two: +0.18 at a rating of
  1, SE 0.24). Defence is again no cheaper than the midfield beside it.
- **Wing back cannot be measured:** no saved match has one as the in-possession slot.

**The two tactics together.** Sizes with each tactic's ten slots averaging 1 (the older tactic's from part 2):

| Slot | Older tactic (two strikers) | Earlier tactic (one striker) | Together (SE) | Do the tactics agree? |
|---|---|---|---|---|
| Striker | 1.57 (0.09) | 1.11 (0.25) | 1.52 (0.08) | yes (1.7 SE apart) |
| Attacking midfield centre | — | 2.13 (0.25) | 2.13 (0.25) | one tactic |
| Wide attacker | 0.92 (0.09) | 1.49 (0.18) | 1.03 (0.08) | **no** (2.8 SE apart) |
| Centre back | 1.03 (0.09) | 0.43 (0.18) | 0.91 (0.08) | no (3.0 SE apart) |
| Full back | 0.74 (0.09) | 0.84 (0.18) | 0.76 (0.08) | yes |
| Central and defensive midfield | 0.75 (0.09) | 0.51, 0.76 (0.25) | 0.73 (0.08) | yes |
| Defence and midfield together | 0.84 (0.05) | 0.63 (0.10) | 0.80 (0.05) | yes (1.9 SE apart) |

How well a fixed set of sizes fits the twelve figures:

| Sizes | Fit (chi-squared) | Fitted sizes (SE) |
|---|---|---|
| One size | 100.7 on 11 | — |
| The app's two: striker, every other slot | 55.6 on 10 | 1.52 (0.08), 0.89 (0.04) |
| Two: striker and attacking midfield centre, every other slot | 35.8 on 10 | 1.58 (0.08), 0.86 (0.04) |
| Three: those, with wide attackers apart | 29.3 on 9 | 1.58 (0.08), 1.03 (0.08), 0.80 (0.05) |
| Three, with the attacking midfielders' size free in each tactic | 20.2 on 8 | 1.52; 0.92 and 1.71; 0.80 |

- **Counting the attacking midfielder centre as a striker slot is the largest gain** (55.6 to 35.8 with no extra
  size). It rests on one slot in ten matches.
- **A size of about 1 for wide attackers helps a little more** (35.8 to 29.3 for one more size, t 2.5).
- **No fixed set of sizes fits both tactics well.** The slots behind a lone striker carry more of the attack than
  the wide attackers beside two strikers, and the lone striker less than each of a pair. Two tactics cannot say what
  sets that: the number of strikers, the roles or the instructions.
- **The current tactic agrees in kind:** its front three, strikers in possession and attacking midfielders out of
  it, cost 2.6 times the other slots (part 4).

### 4. Which position sets the slot's size

The current tactic has eight starters with two positions: three strikers who are attacking midfielders out of
possession (two wide, one central), two wide midfielders who are full backs, two central midfielders who are
defensive midfielders, and a defensive midfielder who is a centre back. Each was natural, or had one rating or both
at 10 or 1. The rating not lowered stays 20, and he is rated 20 in one unrelated third position as well. The
attribute point is worth 0.0290 expected points a game here (SE 0.0007).

**All eight together** (attribute points for one starter; SE 0.13 a figure, 0.10 pooled):

| Lowered | To 10 | To 1 | Pooled |
|---|---|---|---|
| In-possession rating only | 0.17 | 0.12 | 0.15 |
| Out-of-possession rating only | 0.43 | 0.41 | 0.42 |
| Both | 0.42 | 0.69 | 0.56 |

- **The phases add up:** in possession plus out of possession, less both: 0.01 (SE 0.16).
- **Out of possession costs more:** 0.27 more than in possession (SE 0.13, t 2.2). Study 47 measured 0.18 and 0.26 on
  12 of these matches with other seeds (t 2.4). Weighted together: 0.17 in possession, 0.29 out of possession, a
  difference of 0.09 (SE 0.03, t 2.8). About 60% of the cost sits on the out-of-possession rating.
- **Against the mean rule** (each rating pays half of what both pay): the in-possession rating pays 0.13 less than
  half (SE 0.10) and the out-of-possession rating 0.14 more (SE 0.10).
- **One rating low costs the same at 10 as at 1** (differences −0.05 and −0.02, SE 0.18): the two phases average
  0.30 at 10 and 0.27 at 1 (SE 0.09). The app charges half the curve, which for these eight starters is 0.33 at 10
  and 0.50 at 1, so it is right at 10 and 0.23 high at 1 (2.5 SE). Study 47 found the same (0.22 at both ratings).
  Reading the low rating as no lower than 10 when the slot's other rating is 15 or more would fit both studies.
  Both ratings low do cost more at 1 than at 10 (0.27 more, SE 0.18).

**By group** (ratings of 10 and 1 pooled; attribute points for one starter):

| Group (in possession / out) | Starters | In-possession rating only | Out-of-possession rating only | Both | SE |
|---|---|---|---|---|---|
| Striker / attacking midfield | 3 | 0.42 | 0.77 | 0.94 | 0.17 |
| Central midfield / defensive midfield | 2 | −0.21 | 0.36 | 0.39 | 0.21 |
| Wide midfield / full back | 2 | 0.12 | 0.35 | 0.29 | 0.23 |
| Defensive midfield / centre back | 1 | 0.12 | −0.35 | 0.21 | 0.30 |
| Centre back (one position) | 2 | — | — | 0.49 | 0.15 |
| The four groups that are not strikers, by starters | 7 | −0.01 (0.13) | 0.21 (0.13) | 0.36 (0.10) | |

- **The striker slot costs more in both phases.** Against the other groups: +0.41 with the in-possession rating low
  (SE 0.22), +0.65 with the out-of-possession rating low (SE 0.22, t 2.9), +0.60 with both (SE 0.21, t 2.9).
- **So the size is the slot's.** If the larger size belonged to the striker rating alone, lowering only the
  attacking-midfield rating would cost what another slot's out-of-possession rating costs (0.21). It costs 0.77.
  One size for both of the slot's phases fits; the in-possession position is a workable way to pick it. An attacking
  midfielder in possession carries a larger size too on the earlier tactic (part 3).
- **The striker slot is 2.6 times the rest here** (0.94 against 0.36 with both low), as on the older tactic within
  the noise (1.8, SE 0.16).
- **The mean rule by slot:** for the striker slot the app charges 0.51 (at 10) and 0.77 (at 1) for one rating low;
  measured 0.42 and 0.77 for the two phases, so the mean is right. For the other slots it charges 0.23 and 0.34;
  measured −0.01 and 0.21 (SE 0.13), so it is about 0.2 high there, which is 1.5 to 2 SE.

**The level on this tactic.** With both ratings low, all ten starters average 0.45 attribute points at 10 and 0.62 at
1 (SE 0.11), against 0.59 and 0.91 on the older tactic. The gap at 1 is 0.29 (SE 0.11, 2.5 SE). The app's values
give 0.63 and 0.94 for this tactic's mix of slots.

### 5. Several at once

A quarter of the main run's configurations put exactly 1, 2, 4 or 10 starters at random out of position, all at 10 or
all at 1.

| Starters out of position | At 10: total (SE 0.013), a starter | At 1: total (SE 0.013), a starter |
|---|---|---|
| 1 | −0.041, −0.041 | −0.031, −0.031 |
| 2 | −0.056, −0.028 | −0.060, −0.030 |
| 4 | −0.091, −0.023 | −0.120, −0.030 |
| 10 | −0.182, −0.018 | −0.293, −0.029 |

Expected points a game. Fitted as a × k + c × k²:

- **At 1:** c = +0.0001 (SE 0.0005, t 0.2). Ten cost −0.293, ten times one −0.303.
- **At 10:** c = +0.0009 (SE 0.0005, t 1.9). Ten cost −0.176, ten times one −0.256. This leans towards the first man
  costing more than the tenth, but it rests on the one-starter figure (−0.041, SE 0.013), which is 1.7 SE above the
  figure from all replays (−0.018).
- **All replays,** the full model with (number lowered)² added: +0.00025 (SE 0.00026, t 1.0).

No squared term is needed.

### 6. Related positions

All ten outfield starters at once, against everyone natural, on 75 seeds Study 47 did not use (1,800 replays an
arm). Attribute points for one starter use Study 47's value for these fixtures (0.0336 expected points a point).

| Slot ratings | Natural in | Expected points a game, ten starters (SE) | Attribute points a starter (SE 0.05) | Engine's number kept at kick-off |
|---|---|---|---|---|
| 1 | one unrelated position | −0.262 (0.018) | 0.78 | 50% |
| 1 | one related position | −0.234 (0.017) | 0.70 | 67% |
| 1 | both of those | −0.189 (0.018) | 0.56 | 67% |
| 5 | one unrelated position | −0.233 (0.017) | 0.69 | 58% |
| 5 | one related position | −0.160 (0.017) | 0.48 | 69% |

- **At a rating of 1** the related position saves 0.08 attribute points (SE 0.05, t 1.6). Study 47 measured 0.26
  (SE 0.09) on other seeds; together 0.12 (SE 0.04, t 2.8). Study 47's 0.59 was low by chance: the two studies
  together give 0.81 unrelated and 0.66 related.
- **At a rating of 5** it saves 0.22 (SE 0.05, t 4.3).
- **Ratings of 1 and 5 together** (this run): 0.15 less with a related position (SE 0.04, t 4.2), a fifth of the
  unrelated cost.
- **Natural in two other positions** (one related, one not) costs 0.56: 0.13 less than natural in the related one
  alone (SE 0.05, t 2.6) and 0.22 less than in the unrelated one alone (t 4.3). The engine's kick-off number is the
  same as with the related position alone (67%), so the number at kick-off does not show this; the result does.
- **Study 47 found no gain from a related position at slot ratings of 10 and 14.** That was not rerun.

**The closest pair** (current tactic's run). A wide midfielder with both slot ratings low who is natural as the wide
attacker on his side: 0.05 attribute points (SE 0.23; ratings of 10 and 1 pooled). The same man natural in an
unrelated position instead: 0.29 (SE 0.23). The closest pair costs about nothing, but the unrelated cost at this slot
is small too, so the two are not told apart (difference −0.24, SE 0.28).

### 7. The team-mate effect

**Who he is.** Each starter in turn was put out of position (slot ratings 1) in all 50 fixtures and the engine's
number for every starter read at kick-off, without scoring a match. In every fixture exactly one starter's move
lowers his nine team-mates' numbers: by 6.9% on average (4.3% to 9.9%). He is a centre back in 32 fixtures, a full
back in 15, a central midfielder in 2 and a striker in 1. Naming any other starter captain moves the effect to that
starter (his team-mates then fall 4% to 12% when he is out of position), and naming the same man captain changes
nothing. He is the captain.

**It grows with his own loss.** In one fixture with a centre back as captain, his team-mates keep 98.9% of their
number with his slot rating at 18, 98.0% at 15, 96.4% at 12, 95.0% at 10, 94.5% at 5 and 92.8% at 1.

**In play it costs nothing extra.** The captain out of position against another man of his group at the same rating:

| Captain lowered | Extra expected points a game (SE) | t | Replays with him lowered |
|---|---|---|---|
| to any rating | +0.006 (0.005) | +1.2 | 41,972 |
| to 10 or lower | +0.007 (0.005) | +1.5 | 28,549 |
| to 1 | +0.007 (0.007) | +1.0 | 10,920 |

If the team-mates' lost 7% counted at the price Study 47 found for a player's own number, the captain at 1 would cost
about 0.1 expected points a game more than another man. The measured figure rules out anything beyond −0.007 (95%).
The kick-off number of the team-mates falls, and the result does not follow it.

### 8. The strength of the favourite

The 50 fixtures split at the median of their expected points with nobody out of position.

| Slot rating | Closer half (1.40 to 2.05 expected points; attribute point 0.0333) | Other half (2.08 to 2.64; attribute point 0.0279) |
|---|---|---|
| 15 | 0.28 (0.09) | 0.23 (0.09) |
| 12 | 0.47 (0.09) | 0.39 (0.09) |
| 10 | 0.60 (0.05) | 0.56 (0.05) |
| 5 | 0.75 (0.09) | 0.88 (0.09) |
| 1 | 0.91 (0.05) | 0.91 (0.05) |

Attribute points of each half, for one starter. In attribute points the cost is the same in both halves. In expected
points the closer half costs about a fifth more at 10 and 1 (−0.020 against −0.016, −0.030 against −0.026), in step
with its larger attribute-point value. No fixture of the older tactic has the user's club as underdog.

**The earlier tactic** shows the same: 0.51 at a rating of 10 and 0.94 at 1 in its closer five matches (SE 0.13),
0.67 and 0.96 in the other five (SE 0.12). The user's club is expected to take at least 1.68 points in all ten.

**The current tactic's closest fixtures.** Three league fixtures there are near even or worse for the user's club
(0.91, 1.28 and 1.36 expected points with nobody out of position). A starter with both ratings low costs 0.52
attribute points in those three (SE 0.19) and 0.54 in the other thirteen (SE 0.09). One fixture alone (0.91) is too
few replays to price an underdog apart.

## Caveats

- **One squad,** the favourite in every fixture but one.
- **"Striker" in the main run is a striker in both phases.** The current tactic's strikers are attacking midfielders
  out of possession; part 4 covers them.
- **The current tactic's run has 16 saved matches,** five of them friendlies, and each group's figures there have
  SEs of 0.17 to 0.30 attribute points.
- **One rating low** is measured with the other rating at 20 and a third position at 20.
- **One other natural position, unrelated,** except in part 6. Part 6 puts all ten starters in the state at once
  and uses Study 47's attribute-point value; its related and unrelated positions are Study 47's (the position that
  keeps the engine's number highest or lowest).
- **The captain** was priced as a regressor in a random design: the comparison is with other men of his group, and in
  47 of the 50 fixtures he is a defender.
- **The multiple against the amount** for the striker is not settled.
- **The earlier tactic's run has 10 saved matches** (two friendlies) and one attacking midfielder centre, one
  striker and two defensive midfielders: each of those slots has an SE of 0.28 attribute points. Its sizes are
  measured at ratings of 10 and 1 only.
- **Slot sizes differ between tactics** for attacking midfield and centre back. Three tactics of one club do not
  show what drives that.

## Reproduce

```sh
P=port/validation/study48_position_slots.py
.venv/bin/python $P build runs/s48a --team "Your Club" --exclude Friendly --tactic old --design slots --configs 80000
.venv/bin/python $P scan runs/s48a               # who lowers his team-mates (no replays scored); --captain names each starter captain
.venv/bin/python $P run runs/s48a --workers 10   # resumable
.venv/bin/python $P report runs/s48a
.venv/bin/python $P build runs/s48b --team "Your Club" --tactic current --design phases --configs 30000 --keep-repeats
.venv/bin/python $P build runs/s48c --team "Your Club" --tactic early --design levels --configs 24000 --keep-repeats
P7=port/validation/study47_position_check.py     # related positions: Study 47's paired arms on 75 new seeds
.venv/bin/python $P7 build runs/s48d --team "Your Club" --exclude Friendly --seeds 75 --first-seed 101 --arms ref,far20,near20,far20+slot5,near20+slot5,two20
```
`run` and `report` work the same for every folder.
