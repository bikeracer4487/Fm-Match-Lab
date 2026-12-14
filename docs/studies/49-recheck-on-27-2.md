# Study 49: does FM27 27.2 change what the lineup app relies on?

**Status:** done, 14 December 2026, FM27 27.2.0. Seven earlier studies replayed: 95,524 replays, each set beside the
earlier results of the same configurations.

**Question.** The lineup app's fitness, injury, attribute and role numbers were measured on FM27 27.1.1 (Studies 31,
34, 36, 39, 40, 42 and 43). The game is now 27.2.0. Does any of them change by enough to matter? The aim was to see a
change of a quarter in each.

**In short:**
- **Nothing the app uses moved by a quarter.** Condition, sharpness and jadedness cost the same in attribute points,
  a match takes the same condition off, the kick-off drop in a jaded player's sharpness is the same rule, attribute
  values by slot agree as well as two runs of one engine would, and the role share stays near zero.
- **One thing did change: injuries in a match are about a fifth more frequent** (44.8 to 53.6 injured starters in
  1,000 a match on the same configurations, 1.19 times, SE 0.02). The extra is among strikers (1.66 times),
  goalkeepers (2.7 to 10.0 in 1,000) and attacking midfielders (1.24 times). How the risk grows with low condition,
  low sharpness, jadedness and Injury Proneness is unchanged, so the app's condition floors stand.
- **A player's quality is worth about 8% more expected points on 27.2** (1.08 times, SE 0.03, t 2.8): one point on
  every attribute of one outfield starter is 0.0372 expected points a game against 0.0346. Costs measured in
  expected points rise with it; in attribute points, the unit the app uses, they do not.
- **Study 44 was not rerun.** It needs a rerun only if something it rests on moved, and nothing did.

## Design

Each earlier study kept its configurations (saved matches, scenario files, seeds) in its run folder. A subset of
each was played again on the installed 27.2.0 host. The study's own report was then run twice: on the new results,
and on the earlier 27.1.1 results of exactly the same configurations. The two columns differ only in the engine.
`port/validation/study49_recheck.py` (`setup`, `run`, `report`, `compare`, `curves`).

| Rerun | From | Configurations replayed | What it carries |
|---|---|---|---|
| condition | Study 43 | 12,000 (11,980 finished) | one starter's condition at kick-off, and Stamina |
| sharpness | Study 31, Part A | 12,240 (12,214) | condition, sharpness and attributes of every starter |
| jadedness | Study 34, Part 2 | 12,400 (12,383) | jadedness, sharpness, condition and slot ratings |
| loss | Study 36 | 3,000 (2,994) | condition lost in a match |
| injuries | Study 39 | 20,000 (19,988) | injuries by condition, sharpness, jadedness and Injury Proneness |
| values | Study 40 | 20,000 (19,984) | attribute values by slot |
| roles | Study 42 | 16,000 (15,981) | the role share |

Study 34's Part 1 (the sharpness the engine takes off a jaded player at kick-off) needs no replays and was read again
in full: 453 readings.

