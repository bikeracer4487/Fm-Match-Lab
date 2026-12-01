# Study 31: one player's condition and sharpness

**Question.** What does it cost when one starter is below 100% condition or match sharpness, and does that cost
depend on the player's quality, the overall ability of the match or the tactic? Earlier studies (5, 28) only ever
changed all eleven players at once.

**Design.** A random design, as in Study 13b: in every replay each starter of the team gets a random condition
(100% half the time, otherwise 90, 85, 80, 70 or 60), a random sharpness (100% half the time, otherwise 90, 75, 60,
50 or 35) and every attribute moved by −3, 0 or +3 at random. One regression with a constant per saved match gives the
cost of each level for one outfield starter (pooled over positions), for the goalkeeper, per position, and how the
cost changes with the player's attributes. Substitutes start at 100%; the assistant manages substitutions live.
Six runs of 5,000 replays each (about 30,000 in all) on levelled squads, and Part A: 15,000 replays on the user's own
squad, on FM27 27.1.1:

| Run | Matches | Players | Tactic and familiarity |
|---|---|---|---|
| Ability 8, 12, 16 | 8 League Two matches | every player of both sides levelled to 8, 12 or 16 | the saved tactics and familiarity |
| WOLVERINE, Gegenpress, Tiki-Taka | 12 matches (League Two, Championship, cup) | everyone at 12 | that tactic for the team, familiarity held at 80 for both sides |
| Part A | 12 matches (8 League Two, 2 League One, 2 cup) | the real players of both sides, as saved | the saved tactics and familiarity |

Each run passed a pilot first: 99.8% or more of the configurations played, every changed replay differed from the
unchanged one, and the residual noise (0.49-0.53 expected points per replay) gives a standard error of about 0.008
per level and run.

## Results

Cost of ONE outfield starter at that level against 100%, in expected points (xPts) per game, pooled over the six runs
(standard error 0.003); per season = × 46.

| Condition | xPts per game | Per season | | Sharpness | xPts per game | Per season |
|---|---|---|---|---|---|---|
| 90% | −0.037 | −1.7 | | 90% | −0.008 | −0.4 |
| 85% | −0.054 | −2.5 | | 75% | −0.031 | −1.4 |
| 80% | −0.067 | −3.1 | | 60% | −0.055 | −2.5 |
| 70% | −0.100 | −4.6 | | 50% | −0.067 | −3.1 |
| 60% | −0.136 | −6.3 | | 35% | −0.087 | −4.0 |

Every level except sharpness 90% (pooled t −2.7) is clear of noise in every run (|t| 4-20). Actual points fall a little more than
xPts (condition 60%: −0.173 a game), because low condition also costs finishing.

- **Condition costs more than sharpness, level for level.** The curve steepens below 80%: 60% costs twice what 80%
  does. Sharpness at 90% costs almost nothing; at 35% it costs about as much as condition at 75-80%.
- **For scale:** one in-game attribute point on every attribute of one outfield starter is worth +0.032 xPts a game
  (FB, CB, AM and ST 0.032-0.035, DM 0.027, GK 0.006). So 60% condition costs as much as that player being about 4
  attribute points worse; 80% condition or 50% sharpness about 2.
- **Mechanism: mostly defending.** At 60% condition the team concedes +0.19 xG a game and creates −0.09; at 35%
  sharpness +0.10 against and −0.06 for. Tired players lose more at the back than going forward.
- **The assistant hides part of the cost.** Outfield starters at 100% play 93.5 minutes on average; at 60% condition
  82 minutes, because the assistant takes them off sooner. The costs above include that, as in the game. Sharpness
  barely changes minutes (91-93).

### Your own squad (Part A)

The same design on the user's real squad and its real opponents (15,000 replays, residual noise 0.54, standard error
0.005 per level). With every starter at 100% the team scored 1.94 expected points a game.

