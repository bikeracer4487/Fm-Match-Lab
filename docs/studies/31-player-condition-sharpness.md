# Study 31: one player's condition and sharpness

**Question.** What does it cost when one starter is below 100% condition or match sharpness, and does that cost
depend on the player's quality, the overall ability of the match or the tactic? Earlier studies (5, 28) only ever
changed all eleven players at once.

**Design.** A random design, as in Study 13b: in every replay each starter of the team gets a random condition
(100% half the time, otherwise 90, 85, 80, 70 or 60), a random sharpness (100% half the time, otherwise 90, 75, 60,
50 or 35) and every attribute moved by −3, 0 or +3 at random. One regression with a constant per saved match gives the
cost of each level for one outfield starter (pooled over positions), for the goalkeeper, per position, and how the
cost changes with the player's attributes. Substitutes start at 100%; the assistant manages substitutions live.
Six runs of 5,000 replays each (about 30,000 in all) on FM27 27.1.1:

| Run | Matches | Players | Tactic and familiarity |
|---|---|---|---|
| Ability 8, 12, 16 | 8 League Two matches | every player of both sides levelled to 8, 12 or 16 | the saved tactics and familiarity |
| WOLVERINE, Gegenpress, Tiki-Taka | 12 matches (League Two, Championship, cup); Tiki-Taka 16 (4 later matches added) | everyone at 12 | that tactic for the team, familiarity held at 80 for both sides |

Each run passed a pilot first: 99.8% or more of the configurations played, every changed replay differed from the
unchanged one, and the residual noise (0.49-0.53 expected points per replay) gives a standard error of about 0.008
per level and run.

## Results

Cost of ONE outfield starter at that level against 100%, in expected points (xPts) per game, pooled over the six runs
(standard error 0.003); per season = × 46.

| Condition | xPts per game | Per season | | Sharpness | xPts per game | Per season |
|---|---|---|---|---|---|---|
| 90% | −0.036 | −1.7 | | 90% | −0.011 | −0.5 |
| 85% | −0.053 | −2.4 | | 75% | −0.033 | −1.5 |
| 80% | −0.071 | −3.3 | | 60% | −0.054 | −2.5 |
| 70% | −0.100 | −4.6 | | 50% | −0.066 | −3.0 |
| 60% | −0.138 | −6.3 | | 35% | −0.088 | −4.0 |

Every level except sharpness 90% is clear of noise in every run (|t| 4-20). Actual points fall a little more than
xPts (condition 60%: −0.178 a game), because low condition also costs finishing.

- **Condition costs more than sharpness, level for level.** The curve steepens below 80%: 60% costs twice what 80%
  does. Sharpness at 90% costs almost nothing; at 35% it costs about as much as condition at 75-80%.
- **For scale:** one in-game attribute point on every attribute of one outfield starter is worth +0.033 xPts a game
  (FB, CB, AM and ST 0.033-0.036, DM 0.026, GK 0.008). So 60% condition costs as much as that player being about 4
  attribute points worse; 80% condition or 50% sharpness about 2.
- **Mechanism: mostly defending.** At 60% condition the team concedes +0.19 xG a game and creates −0.09; at 35%
  sharpness +0.11 against and −0.06 for. Tired players lose more at the back than going forward.
- **The assistant hides part of the cost.** Outfield starters at 100% play 93.5 minutes on average; at 60% condition
  82 minutes, because the assistant takes them off sooner. The costs above include that, as in the game. Sharpness
  barely changes minutes (91-93).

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
unsharp. Pooled over the six runs, the extra cost per attribute point is −0.008 xPts at condition 60% (t −5.3),
−0.007 at 70% (t −4.2), −0.004 at 80% (t −2.4), and −0.004 to −0.009 at sharpness 75% and below (t −2.7 to −5.5);
nothing at 85-90%. Four of the six runs show it on their own (p 0.002 to < 0.001), and the runs agree with each
other.

That is close to what a factor multiplying the player's value predicts (cost ÷ attribute level: −0.012 at condition
60%, −0.007 at sharpness 35%): about 70% of the predicted amount for condition and all of it for sharpness. Taken
together with the ability result: what matters is a player's quality **relative to the others on the pitch**, not
his absolute ability. Raising every player in the match leaves the cost unchanged; making one player better than the
rest makes his tiredness cost more.

### Does the cost depend on the tactic? Condition no; sharpness a little

| Level | WOLVERINE | Gegenpress | Tiki-Taka |
|---|---|---|---|
| Condition 80% | −0.077 | −0.067 | −0.088 |
| Condition 60% | −0.126 | −0.124 | −0.146 |
| Sharpness 90% | −0.031 | −0.005 | −0.026 |
| Sharpness 75% | −0.051 | −0.025 | −0.028 |
| Sharpness 60% | −0.070 | −0.057 | −0.037 |

The condition curves are the same under the three tactics (p 0.25). The sharpness curves differ (p 0.021), but
without a clear pattern: WOLVERINE pays about 0.02-0.03 more at 60-75% than both presets (t −2.0 to −2.9), and
Gegenpress pays nothing at 90% where the other two pay about 0.03. Treat a tactic effect on sharpness as possible
and small (at most about 1 point a season per player); confirm it before building on it. All three tactic runs show
a small cost at sharpness 90% that the ability runs (saved tactics, saved familiarity, League Two only) do not.

### Positions and goalkeepers

- **No position has its own curve.** One position per ability run differed from the pooled curve at |t| ≥ 3, and a
  different one each time (CB at condition 60% at ability 8, FB at 12, FB on sharpness at 16); none did in the three
  tactic runs. With 60 position tests per run, that is about what chance gives.
- **Goalkeeper:** low condition costs points (60%: −0.067 xPts, t −6.5). Low sharpness lets in real goals without
  more xG against: +0.14 to +0.20 goals a game at 75% and below (t 4.9 to 7.0), i.e. worse shot-stopping. xPts cannot
  see that cost; in real goals it is about as large as an outfield player's at the same level.

### One player against the whole squad

Part B of the same study changed the whole squad at once on the 8 League Two matches (30 seeds, against the saved
levels, which average about 96.5%). Divided by eleven, it gives −0.035 actual points a game per player at condition 90%,
−0.108 at 80%, −0.045 at sharpness 75% and −0.111 at 50%. One player at a time (actual points, pooled): −0.052, −0.088,
−0.040 and −0.091. Within the noise and the different baselines, the whole squad's cost is about the sum of the
players' costs, perhaps slightly more at the lowest levels.

## Caveats

- **Levelled squads.** All six runs level every player to 8, 12 or 16, so the curves are for typical players in a
  balanced match. They do not include an individual's other attributes (Stamina, Natural Fitness) or personality.
- **Sixty and below.** Condition below 60% and sharpness below 35% were not tested.
- **The tactic runs are not quite like for like.** Tiki-Taka was built after 4 more matches had been saved and used
  16 matches instead of 12. The regression compares each match with itself, so the costs are comparable, but the
  match mix differs.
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
```

About 55 minutes per run with 6 workers and the game closed; roughly twice that while playing FM27.
