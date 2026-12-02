# Study 34: a jaded player who is also unsharp

**Status:** done, 1 December 2026, FM27 27.1.1.
- **Part 1:** 453 readings of the engine's preparation, no replays.
- **Part 2:** 17,975 random replays.
- **Design:** the lineup app wrote it (its `2026-12-01-fm27-jadedness-and-sharpness-together-lab-study-design.md`), and
  it replaced the first design of Study 34.

**Question.** At kick-off the engine lowers a jaded player's match sharpness. Is that the whole of what jadedness costs
in a match? And what does it do to a player who is already unsharp?

**In short:**
- **The drop.** At kick-off a jaded player's sharpness falls by 1 point for every 20 jadedness above about 383. The
  number of points is the same at every sharpness, and it stops at 50%.
- **The floor lifts.** A jaded player below 50% is lifted to 50%. Formula: max(50%, sharpness − (jadedness − 383) ÷ 20).
- **Nothing else changes it.** Condition, Natural Fitness, Stamina, age, and starter against substitute each move it
  by under half a point.
- **One jaded starter at 100% sharpness costs** 0.03, 0.12, 0.79, 0.90, 1.11 and 1.01 attribute points at jadedness
  400, 500, 600, 700, 850 and 1,000 (SE about 0.14).
- **The costs add up.** Up to 850 this is Study 32's whole-squad figure divided by eleven. At 1,000 the whole squad
  cost more, probably through its jaded substitutes.
- **Effective sharpness explains it.** Once each starter's lowered sharpness is costed on the sharpness curve, what
  is left over for jadedness is −0.05 to +0.25 attribute points, never beyond |t| 1.7. Pooled over 600-850 it is
  0.20 (SE 0.10).
- **Separate costs get the unsharp player wrong.** Adding a sharpness cost and a jadedness cost overstates a player
  who is both, by 0.73 attribute points (t +5.0): the floor makes the pair cheaper. The two forms differ by up to
  0.65 attribute points at levels a real player reaches.