| Level | Part A, xPts per game | Six levelled runs | | Level | Part A | Six levelled runs |
|---|---|---|---|---|---|---|
| Condition 90% | −0.033 (−6.9) | −0.037 | | Sharpness 90% | −0.007 (−1.5) | −0.008 |
| Condition 85% | −0.055 (−11.4) | −0.054 | | Sharpness 75% | −0.034 (−7.1) | −0.031 |
| Condition 80% | −0.078 (−16.3) | −0.067 | | Sharpness 60% | −0.055 (−11.6) | −0.055 |
| Condition 70% | −0.113 (−23.8) | −0.100 | | Sharpness 50% | −0.075 (−15.4) | −0.067 |
| Condition 60% | −0.153 (−31.9) | −0.136 | | Sharpness 35% | −0.097 (−20.2) | −0.087 |

- **The same curve.** Sharpness costs are the same as on the levelled squads (p 0.47). Condition costs 10-15% more at
  70-80% and 60% (p 0.007), but one attribute point is also worth more on this squad (0.034 a game against 0.032), so
  in attribute points the cost is the same: 60% condition costs as much as the player being 4.5 points worse (4.3
  levelled), 80% 2.3 (2.1), sharpness 35% 2.8 (2.7).
- **The cost in attribute points (E) is the most stable number of the study.** Over all seven runs, at ability 8, 12
  and 16, under three tactics and on the real squad: condition 90% 1.1, 85% 1.7, 80% 2.1, 70% 3.2, 60% 4.3; sharpness
  90% 0.2, 75% 1.0, 60% 1.7, 50% 2.1, 35% 2.7 points (standard error 0.05-0.17). Per position too: DM differed from
  the pooled curve (cheaper at condition 60% and sharpness 35%, t +3.0 and +3.4), but its attribute value is lower by
  about the same proportion.
- **Better-than-the-rest players lose more,** as on the levelled squads: −0.006 to −0.007 xPts per attribute point at
  condition 60-70%, −0.004 to −0.005 at sharpness 60% and below (all ten together p 0.001), about 40% of what
  multiplying the rating by a factor predicts for this squad.
- **Goalkeeper:** condition 60% −0.050 xPts (t −3.2) and +0.19 goals against (t 5.1); sharpness 75% and below +0.12 to
  +0.16 goals against (t 3.3 to 4.2) with no more xG against, as before.
- **Minutes:** 93.8 at 100%, 87.7 at 80% condition, 82.7 at 60%; sharpness 91-94.

### Does the cost depend on ability? No

| Condition 60% / 80% | Sharpness 75% / 50% | Run |
|---|---|---|
| −0.162 / −0.075 | −0.049 / −0.064 | everyone at 8 |
| −0.137 / −0.057 | −0.030 / −0.075 | everyone at 12 |
| −0.133 / −0.062 | −0.019 / −0.052 | everyone at 16 |

Testing all ten levels together, the three ability levels do not differ (p 0.11; condition alone p 0.20, sharpness
alone p 0.17). If anything the weakest match pays slightly more at 60% condition. The cost in points is the same in a
weak match as in a strong one.

### Does a better player lose more? Yes, within a match

Within each run, a starter whose attributes are higher than his team-mates' and opponents' loses more when tired or
unsharp. Pooled over all seven runs (Part A included), the extra cost per attribute point is −0.0074 xPts at condition
60% (t −5.8), −0.0078 at 70% (t −6.1), −0.002 at 80% (t −1.8), and −0.004 to −0.007 at sharpness 75% and below (t −3.2
to −5.5); nothing at condition 85-90% or sharpness 90%. Six of the seven runs show it on their own (p 0.012 to 0.001),
and the runs agree with each other.

That is about half of what multiplying the player's rating by a fixed factor predicts (cost ÷ (attribute level − 1),
the zero of a straight-line rating: −0.012 at condition 60% on the level-12 runs, −0.017 on the user's squad; measured
65% and 40% of that). Taken together with the ability result: what matters is a player's quality **relative to the
others on the pitch**, not his absolute ability. Raising every player in the match leaves the cost unchanged; making
one player better than the rest makes his tiredness cost somewhat more, but not in full proportion.

