# Study 50: Finishing for forwards, by level, in goals

**Status:** done, 14 December 2026, FM27 27.2.0. 82,160 replays of Study 40's 19 saved matches.

**Question.** What is one level of Finishing worth, in goals and in real points, for a striker and for a wide
attacking midfielder on the saved tactics, and is a level worth the same from 8 to 20? Two leads from Study 40 are
checked on the way: Strength for wide attacking midfielders and strikers, and Composure for strikers.

**Why goals.** Expected points are worked out from expected goals, and expected goals cannot see how often a shot
goes in. Finishing therefore shows in goals minus expected goals (below "goals minus xG") and in real points only.

**In short:**
- **One level of Finishing in one striker is +0.27 goals a season** beyond his chances (goals minus xG, 38 matches;
  SE 0.04, t 7.7; +0.33 over 46). In real points that is **+0.13 a season** (measured directly 0.128, SE 0.033;
  through goals 0.126, SE 0.017). Study 40 had +0.34 goals (SE 0.06): the two agree.
- **For a wide attacking midfielder it is about half that:** +0.13 goals a season (SE 0.04, t 3.2), +0.06 to +0.07
  real points. Study 40 had +0.16 goals (SE 0.05).
- **For every other outfield starter it is small but not nothing:** +0.04 goals a season (SE 0.016, t 2.3), about
  +0.02 real points. All of it comes from the tactic with a lone striker and an attacking midfielder behind him.
- **Expected points did not move with Finishing** in any group (strikers −0.007 a season a level, SE 0.014; wide
  +0.003, SE 0.016; the rest 0.000, SE 0.006). Shots and xG did not move either: the same chances, more of them
  scored.
- **A straight line from 8 to 20 fits** (strikers: chi-squared 3.0 on 2, p 0.22; wide: 0.4 on 2). The strikers lean
  to more per level at the bottom: +0.45 goals a level from 8 to 12 (SE 0.12) against +0.18 from 12 to 20 (SE 0.06),
  t 1.7. That is a lead, not a finding. The shape of the app's present Finishing curve, with the top band worth five
  times the middle one, does not fit the strikers (chi-squared 9.7 on 2, p 0.008).
- **Strength is confirmed for both groups, in goals:** wide attacking midfielders +0.16 goals minus xG a season a
  level (SE 0.06, t 2.7; Study 40 +0.20, Study 13b +0.19), strikers +0.27 (SE 0.07, t 3.6; new).
- **Composure for strikers is confirmed, weakly:** +0.17 goals minus xG (SE 0.08, t 2.1; Study 40 +0.17). Composure
  also adds chances: +0.08 expected points a season a level (SE 0.03, t 2.6).
- **A lead on tactics:** Finishing seems to be worth most where the shots fall. Beside a strike partner a striker's
  level is +0.30 goals (SE 0.04) and a wide man's +0.07 (SE 0.05); with a lone striker it is +0.15 (SE 0.09) for him
  and +0.21 (SE 0.06) for each wide man. Each difference is under 2 SE; the three together are p 0.02.

## Design

Study 40's saved matches and set-up: the user's club in 19 saved league and cup matches from two saves (11 with two
strikers and two wide attacking midfielders, 8 with a lone striker, two wide attacking midfielders and an attacking
midfielder behind), the squads as saved, every player at 100% condition and sharpness and no jadedness, the saved
tactic, the assistant managing. A match has 1.58 strikers and 2 wide attacking midfielders on average, and 6.42 other
outfield starters.

Each arm sets one attribute to one level for every starter of one group and leaves everything else as saved. Every
arm replays the same matches on the same seeds as the unchanged squad.

| Attribute | Group | Levels | Replays an arm | Saved level (mean, range) |
|---|---|---|---|---|
| Finishing | strikers | 8, 12, 16, 20 | 7,590 | 10.7 (7 to 15) |
| Finishing | wide attacking midfielders | 8, 12, 16, 20 | 3,985 | 9.8 (8 to 13) |
| Finishing | every other outfield starter (control) | 8, 16 | 3,985 | 6.0 (2 to 9) |
| Strength | wide attacking midfielders | 8, 16 | 3,983 | 8.7 (6 to 11) |
| Strength | strikers | 8, 16 | 3,988 | 10.3 (2 to 16) |
| Composure | strikers | 8, 16 | 3,983 | 11.4 (10 to 13) |
| the unchanged squad | | | 3,988 | |

