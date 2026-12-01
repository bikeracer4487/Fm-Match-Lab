# Study 35: what a player out of position costs, counting the positions around his slot

**Status:** done, 1 December 2026, FM27 27.1.1: Part A (with Part C), 14,972 random replays; Part D (four swaps), 11,845 replays, after a first run that did not move the players and was discarded (see Part D).
Part B was not run: it was only to run if one of Part A's terms reached |t| ≥ 3, and none did.
The lineup app wrote the design (its `docs/superpowers/specs/2026-12-01-fm27-position-familiarity-neighbours-lab-study-design.md`).

**Question.** Study 33 lowered only one player's rating for the slot he plays and found a small cost: about 1 attribute
point at 5. Study 17b found that capping every position rating of the ten outfield starters cost three times as much
as capping only their own. So for one outfield starter, what does a slot cost given all fourteen of his position
ratings: the slot's own rating, the ratings of the positions next to it, and every other position's rating?

**In short:**
- **The slot's own rating: small, and it stops growing below 5.** One outfield starter at 15 in his slot costs
  −0.006 expected points a game, at 10 −0.016, at 5 −0.023, at 1 −0.025 (t −3.2), against natural (20). In attribute
  points: 0.2, 0.5, 0.7, 0.8. Study 33 found the same within its noise (0.35, 0.55, 1.0).
- **The positions around the slot: smaller still, but there.** All of his ratings next to the slot at 10 or 1 cost
  0.2 to 0.3 attribute points; every other position at 10 or 1 costs 0.2 to 0.4. No single term reaches |t| 3, but
  together (the four, averaged) they cost 0.29 attribute points a group (t −2.8). It makes no difference whether those
  ratings are 10 or 1.
- **Everything at its worst** (1 in the slot, 1 everywhere else) costs 1.3 attribute points (t −3.3). For the app that
  is a factor of about ×0.86. The app's current factor for a rating below 5 is ×0.10.
- **The costs add up.** A low slot rating with low ratings around it costs no more than the two separately (both
  interactions |t| < 1.5).
- **A typical natural** (20 in his slot, his own saved ratings elsewhere) costs 0.20 attribute points against natural
  everywhere (t −1.0): the app's ×1.00 is right for him. A **specialist** (20 in the slot, 1 everywhere else) costs
  0.53 (t −2.3).
- **Both phases count.** For starters whose positions differ in and out of possession, the out-of-possession rating
  at 1 alone costs −0.029 (t −3.5), the in-possession rating −0.022 (t −2.7). They cannot be told apart (difference
  t 0.6). The forum's claim that only the in-possession position counts does not hold.
- **No position group differs** from the pooled result at |t| ≥ 3.
- **Real swaps cost less than the rule says** (Part D). Two starters exchanging slots cost a fifth to a half of what
  the rule predicts from their saved ratings, and the order of the four swaps is right. The rule is an upper bound.
- **Study 17b adds up from these figures.** Ten players at 10 in the slot, next to it and elsewhere: 10 × (−0.016 −
  0.007 − 0.013) = −0.36 expected points, against 17b's −0.30. Only the slot, at 10: 10 × −0.016 = −0.16, against
  17b's −0.10. So 17b's larger cost is ten small costs from the ratings around the slot, which add up.

## Design

Study 33's random design (`port/validation/study35_position_neighbours.py build --part A`).

- **Matches.** 16 saved matches, 15 fixtures: the user's club in League Two, League One and cups, and a Championship
  club from another save. Every player of both sides is levelled to 12 on attributes. Condition and sharpness are at
  100%.
- **Draws.** In every replay, each outfield starter of the team gets three independent draws.
  - **The slot's rating,** in and out of possession together: 20 half the time, otherwise 15, 10, 5 or 1 (one eighth
    each).
  - **The ratings next to his slot,** all set together: as saved (two fifths), or 20, 10 or 1 (one fifth each).
  - **Every other outfield position,** set together, with the same levels.
- **Next to** means the same strip one line away, or the same line one strip away. The lines are defence; wing back
  and defensive midfield; midfield; attacking midfield; striker. The strips are left, centre and right. This is the
  design's table exactly. For a starter whose two positions differ, next to means next to either of them, leaving out
  the two themselves.
- **Part C.** For the two starters in each match whose positions differ in and out of possession, the two ratings are
  drawn separately: 20 half the time, otherwise 10 or 1.
- **Attributes** are shifted +3, unchanged or −3, which gives the value of one attribute point in the same run: 0.0315
  xPts (SE 0.0007).