**Reading the differences.** A saved match replayed on another engine version is a different match from the first
touch, so the two columns are as independent as two runs on other seeds (the correlation between them is no more
than the saved matches' own strengths give). Each difference's SE is the two SEs combined. With about 60 differences
in this study, three at 2 SE are expected by chance.

**Attribute points.** The sharpness and jadedness reruns move every starter's attributes too, so each measures the
value of an attribute point on its own engine, and their costs are divided by it. The condition rerun (Study 43's
design) does not; its costs are divided by Study 43's 0.0338 on 27.1.1 and by 0.0338 × 1.077 on 27.2.

## Results

### The value of an attribute point

One point on every attribute of one outfield starter, in expected points a game:

| Rerun | 27.1.1 (SE) | 27.2 (SE) | Ratio (SE) |
|---|---|---|---|
| sharpness (Study 31's configurations) | 0.0346 (0.0009) | 0.0373 (0.0009) | 1.081 (0.038) |
| jadedness (Study 34's) | 0.0346 (0.0009) | 0.0371 (0.0010) | 1.073 (0.041) |
| together | | | 1.077 (0.028), t 2.8 |

The other reruns lean the same way with wider errors: one Stamina level +0.0048 to +0.0051 (Study 43's), the app's
position score +0.0059 to +0.0063 a point (Study 42's), the sum of Study 40's slot values +8.65 to +9.49 a season
(SE of the difference 1.37). The user's club, the favourite, also takes slightly more with nothing changed: 1.94 to
2.00 and 1.99 to 2.04 expected points a game in the two reruns.

So quality counts for a little more on 27.2. A season: one attribute point on one starter is 1.71 points on 27.2
against 1.59. This changes nothing in the app's choices, which compare players in attribute points.

### Condition at kick-off (Studies 31 and 43)

Cost of one outfield starter at that condition, in attribute points of each engine, the three reruns that carry it
weighted together:

| Condition | App now | Published (Study 31; Study 43) | Same configurations, 27.1.1 | 27.2 | Difference (SE) |
|---|---|---|---|---|---|
| 90% | 1.1 | 1.1; 1.1 | 1.02 | 1.10 | +0.08 (0.12) |
| 85% | 1.7 | 1.7; — | 1.49 | 1.48 | −0.02 (0.15) |
| 80% | 2.1 | 2.1; 2.4 | 2.20 | 2.10 | −0.10 (0.12) |
| 70% | 3.2 | 3.2; 3.4 | 3.17 | 3.16 | 0.00 (0.13) |
| 60% | 4.3 | 4.3; 4.6 | 4.22 | 4.28 | +0.06 (0.14) |

No change. A change of a quarter would be 0.3 to 1.1 attribute points; the largest seen is 0.10.

In expected points the cost is larger on 27.2 by about the 8% above: a starter at 60% costs −0.157 a game against
−0.144 (difference −0.013, SE 0.004, t −3.1; three reruns), and at 70% −0.117 against −0.109 (t −1.9). A season at
60% in every match: 7.2 points against 6.6.

**Stamina and low condition** (Study 43's design). The cost of low condition grows a little with Stamina on both
engines: −0.0003 expected points a game for each Stamina level and each 10 points below 100% on 27.1.1 (SE 0.0003)
and −0.0008 on 27.2 (SE 0.0003, t −3.1); the difference is −0.0005 (SE 0.0004). Study 43 published −0.0005 (t −2.3).
On 27.2 that is 0.02 attribute points a level for each 10 points: a player with five more Stamina levels costs 0.4
more at 60%. The assistant leaves him on longer (84.0 minutes at 70% with five levels more, 81.6 with five fewer). There is
still no discount for high Stamina. One Stamina level is worth +0.0051 a game (SE 0.0005), as before (+0.0048).

### Sharpness (Studies 31 and 34)

| Sharpness | App now | Published (Study 31) | Same configurations, 27.1.1 | 27.2 | Difference (SE) |
|---|---|---|---|---|---|
| 90% | 0.2 | 0.2 | 0.23 | 0.38 | +0.16 (0.14) |
| 75% | 1.0 | 1.0 | 1.06 | 0.89 | −0.17 (0.15) |
| 60% | 1.7 | 1.7 | 1.49 | 1.50 | +0.01 (0.15) |
| 50% | 2.1 | 2.1 | 1.82 | 1.85 | +0.03 (0.15) |
| 35% | 2.7 | 2.7 | 2.37 | 2.05 | −0.32 (0.15) |

No change at 90% to 50%. At 35% the cost is 0.32 lower on 27.2 (t −2.0): Study 31's configurations give 2.81 to
2.27 and Study 34's 2.00 to 1.88. One difference of 2 SE among this many is what chance gives, so this is a lead and
no more.

### Jadedness (Studies 32 and 34)

**The kick-off drop** (read from the engine's preparation, no replays, 453 readings):

| | Published (27.1.1) | 27.2 |
|---|---|---|
| Sharpness points taken off for each 20 jadedness | 1.00 | 0.999 |
| Above a jadedness of | 383 | 386 |
| Left over (residual SD, points) | 0.78 | 0.81 |
| Floor | 50%, and a jaded player below it is lifted to it | the same |
| Drop at a jadedness of 300 | none | none |

The same rule. The drop is still a number of points, the same at every stored sharpness.

**In play** (one outfield starter's jadedness against 0, attribute points; SE of each difference 0.21):

| Jadedness | 400 | 500 | 600 | 700 | 850 | 1,000 |
|---|---|---|---|---|---|---|
| 27.1.1, same configurations | 0.03 | 0.13 | 0.44 | 0.63 | 0.79 | 0.80 |
| 27.2 | −0.03 | −0.05 | 0.45 | 0.66 | 0.66 | 0.85 |

No change: nothing up to 500, then a cost that follows the lost sharpness. These are the rerun's configurations
(Study 34's second run, where the starter's sharpness and condition are random too), so they sit below the figures
Study 34 published for a starter at 100% sharpness (0.79 at 600, 1.01 at 1,000).

The same rerun carries slot ratings (one starter at 18, 15, 13, 10, 8 or 5): no difference above 1.7 SE, in line
with Study 47, which ran both engine settings side by side.

### Condition lost in a match (Study 36)

**The reading was checked first.** The host's log of in-match condition needed a new offset on 27.2 (found when the
build was mapped). With it, the newest saved match replays to its saved score on its own seed, and its players read
96% to 100% at kick-off and 65% to 71% at full time for outfield players who played the whole match, with
substitutes and players taken off in between. That is the pattern Study 36 checked against the game on 27.1.1. It
was **not** set beside the game's own figures on 27.2: that needs the condition the game shows for those players
after that match.

| | Published (27.1.1) | Same configurations, 27.1.1 | 27.2 | Difference (SE) |
|---|---|---|---|---|
| Average outfield starter at 100%, whole match, points | 29.7 | 29.66 | 30.11 | +0.45 |
| Stored after the match (6 points more) | 23.7 | 23.7 | 24.1 | |
| One Stamina level | −0.60 | −0.61 | −0.62 | −0.01 (0.01) |
| One Work Rate level | +0.24 | +0.25 | +0.25 | +0.01 (0.01) |
| One Natural Fitness level | +0.01 | +0.02 | +0.01 | −0.01 (0.01) |
| Kick-off at 90%, 80%, 70% (against 100%) | −0.76, −1.40, −2.02 | −0.88, −1.63, −2.27 | −0.86, −1.64, −2.39 | +0.02, −0.01, −0.13 (0.09 to 0.11) |
| Centre back, points | | 28.13 | 28.66 | +0.53 (0.17) |
| Striker | | 26.71 | 27.28 | +0.57 (0.18) |
| Right back | | 32.13 | 32.57 | +0.44 (0.20) |
| Goalkeeper | | 11.89 | 11.72 | −0.17 (0.18) |
| The other seven slots | | 29.2 to 34.0 | 29.1 to 33.9 | −0.10 to +0.28 (0.19 to 0.28) |

A whole match takes 1.5% more condition on 27.2, most of it at centre back and striker (half a point each, t 3).
Their loads against the outfield average go from 0.94 and 0.90 to 0.95 and 0.91. The loss is still a number of
points, not a share: a starter at 70% loses 2.4 fewer than one at 100%.

### Injuries (Study 39)

19,988 replays on each engine, 219,868 starters of the tested team; condition 50% to 100%, sharpness 35% to 100%,
jadedness 0 to 1,000 and Injury Proneness 1 to 20 drawn for every starter.

**More injuries.** 9,857 starters were injured on 27.1.1 and 11,776 on 27.2: 44.8 and 53.6 in 1,000 a match,
1.19 times (SE 0.02). In the range the app allows, 75% to 100% condition: 9.8 and 11.2, 1.14 times (SE 0.05).

| Condition at kick-off | 27.1.1: injured in 1,000 (SE) | 27.2 (SE) | 27.2 ÷ 27.1.1 (SE) | Ratio to 95-100%: published, 27.1.1, 27.2 (SE) |
|---|---|---|---|---|
| 95-100% | 8.3 (0.6) | 11.0 (0.7) | 1.33 (0.12) | 1, 1, 1 |
| 90-94% | 9.1 (0.6) | 10.7 (0.7) | 1.18 (0.11) | —, 1.10, 0.98 (0.09) |
| 85-89% | 10.2 (0.7) | 10.5 (0.7) | 1.02 (0.10) | 1.13, 1.24, 0.96 (0.09) |
| 80-84% | 10.2 (0.7) | 11.7 (0.7) | 1.15 (0.11) | —, 1.23, 1.07 (0.09) |
| 75-79% | 11.6 (0.7) | 12.3 (0.8) | 1.06 (0.09) | 1.32, 1.41, 1.12 (0.10) |
| 70-74% | 14.2 (0.8) | 15.0 (0.8) | 1.05 (0.08) | 1.49, 1.72, 1.37 (0.11) |
| 65-69% | 21.5 (1.0) | 30.0 (1.2) | 1.40 (0.08) | 2.68, 2.60, 2.74 (0.19) |
| 60-64% | 53.8 (1.6) | 62.9 (1.7) | 1.17 (0.05) | 6.0, 6.5, 5.7 (0.37) |
| 55-59% | 111.1 (2.3) | 134.6 (2.5) | 1.21 (0.03) | —, 13.5, 12.3 (0.76) |
| 50-54% | 206.9 (3.1) | 247.0 (3.4) | 1.19 (0.02) | 24.0, 25.1, 22.5 (1.4) |

- **The shape holds.** The risk is nearly flat down to 75% and climbs fast below 70%. On 27.2 it is flatter still
  above 75% (the ratio at 75-79% is 1.12, against 1.32 published) and the step at 65-69% is as large (2.7 times).
- **The step below 70% is sharper.** From 70-74% to 65-69% the risk doubles on 27.2 (15.0 to 30.0); it was 1.5 times
  (14.2 to 21.5).

**Who is hurt more:**

| Group | 27.1.1: injured in 1,000 (SE) | 27.2 (SE) | Ratio (SE) |
|---|---|---|---|
| Striker | 29.7 (1.0) | 49.5 (1.2) | 1.66 (0.07) |
| Attacking midfielder | 73.2 (1.2) | 90.5 (1.4) | 1.24 (0.03) |
| Defensive and central midfielder | 45.5 (1.1) | 49.2 (1.1) | 1.08 (0.04) |
| Centre back | 18.3 (0.7) | 19.6 (0.7) | 1.07 (0.06) |
| Full back | 69.8 (1.3) | 72.7 (1.3) | 1.04 (0.03) |
| Goalkeeper | 2.7 (0.4) | 10.0 (0.7) | 3.75 (0.58) |

**What drives the risk is unchanged** (ratio for one step; the fit over every condition, 50% to 100%):

| Step | Same configurations, 27.1.1 | 27.2 | Difference in the log rate (SE) |
|---|---|---|---|
| 10 points less condition | 2.756 | 2.787 | +0.011 (0.015) |
| 10 points less sharpness | 1.094 | 1.090 | −0.004 (0.007) |
| 100 more jadedness | 1.015 | 1.015 | 0.000 (0.004) |
| One point more Injury Proneness | 1.031 | 1.031 | +0.001 (0.002) |
| One year older | 0.991 | 0.987 | −0.004 (0.006) |

In the app's range, 75% to 100% condition:

| Step | Published | Same configurations, 27.1.1 (SE) | 27.2 (SE) |
|---|---|---|---|
| 10 points less condition | 1.16 | 1.19 (0.05) | 1.09 (0.04) |
| 10 points less sharpness | 1.01 | 1.01 (0.02) | 1.03 (0.02) |
| 100 more jadedness | 1.013 | 1.016 (0.008) | 1.024 (0.008) |
| One point more Injury Proneness | 1.046 | 1.049 (0.006) | 1.047 (0.005) |

Condition counts for a little less above 75% on 27.2 (1.09 against 1.19, 1.7 SE apart) and the rest are the same.

Injury Proneness 16-20 against 1-5: 1.54 times on 27.1.1, 1.55 on 27.2. Jadedness 800-1,000 against none: 1.13 and
1.16. A tired and injury-prone starter against the product of the two risks: 0.80 and 0.85. Every injury still ends
the player's match (2 of 11,776 could not be placed).

A season of 46 matches for one fresh starter: 0.49 injuries in a match on 27.2 against 0.38.

### Attribute values by slot (Study 40)

19,984 replays on each engine, every attribute of every starter −4, 0 or +4.

| | Outfield, 392 values (49 attributes, 8 slot groups) | Team values, 49 attributes |
|---|---|---|
| Correlation between the engines | 0.47 | 0.93 |
| Expected with no change at all, from the SEs | 0.50 | 0.93 |
| Chi-squared of the differences | 424.6 on 392 | 46.7 on 49 |
| Moved by 2 SE or more | 19 (17.8 expected by chance) | 0 (2.2) |
| Moved by 3 SE or more | 2 (1.1) | 0 |

The two engines agree as closely as two runs of one engine would. The correlation of 0.47 is low only because a
single slot's value has an SE as large as most of the values.

**The 19 values that moved by 2 SE or more** (expected points a season for one level in one player; first the two
above 3 SE):

| Slot group, attribute | 27.1.1 | 27.2 | Difference (SE) | t |
|---|---|---|---|---|
| Wide attacker, Flair | +0.107 | −0.064 | −0.170 (0.044) | −3.9 |
| Centre back, Aggression | −0.038 | +0.106 | +0.144 (0.043) | +3.4 |
| Defensive midfielder, Natural Fitness | −0.124 | +0.125 | +0.248 (0.094) | +2.6 |
| Defensive midfielder, Acceleration | +0.327 | +0.080 | −0.247 (0.094) | −2.6 |
| Wide attacker, Passing | −0.037 | +0.070 | +0.107 (0.043) | +2.5 |
| Central midfielder, Long Shots | −0.065 | +0.075 | +0.139 (0.056) | +2.5 |
| Wide attacker, Composure | +0.092 | −0.015 | −0.107 (0.043) | −2.5 |
| Wide attacker, Finishing | +0.047 | −0.059 | −0.106 (0.043) | −2.5 |
| Striker, Jumping Reach | +0.294 | +0.176 | −0.117 (0.048) | −2.4 |
| Attacking midfielder centre, Jumping Reach | +0.118 | −0.110 | −0.228 (0.094) | −2.4 |
| Full back, Balance | +0.104 | +0.005 | −0.099 (0.043) | −2.3 |
| Defensive midfielder, Consistency | −0.171 | +0.045 | +0.216 (0.094) | +2.3 |
| Attacking midfielder centre, Leadership | −0.094 | +0.122 | +0.216 (0.094) | +2.3 |
| Defensive midfielder (central midfield out of possession), Stamina | −0.125 | +0.086 | +0.211 (0.093) | +2.3 |
| Centre back, Tackling | −0.034 | +0.061 | +0.096 (0.043) | +2.2 |
| Defensive midfielder, Teamwork | −0.128 | +0.080 | +0.208 (0.094) | +2.2 |
| Attacking midfielder centre, Penalty Taking | −0.046 | +0.154 | +0.200 (0.094) | +2.1 |
| Centre back, Leadership | +0.080 | −0.009 | −0.088 (0.043) | −2.1 |
| Striker, Heading | −0.022 | +0.077 | +0.098 (0.048) | +2.0 |

Nineteen is what chance gives among 392 (17.8). A difference of 3.9 SE somewhere among 392 has about a 4% chance, so
wide attackers' Flair is the one figure worth a second look: Study 40 published it at +0.11 a season (t 3.4), and on
27.2 it is −0.06.

**The app's own cells** (Study 40's multipliers the app took: a group's value over the team's):

| Cell | App now | 27.1.1, same configurations | 27.2 (SE) |
|---|---|---|---|
| Wide attackers, Stamina | 1.5 | 1.37 | 0.93 (0.30) |
| Centre back, Stamina | 0.5 | 0.49 | 0.60 (0.29) |
| Defensive and central midfield, Jumping Reach | 0.3 | 0.09 | 0.24 (0.28) |
| Defensive and central midfield, Acceleration | 1.1 | 1.03 | 0.80 (0.19) |

Three hold. Wide attackers' Stamina is lower on 27.2: +0.184 a season to +0.100 (difference −0.084, SE 0.043,
t −2.0), and against the published +0.199 (SE 0.021) it is 2.7 SE down. Among the 40 cells of the five attributes
the app adjusts, 4 moved by 2 SE or more, against 2 expected.

Goalkeepers: no value moved by 2 SE in expected points (60 values).

### The role share (Study 42)

15,981 replays on each engine; the app's position and role scores set against the results.

| Fit | Role share, 27.1.1 (SE) | 27.2 (SE) | Difference (SE) |
|---|---|---|---|
| With each role's own effect taken out (the published fit: 0.06, SE 0.04, on 23,968) | 0.08 (0.05) | 0.02 (0.05) | −0.06 (0.07) |
| With the role change apart | 0.08 (0.06) | 0.05 (0.05) | −0.02 (0.08) |
| Without | 0.18 (0.05) | 0.06 (0.05) | −0.12 (0.07) |

The role share stays small: 0.02 to 0.06 on 27.2, each within 1.3 SE of zero. The position score is worth +0.0063
expected points a game a point (SE 0.0006) against +0.0059.

## What this means for the app

- **Keep every fitness curve.** Condition, sharpness, the jadedness rule, the condition a match takes and Stamina's
  part in it are the same on 27.2.
- **Keep the condition floors.** The risk of injury by condition has the same shape; the base rate is about a fifth
  higher. Where the app quotes rates, the 27.2 rates are the table above.
- **Keep the attribute weights and the role share.** One cell, wide attackers' Stamina at 1.5, is not confirmed on
  27.2 (0.93, SE 0.30).
- **Converting expected points to attribute points on 27.2:** divide by about 0.036, not 0.0338, for figures
  measured on 27.2 without their own attribute-point value. Studies 47 and 48 measured their own.

## Caveats

- **One squad and its saved tactics,** as in the earlier studies; the same saved matches as each study used.
- **The 27.1.1 column is the earlier run's results,** played then on the 27.1.1 engine. The 27.2 column is the
  installed engine on files saved under 27.1.1 and earlier. Both engines play the same input.
- **Subsets.** Each rerun is a third to all of the earlier study's configurations, so the 27.1.1 column differs a
  little from the published figure. The difference between the columns is the result; the published figure is for
  reference.
- **Injuries were not checked against the game,** on either version. The count is the engine's own incident, and
  every one ends the player's match.
- **The condition a match takes** was read with the host's log on 27.2 and not set beside the game's own figures on
  27.2.
- **The attribute point's 8%** comes from two reruns of similar design (t 2.8 together).

## Not measured

- Study 44 (the size of the familiarity cost in play): not rerun.
- Study 32's whole-squad jadedness and Study 31's seven runs on other squads: one run each was replayed.
- The game's own steps after a match (the 6 points added to stored condition, jadedness gained, sharpness gained).
- The length of an injury.
- Condition below 60% and sharpness below 35% for the cost curves.

## Reproduce

```sh
P=port/validation/study49_recheck.py
.venv/bin/python $P setup                 # runs/s49-<name> and runs/s49-<name>-before from the earlier run folders
.venv/bin/python $P run condition         # also sharpness, jadedness, loss, injuries, values, roles; resumable
.venv/bin/python $P report condition      # the study's own report on both folders
.venv/bin/python $P compare condition     # both engines side by side, each difference with its SE
.venv/bin/python $P curves                # condition, sharpness, jadedness and slot ratings in attribute points
.venv/bin/python port/validation/study34_sharpness_drop.py read runs/s49-sharpdrop   # the kick-off drop, no replays
```

The reruns need the earlier studies' run folders (`runs/study43-stamina-condition`, `study31-partA`,
`study34-others-jadedness`, `study36-condition`, `study39-injuries`, `study40-tactic-values`, `study42-role-fit`).
