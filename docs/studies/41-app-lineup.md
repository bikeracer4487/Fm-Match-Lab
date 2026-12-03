# Study 41: does the lineup app's eleven win more than simpler picks?

**Status:** done, 3 December 2026, FM27 27.1.1. 32,406 replays.
- **The app:** the lineup app's own selection engine (LineupEngine at commit 7228d6b), run outside the app.
- **Design:** proposed by the lab after Studies 38-40.

**Question.** Every study before this one measured one part of the app's rating. This one measures the app as a whole.
- Does the eleven it picks win more than the saved eleven, or a simple pick by position rating?
- Which of its rules earn their place? Each arm switches one rule off.

**In short:**
- **When players are tired, the app's eleven is much better.**
  - Fitness was drawn as in a busy run of fixtures (1,140 states).
  - The app beats a pick by position rating by +0.176 expected points a game (SE 0.011, t 15.7), about 8 points a 46-match season.
  - It beats the saved eleven by +0.170 (t 15.1).
- **Almost all of that comes from looking at fitness.**
  - The app picking as if everyone were fit beats the pick by position rating by only +0.023 (t 2.2).
  - The app's rating on its own adds little to a simple pick by position rating.
- **When everyone is as fit as saved, the picks are equal.**
  - The app, the saved eleven and the pick by position rating are within ±0.025 a game of each other (SE 0.020-0.026, 19 matches).
- **A 70% condition floor is better than 85%:** +0.029 a game (t 3.0), +1.3 a season.
  - Where the 85% floor left enough players, +0.037 (t 3.2).
  - The 85% floor leaves out players at 70-84% condition whose cost is smaller than the gap to their replacement.
- **The familiarity cost earns its place.** Without it the app loses −0.051 a game (t −4.4) with tired players and −0.060 (t −2.0) with fit ones.
- **The role score's share hardly matters.** At 0.08 instead of 0.30, half the elevens change but the result does not: −0.002 a game (SE 0.009).

## Design

- **Matches:** Study 37's 19 saved matches, with the squads and the saved tactic as saved and the assistant managing.
  The goalkeeper stays the match's own. The ten outfield places are filled from the match-day squad's outfield players.
- **Part A, fitness as saved:** one state per match, 40 seeds.
- **Part B, fitness drawn as in a busy run of fixtures:** 60 states per match, 4 seeds each. Every outfield squad
  member gets, independently:
  - condition 100% (35%) or 65-99%;
  - sharpness 100% (35%) or 40-99%;
  - jadedness 0 (60%) or 250-900.

  The goalkeeper is fit.