- **The goalkeeper** stays natural, and no outfield player's goalkeeper rating is changed.
- **Analysis.** One regression with a constant per saved match.
- **Pilot.** It passed: 99.9% of replays played, every changed replay differed from the unchanged one, and the written
  ratings were found in the engine's input for the right player and positions.

## Results

These are the costs for one outfield starter against 20 (natural), per game, with t in brackets.

- E = the cost in attribute points (÷ 0.0315).
- App factor = 1 − 0.105 × E, the design's exchange rate.

| Level | xPts | Per season | xG difference | Possession (pp) | E (SE) | App factor |
|---|---|---|---|---|---|---|
| Slot 15 | −0.006 (−1.2) | −0.27 | −0.011 | −0.09 (−3.0) | 0.18 (0.16) | 0.98 |
| Slot 10 | −0.016 (−2.1) | −0.75 | −0.032 | −0.09 | 0.52 (0.25) | 0.95 |
| Slot 5 | −0.023 (−2.9) | −1.04 | −0.044 | −0.08 | 0.72 (0.25) | 0.92 |
| Slot 1 | −0.025 (−3.2) | −1.15 | −0.047 | −0.13 (−2.9) | 0.80 (0.25) | 0.92 |
| Next to the slot, 10 | −0.007 (−1.3) | −0.31 | −0.013 | −0.01 | 0.21 (0.17) | 0.98 |
| Next to the slot, 1 | −0.009 (−1.7) | −0.41 | −0.016 | −0.01 | 0.28 (0.17) | 0.97 |
| Every other position, 10 | −0.013 (−2.4) | −0.59 | −0.028 (−2.9) | −0.07 | 0.41 (0.17) | 0.96 |
| Every other position, 1 | −0.008 (−1.4) | −0.35 | −0.018 | −0.05 | 0.24 (0.17) | 0.97 |
| In possession 10 (split starters) | −0.009 (−1.1) | −0.41 | −0.013 | −0.05 | 0.28 (0.27) | 0.97 |
| In possession 1 | −0.022 (−2.7) | −1.03 | −0.042 | −0.03 | 0.71 (0.27) | 0.93 |
| Out of possession 10 | −0.008 (−1.0) | −0.37 | −0.015 | +0.04 | 0.26 (0.26) | 0.97 |
| Out of possession 1 | −0.029 (−3.5) | −1.34 | −0.052 | −0.01 | 0.93 (0.27) | 0.90 |

**Combinations, from the same fit with their covariances:**

| Combination | xPts | E (SE) | App factor |
|---|---|---|---|
| Next to and every other, both at 10 | −0.020 (−2.7) | 0.62 (0.23) | 0.93 |
| Next to and every other, both at 1 (a specialist) | −0.017 (−2.3) | 0.53 (0.23) | 0.94 |
| Slot, next to and every other, all at 10 | −0.036 (−2.8) | 1.14 (0.40) | 0.88 |
| Slot, next to and every other, all at 1 | −0.042 (−3.3) | 1.32 (0.40) | 0.86 |
| A typical natural: 20 in the slot, saved ratings elsewhere | −0.006 (−1.0) | 0.20 (0.20) | 0.98 |
| Split starter: both phases at 1 | −0.052 (−4.0) | 1.64 (0.40) | 0.83 |
| The four "around" terms, averaged (one group at 10 or 1) | −0.009 (−2.8) | 0.29 (0.10) | 0.97 |

- **The slot's curve flattens.** 5 and 1 cost the same (difference +0.003, t 0.4), and 10 and 1 differ by only 0.28
  attribute points (t 1.4). A straight line, 0.06 attribute points a rating point from 20 down to 5 and flat below,
  fits both this study and Study 33.
- **Around the slot, 10 and 1 cost the same.** Taking away a player's good ratings around his slot costs something
  once they fall to 10. Lowering them further does nothing.
- **A real player's own ratings.** For the typical saved starter, his ratings next to the slot fall 12.5 points short
  of 20 on average, and his other ratings 17.3 points short. Most players are already low around their slot, so a
  natural with his saved ratings costs little against a natural everywhere (0.20, t −1.0).
- **Split starters at 1 in both phases** (1.64, SE 0.40) measured more than an ordinary starter at 1 in his slot
  (0.80). The difference, 0.84 (SE 0.38, t −2.2), is not solid. They are different players: two a match, in their
  own roles.
- **The mechanism** is a little less possession and slightly worse chances both ways. The xG difference moves about
  twice the expected points, and possession falls by about 0.1 percentage points at the low levels. Pass completion
  does not move.
- **Minutes.** Starters low in their slot play 91 minutes against 95 for naturals: the assistant takes them off a
  little sooner.