Before the run, the engine's input was read back for every arm on one match: only the arm's attribute for the
group's starters differed from the unchanged squad.

**How the figures are made.** A regression of the measure on the levels moved (the level times the number of
starters in the group, the unchanged squad at its saved levels), with a constant for each saved match. The result is
the change for one level in one player, per match; a season is 38 matches, as in Study 40 (multiply by 1.21 for 46).

**Departures from the specification.** 82,270 replays were planned, not 72,000: the strikers' Finishing arms got 400
seeds a match (7,600 an arm) so that a four-level step has an SE of 0.020 goals minus xG a game for the group (0.024
in goals for). 110 replays (0.13%) did not finish and are left out; they are spread over every arm.

## Results

In the unchanged squad the club scores 2.41 goals a match from 2.36 xG and 22.3 shots, concedes 1.15, and takes 2.11
points.

### 1. One level in one player, a season of 38 matches

| Attribute | Group | Goals minus xG | Goals for | Real points | Expected points | Study 40, goals minus xG |
|---|---|---|---|---|---|---|
| Finishing | strikers | **+0.274 (0.036), t 7.7** | +0.256 (0.042) | +0.128 (0.033), t 3.9 | −0.007 (0.014) | +0.34 (0.06) |
| Finishing | wide attacking midfielders | **+0.125 (0.039), t 3.2** | +0.122 (0.045) | +0.070 (0.035), t 2.0 | +0.003 (0.016) | +0.16 (0.05) |
| Finishing | every other outfield starter | +0.037 (0.016), t 2.3 | +0.045 (0.018) | +0.018 (0.014) | +0.000 (0.006) | −0.03 (0.03) |
| Strength | wide attacking midfielders | **+0.160 (0.059), t 2.7** | +0.129 (0.069) | +0.070 (0.054) | −0.006 (0.023) | +0.20 (0.05) |
| Strength | strikers | **+0.268 (0.074), t 3.6** | +0.339 (0.087), t 3.9 | +0.085 (0.069) | +0.028 (0.030) | not measured apart |
| Composure | strikers | +0.165 (0.079), t 2.1 | +0.285 (0.093), t 3.1 | +0.063 (0.073) | +0.082 (0.032), t 2.6 | +0.17 (0.06) |

SE in brackets. Over a season of 46 matches, goals minus xG: strikers' Finishing +0.33 (0.04), wide +0.15 (0.05), the
rest +0.05 (0.02); Strength wide +0.19 (0.07), strikers +0.32 (0.09); Composure strikers +0.20 (0.10).

In plain terms: a striker with Finishing 16 in place of 10 scores about 1.6 more goals a season from the same
chances, and the club takes about 0.8 more points. The same six levels in a wide attacking midfielder are 0.75 goals
and 0.4 points.

### 2. Real points

Real points are noisy, so the direct figures above have wide errors. Goals give a second route. Over all 82,160
replays, one more goal for at the same xG is worth **0.46 real points** (SE 0.003; the club is a strong favourite in
these matches, and a goal is worth less to a side that usually wins anyway). Using the arms as the only source of
extra goals gives 0.40 (SE 0.07), which agrees.

| Attribute | Group | Real points, direct | Real points, goals minus xG × 0.46 |
|---|---|---|---|
| Finishing | strikers | 0.128 (0.033) | 0.126 (0.017) |
| Finishing | wide attacking midfielders | 0.070 (0.035) | 0.058 (0.018) |
| Finishing | every other outfield starter | 0.018 (0.014) | 0.017 (0.007) |
| Strength | wide attacking midfielders | 0.070 (0.054) | 0.074 (0.027) |
| Strength | strikers | 0.085 (0.069) | 0.124 (0.034); from goals for 0.156 (0.040) |
| Composure | strikers | 0.063 (0.073) | 0.076 (0.036); from goals for 0.131 (0.043) |

