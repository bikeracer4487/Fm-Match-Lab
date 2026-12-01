# Study 32: does jadedness cost anything in a match?

**Status:** done (1 December 2026, 3,960 matches, FM27 27.1.1).

**Question.** FM27 stores each player's jadedness (fatigue built up over the season, shown as "Jaded" above about 400).
Does the match engine read it, and from what level does it cost points? The lab's first test (port/REPORT.md, the
first studies) found no effect, but it wrote values the game never uses (16,000-65,535). The field is a signed 16-bit
number from −500 (fully rested; stored as 65,036) to 1,000 (the editor's top).

**In short:**
- **Nothing up to 400.** The whole squad at −500, 0, 200 or 400 plays exactly as well as at its saved levels (all
  |t| ≤ 1 in expected points; the saved squads were at −500 to +320, average −100).
- **From 500 it costs, and steeply.** The whole squad at 500 loses 0.09 expected points a game (t −2.2), at 600 0.25,
  at 700 0.34, at 850 0.47 and at 1,000 0.66 (t −17). Both ends suffer: fewer chances created and more conceded.
- **Per player it is modest.** Divided by eleven, one starter at 700 costs about 0.03 expected points a game, at 1,000
  about 0.06: as much as being 0.9 and 1.8 attribute points worse, roughly what 90% and 85% condition cost (Study 31).

## Design

12 of the user's saved matches (League Two, League One and two cups, the same as Study 31 Part A), 30 seeds each,
replayed unchanged and with every player of the user's squad (starters and substitutes) set to one jadedness level:
−500, 0, 200, 400, 500, 600, 700, 850, 1,000, 1,500. `scripts/study.py` condition `profile:fatigue_raw=N`
(−500 is written as 65036). The assistant manages substitutions live.

## Results

Whole squad at that level against the saved match, per game; t in brackets. Expected points (xPts) from the xG of
both sides; per player = ÷ 11, assuming the costs add up over players, as condition and sharpness did (Study 31 Part B).

| Jadedness | xPts | Points | xG for | xG against | Per player, xPts | Per player, attribute points |
|---|---|---|---|---|---|---|
| −500 | +0.004 (+0.3) | +0.008 (+0.2) | −0.013 | −0.014 | 0 | 0 |
| 0 | +0.012 (+0.9) | −0.006 (−0.1) | −0.002 | −0.017 | 0 | 0 |
| 200 | +0.013 (+1.0) | −0.025 (−0.5) | −0.003 | −0.019 | 0 | 0 |
| 400 | +0.014 (+0.3) | −0.031 (−0.3) | +0.057 | −0.003 | 0 | 0 |
| 500 | −0.087 (−2.2) | −0.131 (−1.4) | −0.031 | +0.106 (+2.3) | −0.008 | 0.2 |
| 600 | −0.249 (−6.2) | −0.326 (−3.6) | −0.191 (−3.5) | +0.223 (+4.5) | −0.023 | 0.7 |
| 700 | −0.344 (−8.9) | −0.493 (−5.4) | −0.297 (−5.6) | +0.289 (+6.4) | −0.031 | 0.9 |
| 850 | −0.474 (−11.5) | −0.827 (−9.0) | −0.382 (−7.2) | +0.456 (+9.0) | −0.043 | 1.3 |
| 1,000 | −0.658 (−17.1) | −0.939 (−10.1) | −0.558 (−10.8) | +0.608 (+11.9) | −0.060 | 1.8 |
| 1,500 | −0.961 (−25.5) | −1.331 (−16.8) | −0.833 (−17.0) | +0.894 (+15.7) | −0.087 | 2.6 |

Attribute points: the per-player cost ÷ 0.034, the value of one point on every attribute of an outfield starter of
this squad (Study 31 Part A). 1,500 is above the game's range and only shows the curve keeps rising.

- **The engine reads jadedness at every level, but it only matters above 400.** Replays at −500, 0 and 200 are
  identical to each other in 85-91% of cases, and every replay at 400 or more differs from every lower level; yet at
  400 the average result is unchanged. The cost starts between 400 and 500 and then grows roughly in a straight line,
  about 0.11 xPts per 100 for the whole squad (0.01 per player) from 500 to 1,000.
- **Mechanism: the team plays worse at both ends**, slightly more in defence (at 1,000: −0.56 xG for, +0.61 against).
  The assistant also makes about 0.5-0.65 fewer substitutions a match at 400 and above (t −3 to −4.6) and the first one
  about 2 minutes later, probably because the substitutes are jaded too.
- **Per player, against condition.** One starter at 700 costs about as much as 90% condition; at 1,000 about as much
  as 85% condition.
- **The lab's own baselines are fine.** The league and season tests (`league.py`, `fm27_profiles.py`) start every
  player at jadedness 0, not −500: the same as fully rested, as this study shows.

## Caveats

- **Whole squad, not one player.** Each level was set for every player of the squad at once, substitutes included;
  the per-player numbers assume the costs add up, which held for condition and sharpness but was not checked here.
  Part of the whole-squad cost may come from jaded substitutes.
- **Only in the match.** Jadedness in the game also slows recovery and may raise injury risk; a replay of one match
  cannot see either.
- **One squad, 12 matches.** The user's lower-league squad; the threshold and slope may differ elsewhere.

## Mechanism (found later)

On 1 December 2026, while Study 34 was being built, the engine was found to lower a jaded player's match sharpness at
kick-off. The loss is about 1 percentage point for every 20 jadedness above about 390: 5 points at 500, 15 at 700
and 30 at 1,000. Condition and the second sharpness field are untouched. Through Study 31's sharpness costs, that
accounts for about two thirds of this study's per-player figures. The details are in
`docs/app-findings/2026-12-01-jadedness.md`.

## Reproduce

```sh
.venv/bin/python scripts/study.py new runs/jadedness --team "Your Club" --newest 20 --seeds 30
# edit study.json to keep 12 competitive matches (this study: no friendlies)
.venv/bin/python scripts/study.py add runs/jadedness profile:fatigue_raw=65036 profile:fatigue_raw=0 profile:fatigue_raw=400 \
    profile:fatigue_raw=500 profile:fatigue_raw=600 profile:fatigue_raw=700 profile:fatigue_raw=850 profile:fatigue_raw=1000
.venv/bin/python scripts/study.py run runs/jadedness --workers 6     # 25 minutes with the game closed
.venv/bin/python scripts/study.py report runs/jadedness
```