### Does the cost depend on the tactic? Condition no; sharpness only for the user's own tactic

Same 12 matches, every player at 12, familiarity held at 80 for both sides; only the team's tactic differs.

| Level | WOLVERINE | Gegenpress | Tiki-Taka |
|---|---|---|---|
| Condition 80% | −0.077 | −0.067 | −0.064 |
| Condition 60% | −0.126 | −0.124 | −0.136 |
| Sharpness 90% | −0.031 | −0.005 | −0.009 |
| Sharpness 75% | −0.051 | −0.025 | −0.017 |
| Sharpness 60% | −0.070 | −0.057 | −0.042 |
| Sharpness 50% | −0.081 | −0.064 | −0.063 |

- **Condition costs the same under all three tactics** (all five levels together, p 0.81).
- **The two presets pay the same for low sharpness** (p 0.69). The user's tactic (WOLVERINE) pays about 0.02-0.03 a
  game more at sharpness 60-90%: against Tiki-Taka p 0.008 (t −2.1 to −3.0 per level), against Gegenpress p 0.07.
  At 50% and 35% the three agree. A demanding tactic seems to need its players sharp; the extra is at most about
  1.5 points a season per player, and one tactic is not enough to say which feature of it causes this.
- **With everyone fit**, the team scored 1.84 expected points a game with WOLVERINE, 1.76 with Gegenpress and 1.64
  with Tiki-Taka (240 replays each; this study is not built to compare tactics).

### Positions and goalkeepers

- **No position has its own curve.** One position per ability run differed from the pooled curve at |t| ≥ 3, and a
  different one each time (CB at condition 60% at ability 8, FB at 12, FB on sharpness at 16); none did in the three
  tactic runs. With 60 position tests per run, that is about what chance gives.
- **Goalkeeper:** low condition costs points (60%: −0.062 xPts, t −6.1). Low sharpness lets in real goals without
  more xG against: +0.13 to +0.22 goals a game at 75% and below (t 4.5 to 7.5), i.e. worse shot-stopping. xPts cannot
  see that cost; in real goals it is about as large as an outfield player's at the same level.

### One player against the whole squad

Part B of the same study changed the whole squad at once on the 8 League Two matches (30 seeds, against the saved
levels, which average about 96.5%). Divided by eleven, it gives −0.035 actual points a game per player at condition 90%,
−0.108 at 80%, −0.045 at sharpness 75% and −0.111 at 50%. One player at a time (actual points, pooled): −0.055, −0.080,
−0.036 and −0.092. Within the noise and the different baselines, the whole squad's cost is about the sum of the
players' costs, perhaps slightly more at the lowest levels.

## Caveats

- **Levelled squads.** Six runs level every player to 8, 12 or 16; Part A repeats the design on the real squad and
  gives the same curve in attribute points. Stamina and Natural Fitness were moved only with all other attributes,
  so whether a high-Stamina player loses less at the same starting condition is not answered.
- **Sixty and below.** Condition below 60% and sharpness below 35% were not tested.
- **Tiki-Taka was run twice.** The first run picked up 4 later matches (16 instead of 12); it was rerun on the same
  12 matches as the other tactics, and this page uses the rerun (the first run's costs agree within noise).
- **Many tests.** Each run reports 60 position terms and 10 interaction terms; rely on the pooled curve and the
  pooled interaction, not on single |t| ≈ 2-3 cells.

## Reproduce

```sh
P=port/validation/study31_player_condition.py
.venv/bin/python $P build runs/s31-12 --team "Your Club" --exclude Friendly --level 12 --configs 5000 --pilot 2000
.venv/bin/python $P pilot runs/s31-12 --workers 6     # must print PILOT PASS
.venv/bin/python $P run runs/s31-12 --workers 6
.venv/bin/python $P report runs/s31-12
# tactic arms: add --tactic preset:Gegenpress (or a .fmf path) --familiarity 80
# Part A (real squad): leave out --level; 15,000 configurations took 1 h 40 min
```

About 55 minutes per run with 6 workers and the game closed; roughly twice that while playing FM27.
