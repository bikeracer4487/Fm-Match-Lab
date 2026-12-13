# Study 44: how large should the familiarity cost be, in play?

**Status:** done, 3 December 2026, FM27 27.1.1. 73,939 replays.
- **The app:** the lineup app's own selection engine (LineupEngine at commit 5a1b2b5), run outside the app.
- **Design:** the lineup app's repository
  (`docs/superpowers/specs/2026-12-03-fm27-familiarity-cost-size-in-play-lab-study-design.md`, Parts A and B).
  Part 0 and Part C of that design are Study 45.

**Question.**
- The app charges a man playing out of position `perPoint` attribute points for each point his position rating is
  below 20, held at 5. Its value of 0.05 comes from a fit (Study 38).
- Which size picks the elevens that win most when they are played?
- Do the four emphasis cells the app took from Study 40 earn their place?

**In short:**
- **Keep 0.05.**
  - Smaller costs lose: 0.025 by −0.012 expected points a game (t −3.1, 0.55 a season), 0.0125 by −0.023 (t −4.9),
    no cost by −0.062 (t −11.6, 2.8 a season, 4.1 in real points).
  - From 0.0375 to 0.075 the sizes play the same: all within 0.003 a game of 0.05, with SE 0.003.
  - The best arm, 0.075, is +0.0024 a game (SE 0.0030): 0.11 points a season, which is nothing.
- **The cost's gain is in attack.**
  - The men it keeps out of position would cost xG for (−0.099 a game with no cost).
  - xG against hardly moves (+0.013).
- **Fewer men out of position, up to a point.**
  - At 0.05 the app fields 0.39 starters a match rated under 6 at their slot; 0.70 at 0.025; 3.0 with no cost.
  - The extra ones a cost below 0.0375 fields cost points (0.025: −0.020 a game, t −2.0).
  - From 0.0375 up, the ones one size fields and another does not cost nothing measurable.
- **The emphasis cells:** without them, −0.004 a game (t −1.5), all of it when players are tired (−0.009, t −2.0).
  Weak evidence in their favour.

## Design

- **Matches:** Study 37's 19 saved matches, the saved tactic, the assistant managing, the goalkeeper the match's own.
- **States:** 5,000, each played on 4 seeds; each match in turn.
  - **Tired:** 2,500 states, fitness drawn as in Study 41's Part B. Each outfield squad member independently gets:
    - condition 100% (35%) or 65-99%;
    - sharpness 100% (35%) or 40-99%;
    - jadedness 0 (60%) or 250-900.
  - **Men missing:** 2,500 states, everyone fit; 2, 3 or 4 of the saved eleven's outfield starters unavailable (a third
    each).
