# The choice of role, second run at the game's duties: 6 of Study 42's 18 role effects hold (Box-to-Box Midfielder +0.016, False Nine −0.019, Ball-Playing Centre-Back +0.013; out of possession on the wings Tracking Winger +0.012, Winger +0.009, Inside Outlet Winger −0.018); Poacher, Target Forward, Channel Midfielder and No-Nonsense Centre-Back do not; the duty changes nothing measurable

**Status:** final
**Study:** docs/studies/45-roles-and-duties.md (Part C) · **Runs:** runs/study45-role-choice (not committed) · **Game:** FM27 27.1.1 · **Finished:** 3 December 2026
**Evidence label for the app:** FM27 measured (FM27 Match Lab, Studies 42 and 45)

## Parameters

| Parameter | Now (app) | Now (evidence) | Measured | Suggested | Confidence |
|---|---|---|---|---|---|
| role advice (proposal P24 in the app's `docs/notes/proposed-changes-from-research.md`; not built) | none | Study 42 alone | 6 of the 59 roles drawn in both runs hold (same sign, abs t ≥ 2 in each); 12 of Study 42's 18 do not | if built, use only the six below, with the two runs weighted | solid for the six (weighted |t| 3.1 to 5.2); one squad, one tactic |
| duties in `fm27_roles.json` | — | — | FM27 gives each role one duty (Part 0); playing a role at duty none rather than its own moves its effect by 2 SE or more in 2 of 63 roles (3 expected by chance); together, sum of t² 73.6 against 63 ± 11 | nothing to model: take each role's one duty from Part 0's file | solid that duty none and the game's duty play alike here |
| `RatingProfile.roleShare` | 0.05 | FM27 measured | not measured here: the men were as saved, so a man's fit to a role does not vary apart from the role | keep | — |

**The roles that hold in both runs** (xPts a game for one slot, against the mean of the roles sharing its places; both
runs weighted by their errors):

| Slot group (places), phase | Role | Study 45 (pooled over duties) | Study 42 | Both runs |
|---|---|---|---|---|
| CB (DCL/DCR), in possession | Ball-Playing Centre-Back | +0.017 (0.004) | +0.008 (0.004) | **+0.013 (0.003)** |
| DM (DML/DMR), in possession | Box-To-Box Midfielder | +0.018 (0.007) | +0.014 (0.006) | **+0.016 (0.005)** |
| ST, in possession | False Nine | −0.017 (0.007) | −0.021 (0.008) | **−0.019 (0.005)** |
| AM (AML/AMR), out of possession | Inside Outlet Winger | −0.020 (0.005) | −0.015 (0.005) | **−0.018 (0.003)** |
| AM (AML/AMR), out of possession | Tracking Winger | +0.011 (0.004) | +0.012 (0.004) | **+0.012 (0.003)** |
| AM (AML/AMR), out of possession | Winger | +0.009 (0.004) | +0.010 (0.004) | **+0.009 (0.003)** |

**Study 42's effects at |t| ≥ 2 that do not hold** (Study 42 → Study 45, pooled):
- **Striker:**
  - Poacher +0.022 (0.006) → −0.005 (0.006), a disagreement of 3.0 SE;
  - Channel Forward +0.016 (0.006) → +0.005 (0.006);
  - Target Forward −0.024 (0.008) → −0.007 (0.007).
- **Defensive-midfield places, in possession:**
  - Channel Midfielder at MC +0.020 (0.006) → −0.008 (0.006), 3.1 SE;
  - Defensive Midfielder at DM −0.015 (0.008) → −0.011 (0.009).
- **Centre back, in possession:**
  - No-Nonsense Centre-Back −0.017 (0.005) → +0.001 (0.005), 2.5 SE;
  - Centre-Back +0.012 (0.005) → +0.004 (0.005).
- **Out of possession:**
  - Screening Central Midfielder at MC −0.031 (0.008) → −0.015 (0.010);
  - Central Midfielder at MC +0.018 (0.008) → +0.009 (0.010);
  - Dropping Defensive Midfielder −0.015 (0.005) → −0.003 (0.006);
  - Full-Back +0.008 (0.003) → +0.003 (0.003);
  - Holding Full-Back −0.014 (0.004) → −0.006 (0.004).

**New at |t| ≥ 2 here, not in Study 42** (one run; provisional):
- Half Back at DM, in possession: −0.054 (0.011). Not drawn in Study 42.
- Advanced Centre-Back: −0.021 (0.005). Study 42 had −0.003 (0.005).
- Centre Forward: +0.024 (0.006). Study 42 had +0.008 (0.006).
- Playmaking Wing-Back: +0.018 (0.006).
- Inside Full-Back: −0.015 (0.006).
- Screening Central Midfielder at the AM place's MC, out of possession: −0.026 (0.010).

## How to convert

- Each figure is expected points a game for the one slot, with that role there rather than the average of the roles
  that share its places. The average is over the roles drawn in both studies.
- **A role is compared only with its family:** the roles the game allows at the same places. In these tactics:
  - the wingers' roles at AML/AMR and the central roles at AMC are separate families;
  - so are the DM roles and the central-midfield roles in the DM group.
  - Each match fixes how many places each family has, so a winger's role cannot be compared with a central one.
  - Study 42's figures were already within families: its fit set each family's mean to zero.
- A season is 46 matches. The largest effect that holds, Inside Outlet Winger at −0.018 a game, is 0.8 points a
  season, for one slot.

## The full table

Every role at each slot group and phase; xPts a game for one slot (SE); |t| ≥ 2 marked *.
- **At the game's duty** and **at duty none:** against the family's mean at the same duty.
- **Pooled:** half and half, as drawn.
- **None − game's:** the role's own change from its game duty to duty none.
- **Study 42:** its fit on the same footing (changed roles at duty none, men also drawn).
- **Holds in both:** pooled and Study 42 have the same sign and |t| ≥ 2 each.

**AM (AMC), in possession**

| Role | Game's duty | At the game's duty | At duty none | Pooled | None − game's (the role's own) | Study 42 | Holds in both | Both runs weighted |
|---|---|---|---|---|---|---|---|---|
| Advanced Playmaker | Attack | +0.009 (0.018) | -0.013 (0.018) | -0.002 (0.013) | -0.038 (0.029) | -0.001 (0.013) |  |  |
| Attacking Midfielder | Attack | -0.007 (0.012) | +0.019 (0.012) | +0.006 (0.008) | +0.010 (0.015) | +0.012 (0.008) |  |  |
| Channel Midfielder | Attack | +0.001 (0.018) | -0.003 (0.018) | -0.001 (0.013) | -0.021 (0.029) | +0.002 (0.013) |  |  |
| Free Role | Attack | +0.021 (0.018) | +0.008 (0.018) | +0.015 (0.013) | -0.029 (0.029) | +0.011 (0.013) |  |  |
| Second Striker | Attack | -0.024 (0.018) | -0.011 (0.018) | -0.018 (0.013) | -0.003 (0.029) | -0.024 (0.013) |  |  |