- **Arms:** each picks an eleven for each state.

  | Arm | How it picks |
  |---|---|
  | saved | the saved eleven, whatever the state |
  | by_rating | the lab app's "Pick by position": each slot in turn takes the unused player with the best rating for its in-possession position; fitness not looked at |
  | app | the lineup app's selector as at commit 7228d6b: standard profile (role share 0.30), `conditionFloor` 0.85, familiarity cost 0.05 a point, importance high |
  | app_floor70 | the app with `conditionFloor` 0.70 (Study 39's suggestion) |
  | app_nofit | the app picking as if every player were fully fit |
  | app_nofam | the app with no familiarity cost |
  | app_role08 | the app with the role score's share at 0.08 (the app's own scoring of Study 38's configurations) |

- **Running the app:** a small Swift harness (`private/app_select`, not committed) built the app's tactic from each
  saved match's slots and called its selector.
  - When the 85% floor left too few players (363 of 1,140 Part B states, one to six slots), the harness kept the app's picks.
  - It then filled the empty slots by calling the app again with no floor.
- **Placing an eleven:** a chosen man's whole record (attributes, ratings, fitness, profile) is moved into the roster
  place that starts in his slot.
  - The place keeps its name, id and cohesion.
  - The men left over fill the bench, so everyone in the squad appears once.
- **Replays:** each distinct eleven of a state is replayed on the state's seeds, so the arms are compared on the
  same seeds.
- **Averaging:** differences are averaged over each state's seeds, then over states. The SE is over states.
- **Pilot (passed):**
  - every moved record was in the engine's input at its new place (0 mismatches);
  - 99.9% of replays gave results;
  - the worst eleven by position rating cost −0.287 a game against the saved eleven (t −5.9).
- **The run:** 59 of 32,464 replays (0.2%) were rejected by the engine and skipped.

## Results

**Part B, fitness drawn: each arm against the app** (expected points a game; a season is 46):

| Arm | xPts (SE) | t | a season | xGD (SE) | real points (SE) | elevens differ | places changed |
|---|---|---|---|---|---|---|---|
| saved | −0.170 (0.011) | −15.1 | −7.8 | −0.32 (0.02) | −0.21 (0.03) | 100% | 6.2 |
| by_rating | −0.176 (0.011) | −15.7 | −8.1 | −0.33 (0.02) | −0.24 (0.02) | 100% | 6.3 |
| app_floor70 | **+0.029 (0.010)** | +3.0 | +1.3 | +0.06 (0.02) | +0.04 (0.02) | 67% | 2.2 |
| app_nofit | −0.151 (0.011) | −13.2 | −7.0 | −0.29 (0.02) | −0.19 (0.03) | 100% | 5.7 |
| app_nofam | −0.051 (0.011) | −4.4 | −2.3 | −0.08 (0.02) | −0.09 (0.03) | 97% | 4.9 |
| app_role08 | −0.002 (0.009) | −0.2 | −0.1 | −0.00 (0.02) | −0.02 (0.02) | 54% | 1.6 |

**Part A, fitness as saved: each arm against the app** (19 matches):

| Arm | xPts (SE) | t |
|---|---|---|
| saved | +0.024 (0.026) | +0.9 |
| by_rating | −0.005 (0.020) | −0.2 |
| app_floor70 | the same eleven in every match | — |
| app_nofit | +0.010 (0.022) | +0.5 |
| app_nofam | −0.060 (0.030) | −2.0 |
| app_role08 | +0.003 (0.020) | +0.2 |

**The fitness of the chosen starters** (Part B, mean a match):

| Arm | Condition | Sharpness | Jadedness | Starters below 75% condition |
|---|---|---|---|---|
| saved, by_rating, app_nofit | 88% | 80% | 226 | 1.9 |
| app (85% floor) | 95.7% | 82.6% | 217 | 0.13 |
| app_floor70 | 94.7% | 85.2% | 209 | 0.22 |

**Part B split by whether the 85% floor left too few players:**

| Comparison | Floor left enough (777 states) | Floor left too few (363) |
|---|---|---|
| app_floor70 against app | +0.037 (0.012), t 3.2 | +0.011 (0.017), t 0.6 |
| app against by_rating | +0.174 (0.014) | +0.182 (0.019) |
| app_nofit against by_rating | +0.014 (0.013) | +0.043 (0.017) |
| app_nofam against app | −0.048 (0.014) | −0.057 (0.019) |
| app_role08 against app | −0.000 (0.011) | −0.005 (0.014) |

## Interpretation

- **The app's value is rotation.**
  - With tired, unsharp and jaded players in the squad, its fitness costs (Studies 31, 32 and 34) are worth about
    0.15 expected points a game over picking the best-rated men.
  - The saved eleven is no better than a pick by rating once fitness is drawn: it was chosen for the saved fitness, not for the drawn one.
- **With everyone fit, the app adds nothing measurable** over the saved eleven or the pick by position rating.
  - Its rating ranks the same men near the top.
  - The ±0.025 margin of these 19 matches still allows about 1 point a season either way.
- **The floor.**
  - The 85% floor turns down players at 70-84% condition. Their cost (Study 31: 1.7 attribute points at 85%, 3.2 at
    70%) is often less than the gap to the next man.
  - At 70% the app uses the cost curve instead. It picks men a little less fit (94.7% against 95.7%) but sharper
    (85% against 83%), and gains 0.03-0.04 a game.
  - The gain is in states where the 85% floor did not run out of players, so it is not the harness's refill.
  - The injury price is small. The 70% floor fields 0.09 more starters a match below 75% condition. At Study 39's
    rate (13 against 9 injuries per 1,000 at 70-74%), that is about 0.0004 extra injuries a match.
- **Familiarity cost:** taking it out moves about five players a match and costs 0.05 a game. The app's present
  cost (0.05 attribute points a familiarity point, held at 5) is in the right direction. Its size was not varied.
- **Role share:** 0.30 or 0.08 gives the same results, although half the elevens change. A role share in that range is
  a tie-breaker for the engine, as the app's scoring of Studies 38 and 40 found (0.08 and 0.04).

## Caveats

- **One squad, 19 matches, the saved tactic.** Part A's 19 states give SEs of 0.02-0.03 a game.
- **The app as at commit 7228d6b.**
  - Between 04:21 and 04:44 on 3 December, the app moved to a 70% floor, a 75% floor for players with Injury
    Proneness 15 or more, a role share of 0.05 and four new emphasis cells (Studies 38-40).
  - The 70% floor and a low role share are tested here. The injury-prone floor and the emphasis cells are not.
- **The importance was high in every state,** so the jadedness rule never left anyone out. The planner and a run of
  fixtures were not tested: each state is one match.
- **One match's cost only.** An injury's absence and the fitness carried into the next match are not counted.
- **Refill:** when the 85% floor left too few players, the harness, not the app, decided how to fill the gap.

## Findings for the app

`docs/app-findings/2026-12-03-app-lineup.md`.

## Reproduce

```sh
P=port/validation/study41_app_lineup.py
# needs private/app_select: a copy of the app's LineupEngine at the commit in ENGINE_COMMIT and the app-select harness
.venv/bin/python $P build runs/study41-app-lineup     # 1,159 states, 7,144 distinct elevens, 32,464 replays
.venv/bin/python $P pilot runs/study41-app-lineup --workers 6   # must print PILOT PASS
.venv/bin/python $P run runs/study41-app-lineup --workers 6 && .venv/bin/python $P report runs/study41-app-lineup
```