- **Arms:** the app's selector (`LineupSelector.select`, importance high, the next fixture) at each setting.

  | Arm | perPoint | Profile |
  |---|---|---|
  | fam000 | 0 | standard |
  | fam0125 | 0.0125 | standard |
  | fam025 | 0.025 | standard |
  | fam0375 | 0.0375 | standard |
  | fam050 | 0.05 (the app's) | standard |
  | fam075 | 0.075 | standard |
  | nocells | 0.05 | standard file with `"labEmphasis": {}` |

  `heldAt` stays 5. Everything else is the app's at 5a1b2b5: `conditionFloor` 0.70, `injuryProneFloor` (15, 0.75),
  `roleShare` 0.05.
- **Running the app:** the harness `private/app_select` (not committed) builds the app's tactic from each saved
  match's slots and calls its selector.
  - If the floors left a slot unfilled, it would refill it with the floors off (Study 41's rule). This happened in 0
    states in every arm.
- **Placing an eleven:** as in Study 41. A chosen man's whole record moves into the roster place that starts in his slot.
- **Missing men** (changed from the design): their records leave the squad, and their bench places hold copies of the
  match's goalkeeper.
  - The design asked for the squad's size to be cut. The game's squad-size setting does not keep the men off the bench.
  - The first pilot showed it: 5,009 of the assistant's 8,899 substitutes came from past the squad's size.
  - With goalkeeper copies, the assistant's outfield substitutes are only the men really available.
  - The pilot was rerun with this rule; the first pilot's men-missing replays were discarded.
- **Replays:** each distinct eleven of a state is played on the state's 4 seeds, so arms that pick the same eleven
  share its replays. 18,511 distinct elevens.

**Pilot** (200 states of each kind, 5,884 replays; the run reuses them):
- Every input as intended:
  - attributes and fitness in the engine's dump matched;
  - the missing men were in neither the scenario nor the dump;
  - goalkeeper copies were in the right places;
  - none came on except for the keeper or an injured man.
- 99.9% of replays gave results.
- The replays respond to the eleven: the worst eleven by position rating against the saved eleven, −0.278 a game
  (SE 0.029, 756 pairs).
- fam025 picked a different eleven from fam050 in 54% of tired states and 58% of men-missing states (needed: 25%).
- The spread was 0.278 a state, so 4,824 states would give the SE of 0.004 asked for on fam025 against fam050. The run
  took 5,000 and gave 0.0039.

## Results

**Each arm against fam050** (expected points a game, SE over states; 4,896 complete states):

| Arm | Both | t | A season | Tired | Men missing | xGD (both) | Real points (both) | Elevens differ | Places changed |
|---|---|---|---|---|---|---|---|---|---|
| fam000 | −0.0617 (0.0053) | −11.6 | −2.84 | −0.0566 (0.0076) | −0.0667 (0.0074) | −0.112 (0.010) | −0.090 (0.012) | 100% | 6.2 |
| fam0125 | −0.0227 (0.0047) | −4.9 | −1.04 | −0.0284 (0.0066) | −0.0171 (0.0066) | −0.039 (0.009) | −0.026 (0.011) | 81% | 3.7 |
| fam025 | −0.0120 (0.0039) | −3.1 | −0.55 | −0.0101 (0.0057) | −0.0139 (0.0054) | −0.020 (0.007) | −0.016 (0.009) | 56% | 2.9 |
| fam0375 | −0.0007 (0.0025) | −0.3 | −0.03 | +0.0040 (0.0039) | −0.0054 (0.0033) | −0.001 (0.005) | −0.002 (0.006) | 25% | 2.6 |
| fam075 | +0.0024 (0.0030) | +0.8 | +0.11 | +0.0023 (0.0044) | +0.0026 (0.0041) | +0.005 (0.006) | +0.006 (0.007) | 34% | 2.5 |
| nocells | −0.0044 (0.0029) | −1.5 | −0.20 | −0.0088 (0.0044) | +0.0001 (0.0036) | −0.008 (0.005) | +0.001 (0.007) | 30% | 2.6 |

"Places changed" counts the places that differ, among states whose elevens differ.

- **Best size:** fam075 overall (+0.0024); fam0375 and fam050 are within one SE of it.
  - Tired states: fam0375 is best; only fam075 is within one SE.
  - Men missing: fam075 is best; fam050 is within one SE.
- **The shape:** a steep rise from no cost to 0.0375, then flat to 0.075. A quadratic through the arms peaks at 0.062
  (95% 0.056-0.071), but it misses fam0375 by 2.6 SE, so the flat range is the better description.
- **Mechanism (each arm against fam050, both kinds):**

  | Arm | xG for (SE) | xG against (SE) | Goals − xG (SE) |
  |---|---|---|---|
  | fam000 | −0.099 (0.007) | +0.013 (0.007) | −0.020 (0.011) |
  | fam0125 | −0.039 (0.006) | −0.001 (0.006) | −0.001 (0.010) |
  | fam025 | −0.020 (0.005) | −0.000 (0.005) | +0.005 (0.008) |
  | fam0375 | −0.007 (0.004) | −0.006 (0.003) | −0.000 (0.006) |
  | fam075 | +0.003 (0.004) | −0.002 (0.004) | +0.019 (0.007) |
  | nocells | −0.008 (0.004) | +0.000 (0.004) | +0.010 (0.006) |

  fam075's goals over xG (t 2.8) does not show in its real points (+0.006, SE 0.007), and among 18 such numbers one at
  t 2.8 is about what chance gives.

**Starters a match rated under 10 and under 6 at their slot** (the slot's in-possession position):

| Arm | Under 10 | Under 6 | Under 6, tired | Under 6, men missing |
|---|---|---|---|---|
| fam000 | 3.08 | 3.03 | 3.09 | 2.96 |
| fam0125 | 1.16 | 1.13 | 1.18 | 1.08 |
| fam025 | 0.74 | 0.70 | 0.81 | 0.60 |
| fam0375 | 0.55 | 0.54 | 0.63 | 0.45 |
| fam050 | 0.41 | 0.39 | 0.50 | 0.28 |
| fam075 | 0.31 | 0.28 | 0.37 | 0.20 |
| nocells | 0.42 | 0.41 | 0.51 | 0.30 |

**Where an arm and fam050 field a different number of men rated under 6** (the eleven with more minus the other):

| Arm | States | xPts a game (SE) | The arm fields more in |
|---|---|---|---|
| fam000 | 4,771 | −0.0612 (0.0055) | 4,769 |
| fam0125 | 2,808 | −0.0287 (0.0069) | 2,797 |
| fam025 | 1,439 | −0.0199 (0.0099) | 1,427 |
| fam0375 | 738 | −0.0001 (0.0130) | 730 |
| fam075 | 550 | −0.0118 (0.0163) | 17 |
| nocells | 349 | +0.0164 (0.0193) | 216 |

**By position pair** (where fam025 and fam050 field different men: the man with the lower rating at the slot, his best
position and the slot):
- fam025's AMC at AML: −0.051 (SE 0.018, 410 states).
- DM at DC: −0.072 (0.028, 158).
- AML at AMR: −0.064 (0.028, 150).
- The commonest pair, MC at DM (567 states), costs nothing: −0.006 (0.016).
- No pair is solidly in favour of the smaller cost.
- Between fam075 and fam050 no pair is solid either way.
- The full tables are in `runs/study44-cost-size/report.md` and in the findings file.

## Caveats

- One squad and its saved tactic; importance high in every state; one match at a time (no planner, no fatigue
  carried over).
- Missing men are replaced on the bench by goalkeeper copies (above), so the men-missing states also have fewer
  outfield substitutes.
- 104 states are incomplete because the engine rejected some replays (0.1%, as in Study 41); comparisons use the
  complete ones.

## Reproduce

```sh
P=port/validation/study44_cost_size.py
.venv/bin/python $P build runs/study44-cost-size --states 200    # needs private/app_select at the app's commit
.venv/bin/python $P pilot runs/study44-cost-size --workers 10
.venv/bin/python $P build runs/study44-cost-size --states 2500   # extends; earlier states and elevens unchanged
.venv/bin/python $P run runs/study44-cost-size --workers 10
.venv/bin/python $P report runs/study44-cost-size                # report.md, analysis.json, states.jsonl
```

Findings for the app: [`docs/app-findings/2026-12-03-familiarity-cost-size.md`](../app-findings/2026-12-03-familiarity-cost-size.md).