**AM (AML/AMR), in possession**

| Role | Game's duty | At the game's duty | At duty none | Pooled | None − game's (the role's own) | Study 42 | Holds in both | Both runs weighted |
|---|---|---|---|---|---|---|---|---|
| Inside Forward | Attack | -0.002 (0.007) | -0.001 (0.007) | -0.002 (0.005) | -0.007 (0.010) | -0.009 (0.005) |  |  |
| Inside Winger | Support | -0.001 (0.006) | -0.001 (0.006) | -0.001 (0.004) | -0.008 (0.007) | +0.007 (0.004) |  |  |
| Playmaking Winger | Support | +0.006 (0.008) | +0.011 (0.008) | +0.009 (0.006) | -0.002 (0.013) | -0.002 (0.006) |  |  |
| Wide Forward | Attack | -0.008 (0.008) | -0.012 (0.008) | -0.010 (0.006) | -0.012 (0.013) | -0.005 (0.006) |  |  |
| Winger | Support | +0.004 (0.008) | +0.004 (0.008) | +0.004 (0.006) | -0.008 (0.014) | +0.009 (0.006) |  |  |

**AM (MCL), out of possession**

| Role | Game's duty | At the game's duty | At duty none | Pooled | None − game's (the role's own) | Study 42 | Holds in both | Both runs weighted |
|---|---|---|---|---|---|---|---|---|
| Central Midfielder | Support | +0.042 (0.014) * | -0.009 (0.014) | +0.017 (0.010) | -0.044 (0.026) | +0.014 (0.008) |  |  |
| Pressing Central Midfielder | Attack | +0.020 (0.011) | -0.001 (0.011) | +0.009 (0.008) | -0.014 (0.015) | +0.003 (0.007) |  |  |
| Screening Central Midfielder | Defend | -0.062 (0.014) * | +0.010 (0.014) | -0.026 (0.010) * | +0.080 (0.025) * | -0.016 (0.008) |  |  |
| Wide Covering Central Midfielder | Support | -0.031 (0.020) | -0.011 (0.020) | -0.021 (0.014) | +0.027 (0.026) | not drawn |  |  |

