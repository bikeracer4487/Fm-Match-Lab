# Position familiarity (rating for the slot played): a small cost; the app's steps are far too harsh below 15

**Status:** superseded by [2026-12-01-position-familiarity-all-ratings.md](2026-12-01-position-familiarity-all-ratings.md) (Study 35: all fourteen ratings; it confirms this file's slot-only figures).
**Study:** docs/studies/33-position-familiarity.md · **Runs:** runs/study32-positions (not committed) · **Game:** FM27 27.1.1 · **Finished:** 1 December 2026
**Evidence label for the app:** FM27 measured (FM27 Match Lab, Study 33; Study 17b agrees)

## Parameters

E = the cost in attribute points (as in `2026-12-01-condition-sharpness.md`), from the straight line fitted through
all six measured ratings: 0.0023 xPts per rating point below 20 (SE 0.0003, t −7.4) ÷ 0.033 per attribute point =
0.07 attribute points per rating point below 20. Factor = 1 − E × ΔR / R̄ (ΔR ≈ 5.26 under straight-line scaling;
R̄ = the XI's average slot rating).

| Parameter | Now (app) | Now (evidence) | Measured (xPts per game, t) | E | Suggested at R̄ = 50 / 60 | Confidence |
|---|---|---|---|---|---|---|
| `familiaritySteps` minimum 18 | 1.00 | carried over | +0.009 (+1.5) at 18 | 0.1 | 1.00 / 1.00 | solid |
| `familiaritySteps` minimum 15 | 0.95 | carried over | −0.014 (−2.3) at 15 | 0.35 | 0.96 / 0.97 | likely |
| `familiaritySteps` minimum 13 | 0.90 | carried over | −0.031 (−5.2) at 13 | 0.5 | 0.95 / 0.96 | solid (line) |
| `familiaritySteps` minimum 10 | 0.80 | carried over | −0.018 (−3.0) at 10 | 0.7 | 0.93 / 0.94 | solid (line) |
| `familiaritySteps` minimum 8 | 0.60 | carried over | −0.023 (−3.8) at 8 | 0.8 | 0.91 / 0.93 | solid (line) |
| `familiaritySteps` minimum 5 | 0.35 | carried over | −0.033 (−5.7) at 5 | 1.0 | 0.89 / 0.91 | solid |
| `familiaritySteps` minimum 0 | 0.10 | carried over | not tested | about 1.4 (the line extended) | 0.85 / 0.88, label derived | weak |
| `outOfPositionBelow` | 10 | derived | competent (10) costs about 0.7 attribute points | keep as a warning label; it is not a large cost | solid |

Each step applies from its minimum up to the next step, so its factor is the cost at the minimum (slightly harsh
within the step). Per season (× 46), one starter at 10 in every game costs about 1 expected point; at 5 about 1.5.

## How to convert

Measured cost per rating level → E = cost ÷ 0.033 (the value of one point on every attribute of an outfield starter in
this run; Study 31 Part A gives 0.034 for the user's squad) → factor = 1 − E × ΔR / R̄, the app's own ΔR and R̄.
Use the straight line (E = 0.07 × (20 − rating)) rather than the single levels: 13 measured worse than 10, which is
noise (difference t −1.7).

**Form: a fixed cost fits as well as a factor.** A better player did not lose noticeably more at a low rating (per
attribute point −0.001 to −0.005, all |t| < 2). The app's multiplier with a factor computed from R̄ is fine.

**Per position: no.** No position group differs from the pooled curve.

## What was measured

10,000 replays of 16 saved matches (the user's club and a Championship club from another save), every player of both
sides levelled to 12 on attributes, Study 31's random design with `--positions`: each outfield starter's rating for
the slot he plays, in and out of possession, natural (20) half the time, otherwise 18, 15, 13, 10, 8 or 5, together
with random condition, sharpness and attributes. One regression with a constant per saved match.

## Caveats

- Only the slot's own rating moved; the player's ratings for every other position stayed as saved. Study 17b: capping
  every position rating of the outfield starters at 10 costs three times as much as capping only their own
  positions (−0.30 against −0.10 expected points for ten players). A real player out of position usually also has low
  ratings for the positions around his slot, so his true cost is likely larger than this table; how much is not
  measured.
- Attributes that suit the slot less are a separate cost, which the app's slot rating already covers.
- Levelled attributes (12); one run. Ratings below 5 not tested.
- Goalkeepers: not varied here. A goalkeeper's position rating is shot-stopping and matters far more (Studies 17b and
  21: at 10, about 0.7 more goals conceded a game); do not use this table for goalkeepers.

## Not answered

- The cost of low ratings in the positions next to the slot (Study 17b's larger effect), one player at a time.
- How quickly a player learns a position (`learnabilityRules`): between matches.

**History:** 1 December 2026: first version.
