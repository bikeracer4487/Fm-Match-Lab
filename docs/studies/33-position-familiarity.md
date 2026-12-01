# Study 33: what does one player's position rating cost?

**Status:** done (1 December 2026, 10,000 random replays, FM27 27.1.1).

**Question.** A player's rating for the position he plays (1-20 in the game: natural 18-20, accomplished 13-17,
competent 10-12, unconvincing 8-9, awkward 5-7) is what the lineup app calls familiarity, and it cuts his value hard
below 13 (×0.80 at 10, ×0.60 at 8, ×0.35 at 5). What does the match engine charge for one starter at each rating?
Study 17b found that all ten outfield starters at 10 in their own positions cost only −0.10 expected points a game;
this measures the curve one player at a time.

**In short:**
- **Small, and roughly a straight line.** One outfield starter at 15 in the slot he plays costs −0.014 expected points a
  game, at 10 −0.018, at 5 −0.033 (t −5.7), against natural (20). A straight line fits: about 0.0023 xPts per rating
  point below 20 (t −7.4).
- **In attribute points: at most about one.** Even awkward (5) costs as much as the player being 1.0 point worse on
  every attribute; competent (10) 0.7. That is far less than condition (80% = 2.1 points, Study 31).
- **No position differs** from the pooled curve.

## Design

Study 31's random design with `--positions`: in every replay each outfield starter of the team gets a random rating
for the slot he plays, in and out of possession (natural 20 half the time, otherwise 18, 15, 13, 10, 8 or 5), along
with a random condition, sharpness and ±3 on all attributes; the goalkeeper stays natural. One regression with a
constant per saved match. 16 saved matches (the user's club in League Two, League One and cups, and a Championship
club from another save), every player of both sides levelled to 12 on attributes; position ratings for every other
position stay as saved. 10,000 replays; the pilot passed (100% played, every changed replay differs, the written
ratings checked in the engine's input).

## Results

One outfield starter at that rating against natural (20), per game; t in brackets. Attribute points = cost ÷ 0.033, the
value of one point on every attribute of an outfield starter in this run.

| Rating | xPts | Points | xG difference | Attribute points (measured / straight line) |
|---|---|---|---|---|
| 18 | +0.009 (+1.5) | +0.005 | +0.019 | −0.3 / 0.1 |
| 15 | −0.014 (−2.3) | −0.026 | −0.025 | 0.4 / 0.35 |
| 13 | −0.031 (−5.2) | −0.020 | −0.053 | 0.95 / 0.5 |
| 10 | −0.018 (−3.0) | −0.026 | −0.029 | 0.55 / 0.7 |
| 8 | −0.023 (−3.8) | −0.040 | −0.040 | 0.7 / 0.8 |
| 5 | −0.033 (−5.7) | −0.041 | −0.061 | 1.0 / 1.0 |

- **The line, not the single levels.** 13 costs more than 10 here (difference t −1.7, within the noise); the straight
  line through all six (−0.0023 per point, standard error 0.0003) is the better estimate for any one level.
- **Better players do not lose noticeably more** (per attribute point −0.001 to −0.005, all |t| < 2): a fixed cost
  fits as well as a factor.
- **Where the bigger out-of-position cost is.** Study 17b found that capping *every* position rating of the outfield
  starters at 10 costs three times as much as capping their own positions only (−0.30 against −0.10 for ten
  players): the ratings of the positions a player moves into during play matter more than the one he is listed at.
  This study, like 17b's "own positions" condition, changes only the slot's rating.
- **The same run repeats Study 31's condition and sharpness curves** on 16 matches: condition 60% −0.126, 80% −0.070;
  sharpness 50% −0.060, 35% −0.088 (in attribute points 3.9, 2.1, 1.8, 2.7, as before).

## Caveats

- **Levelled attributes** (12 for every player of both sides); real position ratings for every other position.
- **Only the slot's rating.** A real player out of position usually also has low ratings for the positions around his
  slot (Study 17b: those matter more), and attributes that suit the slot less (which the app's rating covers).
- **One player at a time**; ten players at 10 (Study 17b, −0.10) is about ten times this study's −0.018 at 10, so
  costs add up.
- Ratings below 5 were not tested.

## Reproduce

```sh
P=port/validation/study31_player_condition.py
.venv/bin/python $P build runs/s33 --team "Your Club" --exclude Friendly --level 12 --positions --configs 10000 --pilot 2000
.venv/bin/python $P pilot runs/s33 --workers 6     # must print PILOT PASS
.venv/bin/python $P run runs/s33 --workers 6        # about 70 minutes with the game closed
.venv/bin/python $P report runs/s33
```