**AM (AML/AMR), out of possession**

| Role | Game's duty | At the game's duty | At duty none | Pooled | None − game's (the role's own) | Study 42 | Holds in both | Both runs weighted |
|---|---|---|---|---|---|---|---|---|
| Inside Outlet Winger | Attack | -0.026 (0.007) * | -0.014 (0.007) * | -0.020 (0.005) * | +0.018 (0.012) | -0.015 (0.005) * | yes | -0.018 (0.003) |
| Tracking Winger | Defend | +0.013 (0.005) * | +0.009 (0.006) | +0.011 (0.004) * | +0.002 (0.008) | +0.012 (0.004) * | yes | +0.012 (0.003) |
| Wide Outlet Winger | Attack | +0.003 (0.007) | -0.002 (0.007) | +0.001 (0.005) | +0.000 (0.012) | -0.007 (0.005) |  |  |
| Winger | Support | +0.010 (0.006) | +0.007 (0.006) | +0.009 (0.004) * | +0.003 (0.009) | +0.010 (0.004) * | yes | +0.009 (0.003) |

**CB (DCL/DCR), in possession**

| Role | Game's duty | At the game's duty | At duty none | Pooled | None − game's (the role's own) | Study 42 | Holds in both | Both runs weighted |
|---|---|---|---|---|---|---|---|---|
| Advanced Centre-Back | Defend | -0.017 (0.007) * | -0.026 (0.007) * | -0.021 (0.005) * | -0.011 (0.012) | -0.003 (0.005) |  |  |
| Ball-Playing Centre-Back | Defend | +0.018 (0.005) * | +0.015 (0.005) * | +0.017 (0.004) * | -0.005 (0.007) | +0.008 (0.004) * | yes | +0.013 (0.003) |
| Centre-Back | Defend | +0.002 (0.007) | +0.006 (0.007) | +0.004 (0.005) | +0.002 (0.012) | +0.012 (0.005) * |  |  |
| No-Nonsense Centre-Back | Defend | -0.004 (0.007) | +0.005 (0.007) | +0.001 (0.005) | +0.006 (0.012) | -0.017 (0.005) * |  |  |

**CB (DCL/DCR), out of possession**