A season of 38 matches, one level in one player. The two routes agree for every row.

Study 40 gave Finishing 0.23 real points (SE 0.06) for a striker and 0.22 (SE 0.05) for a wide attacking midfielder.
The striker's figure is 1.5 SE above this study's. The wide figure is 2.5 SE above, and it was also more than its own
goals could carry: 0.16 goals a season cannot be worth 0.22 points. This study's 0.06 to 0.07 is the better figure
for the wide men.

For comparison, Study 40's values for a striker in expected points a season a level: Pace 0.28, Jumping Reach 0.24,
Acceleration 0.20, Stamina 0.14. Finishing at 0.13 sits with Stamina. For a wide attacking midfielder Finishing at
0.06 to 0.07 is below Jumping Reach (0.08), the least of his five listed attributes.

### 3. Is a level worth the same from 8 to 20?

Each arm against the level-8 arm, for the whole group, a game:

| Group | Measure | 8 | 12 | 16 | 20 | SE of each |
|---|---|---|---|---|---|---|
| strikers | goals minus xG | 0 | +0.075 | +0.106 | +0.135 | 0.020 |
| strikers | goals for | 0 | +0.106 | +0.113 | +0.129 | 0.024 |
| strikers | real points | 0 | +0.051 | +0.056 | +0.059 | 0.019 |
| wide attacking midfielders | goals minus xG | 0 | +0.037 | +0.050 | +0.093 | 0.028 |
| wide attacking midfielders | goals for | 0 | +0.015 | +0.042 | +0.091 | 0.033 |
| wide attacking midfielders | real points | 0 | −0.023 | +0.005 | +0.033 | 0.026 |

Each step apart, goals minus xG a season for one level in one player:

| Group | 8 to 12 | 12 to 16 | 16 to 20 | SE of each | Last step less the first |
|---|---|---|---|---|---|
| strikers | +0.44 | +0.23 | +0.18 | 0.12 | −0.26 (0.17), t −1.6 |
| wide attacking midfielders | +0.18 | +0.06 | +0.20 | 0.13 | +0.03 (0.19), t 0.1 |

| Fit to the four arms, goals minus xG | Strikers | Wide attacking midfielders |
|---|---|---|
| a straight line | chi-squared 3.0 on 2 (p 0.22) | 0.4 on 2 |
| the shape of the app's curve (slopes 0.42, 0.17, 0.88 a level in the three bands) | 9.7 on 2 (p 0.008) | 0.4 on 2 |
| two lines, 8 to 12 and 12 to 20 | +0.45 (0.12) then +0.18 (0.06) a level, t 1.7 apart | +0.15 (0.13) then +0.13 (0.07), t 0.1 |

- **A straight line is not rejected** for either group in goals minus xG, the measure that isolates finishing.
- **The strikers lean to a bend,** with the first four levels worth more than the next eight. In goals for the bend
  is clearer (t 3.0) and in real points t 1.9, but part of that is xG: the level-12 arm had 0.03 more xG a game than
  the other three (t 2.7), which Finishing should not cause and which I read as chance.
- **The wide attacking midfielders show no bend.** Taking both groups together, the last step less the first is
  −0.13 (SE 0.12).
- **The app's present curve shape is rejected for the strikers.** It has the 16 to 20 band worth twice the 8 to 12
  band and five times the 12 to 16 band; measured, the top band is worth less than half the bottom one.
- Levels under 8 were not played.

### 4. Expected points, and how the goals come