## Part D: four swaps

Two starters exchange slots, each keeping his saved ratings, against the unchanged match:

- a full back and the winger on his flank;
- a centre back and a defensive or central midfielder;
- a central midfielder and an attacking midfielder;
- a winger and the striker.

There are about 2,400 paired replays a swap: 11,845 replays of 19 saved matches × 125 seeds, every player levelled to
12. The rule from Part A, applied to both players' saved ratings, predicts each swap's cost.

| Swap | Measured, xPts (t) | Predicted by the rule, xPts (SE) | Difference (t) |
|---|---|---|---|
| Full back and winger (FB-W) | −0.015 (−1.0) | −0.062 (0.009) | +0.047 (+2.6) |
| Centre back and DM/MC (CB-M) | −0.024 (−1.5) | −0.083 (0.010) | +0.059 (+3.1) |
| DM/MC and attacking midfielder (MC-AM) | −0.009 (−0.6) | −0.065 (0.008) | +0.056 (+3.1) |
| Winger and striker (W-ST) | +0.009 (+0.6) | −0.029 (0.006) | +0.038 (+2.3) |

- **The rule overstates what a swap costs.** On average the four swaps cost −0.010 expected points a game, against
  −0.060 predicted.
- **Shared luck doesn't explain the gap.** All four share one unchanged match, whose own luck has a standard error of
  0.012, so the gap of +0.050 is about four times that.
- **The order is right, at about half the scale.** Compared with each other, which cancels the shared match, the four
  follow the rule at 0.56 times its size (SE 0.25). The centre back and midfielder swap costs most and the winger and
  striker swap least, in both.
- **So a real swap costs between a fifth and a half of what the rule says.** Per player moved to a slot he is rated 1
  at, that is roughly 0.2-0.4 attribute points rather than 0.8.
- **Why is not known.** The swaps use the two players' real, mixed ratings, while Part A set whole groups to one level.
  Part A's slot cost may also partly come from the teammates' random ratings around the player (the design limit "one
  player at a time").
- **For the app,** the rule is an upper bound on the cost of playing someone out of position. That is one more reason
  why its familiarity steps (×0.35 at 5, ×0.10 below) are far too harsh.

**The first run measured nothing,** and was discarded.
- **What it did.** It exchanged the two players' places in the lineup. The host reorders the squad, and each player
  takes on the new slot's role and position, but the engine keeps him where he was on the pitch.
- **The evidence.** A substitute coming on took the old slot (the substitution log). A striker put in goal this way
  conceded no more than the goalkeeper (1.43 goals a game against 1.50, over 40 seeds).
- **The fix.** A swap now exchanges the two players' position ratings and feet. With every attribute levelled, those
  are all that tells two players apart.
- **The check.** Done this way, the striker's ratings in goal concede +0.48 goals a game (SE 0.17) at the same xG
  against, a save-rate effect, as Study 21 found for a goalkeeper rated 10.
- **For the app** (the lab's own app and `study.py`): changing the lineup with the `lineup` field reorders who starts
  but may not move a starter to another slot. This is not checked beyond these swaps.

## Caveats

- **Attributes are levelled** to 12 for every player, so this is the rating's cost alone. Attributes that suit a slot
  less are a separate cost.
- **Set together.** Part A sets a group of ratings to one level, while real players' ratings are mixed. The as-saved
  terms connect the two, but only roughly.
- **One player at a time.** Ten players add up to Study 17b's figure (see In short). Part D, with two players moved,
  is the direct check.
- **Not tested:** ratings 2 to 4 in the slot, and levels between 10 and 20 around it. Which positions around the slot
  carry the cost (Part B) was not run, because the whole "around" cost is near the app's threshold of 0.3 attribute
  points.
- **Two saves:** lower leagues and one Championship club.
- **The goalkeeper is not covered.** His rating is shot-stopping and costs far more (Studies 17b and 21).

## Reproduce

```sh
P=port/validation/study35_position_neighbours.py
.venv/bin/python $P build runs/s35a --part A --team "Your Club" --team "Other Club" --exclude Friendly --level 12 --configs 15000 --pilot 2000
.venv/bin/python $P pilot runs/s35a --workers 6     # must print PILOT PASS
.venv/bin/python $P run runs/s35a --workers 6        # about 1½ hours
.venv/bin/python $P report runs/s35a
.venv/bin/python $P build runs/s35d --part D --team "Your Club" --team "Other Club" --exclude Friendly --level 12 --seeds 125
.venv/bin/python $P run runs/s35d --workers 6 && .venv/bin/python $P report runs/s35d --rule runs/s35a
```