| Role | Game's duty | At the game's duty | At duty none | Pooled | None − game's (the role's own) | Study 42 | Holds in both | Both runs weighted |
|---|---|---|---|---|---|---|---|---|
| Centre-Back | Defend | +0.005 (0.004) | -0.001 (0.005) | +0.002 (0.003) | -0.010 (0.007) | +0.004 (0.003) |  |  |
| Covering Centre-Back | Defend | -0.005 (0.005) | +0.004 (0.005) | -0.001 (0.004) | +0.005 (0.009) | -0.005 (0.004) |  |  |
| Stopping Centre-Back | Defend | -0.000 (0.005) | -0.003 (0.005) | -0.002 (0.004) | -0.007 (0.010) | +0.001 (0.004) |  |  |

**DM (DML/DMR), in possession**

| Role | Game's duty | At the game's duty | At duty none | Pooled | None − game's (the role's own) | Study 42 | Holds in both | Both runs weighted |
|---|---|---|---|---|---|---|---|---|
| Box-To-Box Midfielder | Support | +0.021 (0.009) * | +0.014 (0.009) | +0.018 (0.007) * | +0.004 (0.013) | +0.014 (0.006) * | yes | +0.016 (0.005) |
| Box-To-Box Playmaker | Support | +0.011 (0.009) | -0.006 (0.009) | +0.002 (0.007) | -0.006 (0.013) | -0.003 (0.006) |  |  |
| Deep-Lying Playmaker | Support | -0.007 (0.012) | -0.010 (0.012) | -0.009 (0.008) | +0.008 (0.021) | +0.004 (0.008) |  |  |
| Defensive Midfielder | Defend | -0.025 (0.012) * | +0.003 (0.012) | -0.011 (0.009) | +0.039 (0.021) | -0.015 (0.008) * |  |  |
| Half Back | Defend | -0.065 (0.016) * | -0.043 (0.016) * | -0.054 (0.011) * | +0.033 (0.021) | not drawn |  |  |

**DM (MCL/MCR), in possession**

| Role | Game's duty | At the game's duty | At duty none | Pooled | None − game's (the role's own) | Study 42 | Holds in both | Both runs weighted |
|---|---|---|---|---|---|---|---|---|
| Advanced Playmaker | Attack | +0.002 (0.013) | +0.010 (0.013) | +0.006 (0.009) | +0.007 (0.020) | -0.001 (0.009) |  |  |
| Attacking Midfielder | Attack | +0.002 (0.009) | +0.025 (0.009) * | +0.014 (0.006) * | +0.021 (0.011) | -0.006 (0.006) |  |  |
| Central Midfielder | Support | -0.009 (0.012) | +0.001 (0.013) | -0.004 (0.009) | +0.009 (0.020) | +0.009 (0.009) |  |  |
| Channel Midfielder | Attack | -0.009 (0.009) | -0.007 (0.009) | -0.008 (0.006) | +0.001 (0.011) | +0.020 (0.006) * |  |  |
| Midfield Playmaker | Support | +0.013 (0.012) | -0.019 (0.013) | -0.003 (0.009) | -0.034 (0.020) | -0.009 (0.009) |  |  |
| Wide Central Midfielder | Support | +0.001 (0.013) | -0.010 (0.013) | -0.005 (0.009) | -0.012 (0.020) | -0.013 (0.009) |  |  |

**DM (MCR), out of possession**

| Role | Game's duty | At the game's duty | At duty none | Pooled | None − game's (the role's own) | Study 42 | Holds in both | Both runs weighted |
|---|---|---|---|---|---|---|---|---|
| Central Midfielder | Support | +0.020 (0.014) | -0.003 (0.014) | +0.009 (0.010) | -0.006 (0.026) | +0.018 (0.008) * |  |  |
| Pressing Central Midfielder | Attack | +0.009 (0.011) | +0.002 (0.011) | +0.006 (0.008) | +0.011 (0.015) | +0.013 (0.007) |  |  |
| Screening Central Midfielder | Defend | -0.029 (0.014) * | +0.000 (0.014) | -0.015 (0.010) | +0.047 (0.026) | -0.031 (0.008) * |  |  |
| Wide Covering Central Midfielder | Support | +0.040 (0.020) * | +0.003 (0.020) | +0.022 (0.014) | -0.020 (0.025) | not drawn |  |  |