| Arm against the unchanged squad, a game | Shots | Shots on target | xG for | Goals for | xG against |
|---|---|---|---|---|---|
| Finishing, strikers 8 | −0.05 | −0.13 | −0.013 | −0.068 | −0.011 |
| Finishing, strikers 20 | +0.01 | +0.02 | −0.018 | +0.062 | −0.004 |
| Finishing, wide 8 | +0.05 | +0.03 | +0.002 | −0.028 | −0.006 |
| Finishing, wide 20 | +0.08 | +0.08 | −0.001 | +0.063 | −0.007 |
| Strength, strikers 8 | −0.11 | −0.02 | −0.019 | −0.081 | −0.020 |
| Strength, strikers 16 | +0.16 | −0.01 | +0.022 | +0.039 | −0.020 |
| Composure, strikers 8 | −0.06 | −0.04 | −0.018 | −0.049 | −0.007 |
| Composure, strikers 16 | +0.14 | +0.08 | +0.022 | +0.052 | −0.010 |
| SE (strikers' Finishing; the others) | 0.09; 0.11 | 0.06; 0.07 | 0.016; 0.019 | 0.029; 0.033 | 0.012; 0.013 |

- **Finishing changes how many shots go in and nothing else.** Shots and xG are the same at 8 and at 20; goals rise
  by 0.13 a game for the strikers.
- **Expected points did not move for Finishing**, as expected: no group's line differs from 0 (table 1). One step
  did, the strikers' 8 to 12 (+0.107 a season a level, SE 0.047), and the next two steps undo it. It is the level-12
  arm's xG again.
- **Strength and Composure in a striker also add chances:** about 0.04 xG a game from 8 to 16 each (t 1.6 and 2.3),
  and for Composure +0.08 expected points a season a level (t 2.6). Their effect on goals is larger than their effect
  on xG, so most of it is finishing.

### 5. By tactic (a lead)

| Finishing, goals minus xG a season a level | Two strikers (11 matches) | Lone striker (8 matches) | Difference |
|---|---|---|---|
| strikers | +0.300 (0.039) | +0.147 (0.085) | −0.15 (0.09), t −1.6 |
| wide attacking midfielders | +0.067 (0.051) | +0.209 (0.059) | +0.14 (0.08), t 1.8 |
| every other outfield starter | +0.008 (0.022) | +0.068 (0.022) | +0.06 (0.03), t 1.9 |

In real points the same pattern: strikers +0.148 (0.035) and +0.033 (0.081); wide +0.007 (0.045) and +0.163
(0.056).

- **Finishing looks to be worth most where the shots fall.** With two strikers, they carry it and the wide men add
  little. With a lone striker, each wide man's Finishing is worth as much as the striker's or more, and the others
  (who now include an attacking midfielder behind the striker) add something too.
- **This is a lead.** No one difference reaches 2 SE; the three together give chi-squared 9.6 on 3 (p 0.02). The
  results carry no shots by player, so who takes the shots was not checked directly.
- Strength for the strikers is +0.32 (0.08) with two strikers and −0.01 (0.19) with one; Strength for the wide men is
  +0.17 (0.08) and +0.15 (0.08).

## Caveats

- **One club, two tactics, 19 matches,** and the club is a strong favourite (2.1 points a game). A goal is worth more
  points to a side in closer matches, so the real-points figures would be higher there; the goals figures should
  carry over better.
- **Every starter of a group moves together.** The per-player figure assumes two strikers at 16 are worth twice one
  striker at 16.
- **Paired arms share the unchanged squad's luck.** The tables in section 3 compare arms with each other, which
  avoids it; the lines in section 1 include the unchanged squad as one point of many.
- **Study 40 ran on 27.1.1,** this study on 27.2.0. Study 49 found no change in attribute values between the two.
- **The user's current tactic** (three forwards in striker and attacking-midfield slots, wide midfielders) is not
  among these matches.

## Not measured

- Finishing under 8, and Strength and Composure outside 8 and 16.
- The attacking midfielder behind a lone striker on his own: he is inside "every other outfield starter".
- Which player takes the shots.
- Any other finishing attribute (Long Shots, Heading, Technique) and the goalkeeper.

## Reproduce

```sh
P=port/validation/study50_finishing_levels.py
.venv/bin/python $P build runs/s50      # needs Study 37's run folder for the saved matches and starters
.venv/bin/python $P pilot runs/s50
.venv/bin/python $P run runs/s50 --workers 10
.venv/bin/python $P report runs/s50
```

About 4 hours at 10 workers. The fits of sections 2, 3 (the three shapes), 4 and 5 were run on `runs/s50` from the
report's own functions (`load`, `fit`).
