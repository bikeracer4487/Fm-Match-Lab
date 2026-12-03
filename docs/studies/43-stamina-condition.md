# Study 43: does Stamina change what low condition costs?

**Status:** done, 3 December 2026, FM27 27.1.1. 15,968 random replays.

**Question.** The lineup app charges every player the same condition curve (Study 31). Does a high-Stamina player
lose less at the same condition at kick-off? Study 31 left this open: it moved Stamina only together with every
other attribute.

**In short:**
- **No. Stamina does not soften the cost of low condition.**
  - At 90%, 80%, 70% and 60% condition, five more Stamina levels change the cost by −2% to +4% of it. None of these is
    solid: |t| 0.6 to 2.2, and the signs differ.
  - The one fit across all levels points slightly the other way. Each Stamina level is worth 0.0005 xPts a game less
    per 10 points below 100% (t −2.3), so a tired player gets a little less from his Stamina, not more.
- **The condition costs repeat Study 31's on another set of matches.**
  - One starter at 90% costs 1.1 attribute points, at 80% 2.4, at 70% 3.4 and at 60% 4.6.
  - Study 31's user's squad gave 1.0, 2.3, 3.3 and 4.5.
- **Stamina is worth the same at every condition.** One level for one outfield starter is +0.0048 expected points a
  game (SE 0.0005), +0.22 a 46-match season. That is in line with Study 40's 0.14 a 38-match season.
- **Minutes.**
  - A starter at 100% plays about 93 minutes, at 60% about 81: the assistant takes tired players off earlier.
  - Stamina adds at most about 2 minutes (−5 against +5 levels at 90%) and nothing at 60%.

## Design

- **Matches:** Study 37's 19 saved matches, with the squads and the saved tactic as saved and the assistant managing.
- **One configuration a replay,** each on its own seed. For each of the ten outfield starters, independently:
  - condition 100% half the time, otherwise one of 90, 80, 70 or 60%;
  - Stamina −5, 0 or +5 levels (a third each), held within 1-20.
- **Everyone else:** sharpness 100% and jadedness 0. The goalkeeper and the substitutes are at 100%.
- **Fit:** one regression with a constant per saved match. It has, per condition level, the number of starters at that
  level; the summed Stamina change; and per condition level, the summed Stamina change of the starters at that level
  (the interaction). A cost that shrinks with Stamina would show as a positive interaction.
- **Pilot (passed):**
  - the written condition and Stamina were in the engine's input for every starter (0 mismatches);
  - 99.7% of replays gave results;
  - 299 of 299 configurations played differently from the unchanged match.
- **Scale:** E = cost ÷ 0.0338 xPts, the value of one point on every attribute of one starter (Study 34).

## Results

**The cost of one starter at each condition, and how Stamina changes it** (xPts a game, SE in brackets):

| Condition | Cost | E (attribute points) | Change in the cost per Stamina level | t | Share of the cost per level |
|---|---|---|---|---|---|
| 90% | −0.038 (0.004) | 1.1 | +0.0016 (0.0011) | +1.5 | +4% |
| 80% | −0.082 (0.004) | 2.4 | −0.0016 (0.0011) | −1.5 | −2% |
| 70% | −0.114 (0.004) | 3.4 | −0.0007 (0.0011) | −0.6 | −1% |
| 60% | −0.155 (0.004) | 4.6 | −0.0023 (0.0011) | −2.2 | −1.5% |

- **Per season (× 46):** one starter at 60% in every match costs about 7.1 expected points, at 80% about 3.8.
- **The largest effect the data allow:** the 95% limits on the interaction are about ±0.002 a level. Over the whole
  ±5 range that is about ±0.01 xPts a game at any condition: under 0.3 attribute points.

**Goals.** Low condition costs at both ends. A starter at 60% gives up 0.14 xG for and adds 0.15 xG against a game.
Stamina adds 0.005 xG for and saves 0.004 against a level. Every interaction is within ±0.004 xG a level, with
mixed signs. The largest is the wrong way for a Stamina discount: at 80%, each level costs 0.004 xG for (SE 0.001).
With 16 interaction terms across four outcomes, one or two of that size are expected by chance.

**Minutes played by the starter:**

| Condition | Stamina −5 | 0 | +5 |
|---|---|---|---|
| 100% | 92.7 | 93.2 | 93.5 |
| 90% | 89.3 | 90.1 | 91.4 |
| 80% | 86.1 | 86.8 | 87.7 |
| 70% | 81.7 | 82.3 | 83.4 |
| 60% | 80.8 | 80.8 | 81.2 |

## Interpretation

- **Condition at kick-off and Stamina act separately.** Stamina slows how fast condition falls during a match
  (Study 36: 0.60 points a level, 2.5% of the loss). It does that by the same number of points whatever the starting
  level. So the gap between a tired and a fresh player stays the same over the match, and the cost of the gap does not
  depend on Stamina.
- **For the app:** keep one condition curve for every player. Stamina's value belongs in the attribute ratings
  (Studies 13b and 40) and in the planner's condition loss per match (Study 36, `staminaCostPerPoint`). Both already
  exist. It does not belong in the cost of the condition a player starts at.

## Caveats

- **One club's saved matches** (Study 37's 19), with the assistant managing.
- **Stamina ±5 levels only.** The extremes (Stamina 1-4 at low condition) are covered only where a player's own
  Stamina was near them.
- **Condition 60-100% only.**
- **Sharpness 100% and jadedness 0 throughout.** Whether Stamina interacts with them is not tested.

## Findings for the app

`docs/app-findings/2026-12-03-stamina-condition.md`.

## Reproduce

```sh
P=port/validation/study43_stamina_condition.py
.venv/bin/python $P build runs/study43-stamina-condition --configs 16000
.venv/bin/python $P pilot runs/study43-stamina-condition --workers 6   # must print PILOT PASS
.venv/bin/python $P run runs/study43-stamina-condition --workers 4 && .venv/bin/python $P report runs/study43-stamina-condition
```