**DM (DMC/DML/DMR), out of possession**

| Role | Game's duty | At the game's duty | At duty none | Pooled | None − game's (the role's own) | Study 42 | Holds in both | Both runs weighted |
|---|---|---|---|---|---|---|---|---|
| Defensive Midfielder | Defend | +0.017 (0.006) * | +0.002 (0.006) | +0.009 (0.004) * | -0.018 (0.008) * | +0.007 (0.004) |  |  |
| Dropping Defensive Midfielder | Defend | -0.005 (0.008) | -0.000 (0.008) | -0.003 (0.006) | +0.001 (0.013) | -0.015 (0.005) * |  |  |
| Pressing Defensive Midfielder | Support | +0.003 (0.010) | +0.007 (0.010) | +0.005 (0.007) | +0.001 (0.018) | +0.010 (0.007) |  |  |
| Screening Defensive Midfielder | Defend | -0.015 (0.008) | -0.009 (0.008) | -0.012 (0.006) * | +0.003 (0.013) | -0.002 (0.006) |  |  |
| Wide Covering Defensive Midfielder | Defend | -0.011 (0.014) | -0.000 (0.013) | -0.006 (0.009) | +0.008 (0.018) | not drawn |  |  |

**FB (DL/DR), in possession**

| Role | Game's duty | At the game's duty | At duty none | Pooled | None − game's (the role's own) | Study 42 | Holds in both | Both runs weighted |
|---|---|---|---|---|---|---|---|---|
| Full-Back | Support | -0.008 (0.008) | -0.019 (0.008) * | -0.013 (0.006) * | -0.002 (0.013) | -0.008 (0.006) |  |  |
| Inside Full-Back | Defend | -0.023 (0.008) * | -0.006 (0.008) | -0.015 (0.006) * | +0.026 (0.013) | -0.004 (0.006) |  |  |
| Inside Wing-Back | Defend | -0.002 (0.008) | +0.006 (0.008) | +0.002 (0.006) | +0.016 (0.013) | +0.001 (0.006) |  |  |
| Playmaking Wing-Back | Support | +0.015 (0.008) | +0.021 (0.008) * | +0.018 (0.006) * | +0.015 (0.013) | +0.004 (0.006) |  |  |
| Wing-Back | Support | +0.019 (0.005) * | -0.003 (0.005) | +0.008 (0.004) * | -0.013 (0.007) | +0.007 (0.004) |  |  |

**FB (DL/DR), out of possession**

| Role | Game's duty | At the game's duty | At duty none | Pooled | None − game's (the role's own) | Study 42 | Holds in both | Both runs weighted |
|---|---|---|---|---|---|---|---|---|
| Full-Back | Defend | +0.005 (0.004) | -0.000 (0.004) | +0.003 (0.003) | -0.012 (0.007) | +0.008 (0.003) * |  |  |
| Holding Full-Back | Defend | -0.004 (0.005) | -0.007 (0.005) | -0.006 (0.004) | -0.010 (0.009) | -0.014 (0.004) * |  |  |
| Pressing Full-Back | Support | -0.002 (0.005) | +0.008 (0.005) | +0.003 (0.004) | +0.003 (0.009) | +0.006 (0.004) |  |  |

**ST (ST/STL/STR), in possession**