- **The goalkeeper.** A jaded goalkeeper costs −0.02 to −0.08 expected points, with no clear pattern by level.
- **In-match record.** The engine changes nothing in the player's stored condition, sharpness or jadedness during a
  match (found in Study 36's reading).

## Part 1: the drop

Sharpness points taken off at kick-off: mean over 9-10 players, with the lowest and highest. Every player of both
sides of 4 saved matches was written to each pair of levels, half at 100% condition and half at 70%.

| Saved sharpness | 0 | 300 | 400 | 500 | 600 | 700 | 850 | 1,000 |
|---|---|---|---|---|---|---|---|---|
| 100% | 0 | 0 | 0.6 (0-1.2) | 5.5 (4.8-6.2) | 10.6 (9.8-12.5) | 15.8 (14.5-17.0) | 23.6 (22.5-25.2) | 30.8 (30.0-32.2) |
| 90% | 0 | 0 | 0.7 (0-1.8) | 5.7 (4.8-7.5) | 10.9 (9.2-12.8) | 16.3 (14.2-18.0) | 23.2 (22.0-24.8) | 30.7 (29.2-32.5) |
| 75% | 0 | 0 | 1.1 (0-3.5) | 6.2 (4.2-7.8) | 11.2 (9.2-13.0) | 15.4 (14.5-16.8) | 23.4 (21.8-25.0) | 25.0 (to 50%) |
| 60% | 0 | 0 | 1.3 (0-2.8) | 5.5 (4.2-8.0) | 9.9 (to 50%) | 10.0 | 10.0 | 10.0 |
| 50% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 35% | 0 | 0 | −10 (some lifted) | −15 (lifted to 50%) | −15 | −15 | −15 | −15 |

- **The fit is points, not a share.** Points: 1.00 per 20 jadedness above 383, residual SD 0.78. A share of the
  saved sharpness: residual SD 1.48.
- **Things that do not matter.** Each moves the drop by under half a sharpness point:
  - Natural Fitness above 13: −0.45 points, t −5.6;
  - Stamina: +0.2, t 2.5;
  - condition 70% against 100%: +0.13, t 1.6;
  - substitute against starter: +0.08;
  - age: +0.04.
- **Never touched:** condition and the second sharpness field.

## Part 2: the cost

**Design.** Study 31's random design on the two clubs' own squads, not levelled: 20 saved matches, 19 fixtures.
- **Draws for each starter in every replay:**
  - condition: 100% half the time, otherwise 90-60%;
  - sharpness: 100% half the time, otherwise 90, 75, 60, 50 or 35%, for a jaded starter as for anyone;
  - jadedness: 0 half the time, otherwise 400, 500, 600, 700, 850 or 1,000;
  - the rating for his slot;
  - a cap on his other position ratings;
  - ±3 on every attribute.
- **Everyone else:** the substitutes were rested at 100% and 0 jadedness, and the assistant managed.
- **The pilot passed.** Input check: 0 mismatches. Kick-off check: 55 jaded starters, every one within 3.5 points of
  Part 1's formula.

**Two fits of the same replays,** each with a constant per saved match:
- **separate costs:** a term per sharpness level and per jadedness level, plus their interaction pooled to unsharp
  (75% and below) with jaded (600 and above);
- **effective sharpness:** each starter's kick-off sharpness from Part 1, costed on a curve straight between Study
  31's levels, plus a term per jadedness level for what is left over.

E = cost ÷ 0.0338 (SE 0.0013), the value of one point on every attribute of an outfield starter in this run.

| Jadedness | xPts at 100% sharpness (t) | E (SE) | Study 32 ÷ 11 | Effective sharpness predicts | Left over, E (SE) |
|---|---|---|---|---|---|
| 400 | −0.001 (−0.2) | 0.03 (0.13) | 0.0 | 0.03 (kick-off 99.2%) | 0.06 (0.13) |
| 500 | −0.004 (−1.0) | 0.12 (0.13) | 0.2 | 0.21 (94.2%) | 0.02 (0.13) |
| 600 | −0.027 (−5.6) | 0.79 (0.14) | 0.7 | 0.40 (89.2%) | 0.25 (0.14) |
| 700 | −0.030 (−6.5) | 0.90 (0.14) | 0.9 | 0.64 (84.2%) | 0.19 (0.14) |
| 850 | −0.037 (−7.9) | 1.11 (0.14) | 1.3 | 0.98 (76.7%) | 0.17 (0.14) |
| 1,000 | −0.034 (−7.3) | 1.01 (0.14) | 1.8 | 1.21 (69.2%) | −0.05 (0.14) |

- **The interaction in the separate form is +0.025 xPts (t +5.0) per outfield starter,** that is −0.73 attribute
  points. A jaded, unsharp player costs less than the two added together, because the floor stops his sharpness at
  50%.
- **The sharpness curve at effective sharpness agrees with Study 31's:** 90%: 0.37, 75%: 1.06, 60%: 1.45,
  50%: 1.90, 35%: 2.55 attribute points.
- **Nothing below 35% can be measured here.** The floor lifts every jaded player to 50%, so effective sharpness never
  goes below 35%.
- **The same run repeats earlier results.**
  - **Condition** (90% −0.036 xPts, 60% −0.130) and **sharpness** repeat Study 31 on real squads.
  - **The slot rating on real squads** (10: −0.029, 5: −0.028) is 0.85 attribute points, as in Studies 33 and 35.
  - **Capping a real player's other position ratings costs almost nothing** (at most −0.006, t −1.6). His ratings
    there are mostly low already: the caps lowered them by only 0.1-1.5 points on average.

## Caveats

- **The host had to change.** Its readback had stopped any replay in which a jaded player's sharpness was written.
  It now logs that sharpness after the engine's preparation and accepts the change, and the pilot checks the logged
  value against Part 1's formula. See the findings file.
- **Jadedness is written, not earned.**
- **The substitutes were rested.** A tired bench is only in Study 32.
- **Two saves,** lower leagues and one Championship club.

## Reproduce

```sh
P=port/validation/study34_sharpness_drop.py
.venv/bin/python $P read runs/s34p1 --matches 3 4 8 13 && .venv/bin/python $P report runs/s34p1
S=port/validation/study31_player_condition.py
.venv/bin/python $S build runs/s34 --team "Your Club" --team "Other Club" --exclude Friendly --positions --others --jadedness --configs 18000 --pilot 2000 --seed 34
.venv/bin/python $S pilot runs/s34 --workers 6 --kickoff-fit runs/s34p1    # must print PILOT PASS
.venv/bin/python $S run runs/s34 --workers 6 && .venv/bin/python $S report runs/s34
.venv/bin/python $P analyse runs/s34 --fit runs/s34p1
```