| Role | Game's duty | At the game's duty | At duty none | Pooled | None − game's (the role's own) | Study 42 | Holds in both | Both runs weighted |
|---|---|---|---|---|---|---|---|---|
| Centre Forward | Attack | +0.021 (0.008) * | +0.026 (0.008) * | +0.024 (0.006) * | +0.002 (0.011) | +0.008 (0.006) |  |  |
| Channel Forward | Attack | +0.001 (0.008) | +0.010 (0.008) | +0.005 (0.006) | +0.006 (0.011) | +0.016 (0.006) * |  |  |
| Deep-Lying Forward | Attack | +0.007 (0.011) | -0.006 (0.011) | +0.000 (0.008) | -0.017 (0.017) | -0.001 (0.008) |  |  |
| False Nine | Attack | -0.025 (0.011) * | -0.010 (0.011) | -0.017 (0.007) * | +0.012 (0.017) | -0.021 (0.008) * | yes | -0.019 (0.005) |
| Poacher | Attack | -0.002 (0.008) | -0.008 (0.008) | -0.005 (0.006) | -0.009 (0.012) | +0.022 (0.006) * |  |  |
| Target Forward | Attack | -0.001 (0.010) | -0.012 (0.011) | -0.007 (0.007) | -0.014 (0.017) | -0.024 (0.008) * |  |  |

**ST (ST/STL/STR), out of possession**

| Role | Game's duty | At the game's duty | At duty none | Pooled | None − game's (the role's own) | Study 42 | Holds in both | Both runs weighted |
|---|---|---|---|---|---|---|---|---|
| Central Outlet Centre Forward | Attack | +0.007 (0.007) | -0.006 (0.007) | +0.001 (0.005) | -0.014 (0.012) | +0.006 (0.005) |  |  |
| Centre Forward | Support | -0.004 (0.006) | +0.005 (0.006) | +0.000 (0.004) | +0.009 (0.008) | +0.002 (0.004) |  |  |
| Splitting Outlet Centre Forward | Attack | -0.009 (0.009) | +0.001 (0.009) | -0.004 (0.006) | +0.010 (0.015) | -0.005 (0.007) |  |  |
| Tracking Centre Forward | Defend | +0.006 (0.007) | -0.000 (0.007) | +0.003 (0.005) | -0.006 (0.011) | -0.003 (0.005) |  |  |

## What was measured

- **Matches:** Study 37's 19 saved matches, everyone fit, the men as saved, the saved tactic otherwise, the assistant
  managing.
- **Replays:** 23,974 with results, each on its own fresh seed (5001 and up; Study 42 used other seeds).
- **Roles:** at each outfield slot, in each phase, the saved role half the time, otherwise another the game allows
  there (Study 42's draw). The three roles Study 42 left out were drawn: Half Back, Wide Covering Central Midfielder,
  Wide Covering Defensive Midfielder.
- **Duties:** each cell's duty was the game's own for the role half the time, otherwise 0 ("none", Study 42's). The
  design asked for duties to be drawn where the game allows more than one, but FM27 allows one (Part 0).
- **Player instructions:** those the new role and duty do not allow were reset.
- **Fit:** one regression with a constant per saved match, a term for each role at each slot group and phase, and for
  each role a term for duty none.
- **Pilot:** 300 configurations, each against the unchanged match on the same seed. Roles and duties reached the
  engine as drawn, and every changed configuration played differently.

## Caveats

- **One squad and one tactic family.** The effects are this tactic's.
- **Why only a third of Study 42's effects hold:**
  - Across the 59 roles in both runs the two disagree a little more than chance allows: sum of squared differences
    in SE 79 against 59 ± 11. Five roles differ by 2 SE or more (about 3 by chance).
  - Duty is not the reason: the disagreement is as large at duty none, Study 42's own duty.
  - One possible reason is that Study 42 also replaced a third of the men at random, while here the men are as saved.
    A role's effect may depend on who plays it.
  - With 59 roles and |t| ≥ 2, each run also gives about 3 false hits.
- **Duty:** "none" is not something a user's tactic carries; it was drawn only to measure what Study 42's setting did.
  That the two play alike here does not show the game ignores duty.

## Not answered

- Whether a role's effect depends on the man who plays it. Study 42's files have both roles and men varied, and a fit
  with role × attribute terms could say.
- Roles on other tactics and squads.

**History:** 3 December 2026: first version.
