# Study 45: the game's roles and duties, and the choice of role again

**Status:** done, 3 December 2026, FM27 27.1.1. Part 0 no replays; Part C 23,974 replays.
- **Design:** the lineup app's repository (`docs/superpowers/specs/2026-12-03-fm27-familiarity-cost-size-in-play-lab-study-design.md`,
  sections 3 and 6), with the duty draw changed after Part 0 (below).

**Question.**
- What does the game call each role, where does it allow it, and which duties does it allow for each?
- Which of Study 42's role effects hold a second time, with each role at a duty the game gives it?

**In short (Part 0):**
- **The app's role names are the game's.** All 79 roles in the app's `fm27_roles.json` are spelled as the game's
  English text spells them: "Half Back", "Wide Covering Central Midfielder", "Box-To-Box Midfielder",
  "Line-Holding Goalkeeper". Study 42 said three differed; the lab's labels were wrong, not the app's.
- **FM27 gives each role one duty.** In 4,356 role cells written by the game (90 installed presets, 54 saved
  matches, both sides), each of the 73 roles seen always carries the same duty.
  - Examples: Wing-Back Support, Inside Wing-Back Defend, Channel Midfielder Attack; out of possession, Wing-Back
    Defend, Pressing Central Midfielder Attack, Sweeper Keeper Attack.
  - The duty bits Defend (Stopper), Defend (Covering) and Float never appear.
- **Study 42 played every changed role at duty 0 ("none"),** which no game-written tactic has. Part C measures
  what that did.

**In short (Part C):**
- **Six of Study 42's 18 role effects hold** (same sign, |t| ≥ 2 in both runs). Both runs weighted, xPts a game for one
  slot:
  - Ball-Playing Centre-Back +0.013 (SE 0.003);
  - Box-to-Box Midfielder at DM +0.016 (0.005);
  - False Nine −0.019 (0.005);
  - out of possession on the wings: Tracking Winger +0.012 (0.003), Winger +0.009 (0.003), Inside Outlet Winger
    −0.018 (0.003).
- **Twelve do not,** among them Study 42's striker Poacher (+0.022 → −0.005), Target Forward (−0.024 → −0.007), Channel
  Midfielder (+0.020 → −0.008) and No-Nonsense Centre-Back (−0.017 → +0.001).
- **The duty changes nothing measurable.** A role at duty none rather than its own moves by 2 SE or more in 2 of 63
  roles, about what chance gives (3). So duty is not why the runs differ.
- **New here, one run only:** Half Back at DM −0.054 (0.011), Advanced Centre-Back −0.021 (0.005), Centre Forward +0.024
  (0.006).

## Part 0: names, positions and duties (no replays)

- **Names:** read from the game's English language file in place (`languages.fmf`, `english.ltc`). It holds a table
  of role names, string ids 688068-688146: the out-of-possession roles, then the in-possession roles whose names
  differ. The lab's earlier labels came from its own spelling of the game's role ids (`src/catalog_en.py`).
  - A few names appear a second way elsewhere in the game's text: "Box-to-Box Playmaker", "Line-Holding Keeper",
    "Inside forward". The table, which has every role once, is taken as the name.
- **Positions:** the game's own role-eligibility function, called for every role and position by the lab's host. It
  depends on the formation: Wide Centre-Back and Overlapping Centre-Back need three centre backs, the Pressing
  Defensive Midfielder needs other than a single DM.
- **Duties:** the duty bits of every role cell in the 90 tactic presets installed with the game and in the 54 saved
  matches, both sides and both phases. The bit names are the game's (`OPDefendDuty` …, in its metadata).
  - Six roles appear in no game-written tactic: Playmaking Winger, Overlapping Centre-Back, Advanced Centre-Back,
    False Nine, Half Back, and Covering Wide Centre-Back (out of possession). Part C gives them their family's duty.
- **The file:** `docs/app-findings/2026-12-03-role-names-and-duties.md` (every role by phase, with positions, duty
  and the app's spelling).

## Part C: the choice of role again, with duties

**Design.**
- **Matches:** Study 37's 19 saved matches, the men as saved, everyone fit, the saved tactic otherwise, the assistant
  managing. One configuration a replay, each on its own fresh seed (5001 and up).
- **Roles:** at each outfield slot, in each phase separately, the saved role half the time, otherwise another the
  game allows there (Study 42's draw). The three roles Study 42 could not draw are drawn.
- **Duties:** the design asked for each role's duty to be drawn wherever the game allows more than one. Part 0
  found it never does. So each cell's duty is drawn between the two that matter:
  - the game's own duty for the role, half the time;
  - duty 0 ("none"), Study 42's, half the time.
  - This measures each role at the duty the game gives it, which is what a user's tactic carries. It also measures
    what Study 42's duty did to each role.
- **Player instructions:** those the new role and duty do not allow go back to the default (Study 42's rule).
- **Fit:** one regression with a constant per saved match; a term for each role at each slot group and phase; and for
  each role a term for duty 0 rather than the game's.
- **Pilot** (300 configurations, each with the unchanged match on the same seed; passed):
  - roles and duties in the engine's slots as drawn (6 configurations, 120 cells, 0 mismatches);
  - results for 100%;
  - every changed configuration played differently from the unchanged match on its seed (300 of 300).

**Results.**
- **Fit:** 23,974 replays, 126 terms.
- **Families:** a role is compared only with the roles that share its places. In these tactics the wingers' roles at
  AML/AMR and the central roles at AMC are separate families, as are the DM and central-midfield roles in the DM group.
  - Each match fixes how many places each family has, so the match constants absorb a family's mean.
  - Study 42's figures were already within families: its fit set each family's mean to zero.
  - The first report of this run compared across families. Its standard errors were meaningless (0.000, 12,089), and
    it was redone.
- **Holds in both runs:** 6 of the 59 roles drawn in both. The other 12 of Study 42's 18 at |t| ≥ 2 shrink or flip.
- **The two runs disagree a little more than chance allows:** sum of squared differences in SE 79 against 59 ± 11, with
  five roles 2.5 to 3.1 SE apart.
  - The disagreement is no smaller at duty none, Study 42's setting, so duty does not explain it.
  - Study 42 also replaced a third of the men at random. A role's effect may depend on who plays it.
- **Duty:** sum of t² over the 63 duty terms 73.6, against 63 ± 11.
  - The two at |t| ≥ 2: Screening Central Midfielder at the AM place out of possession, +0.080 (0.025) better at duty
    none; Defensive Midfielder out of possession, −0.018 (0.008).
- **The full table** (each role at its game duty, at none, pooled, the duty difference, Study 42, holds, weighted):
  `docs/app-findings/2026-12-03-role-choice-duties.md` and `runs/study45-role-choice/report.md`.
- **`runs/study45-role-choice/configs.jsonl`:** for the app's own scoring, each configuration's places with man,
  roles and duties by the game's names, and the results. Men are numbered as in Study 42's `roles_input.json`.

## Reproduce

```sh
Q=port/validation/study45_roles.py
.venv/bin/python $Q names docs/app-findings/2026-12-03-role-names-and-duties.md    # Part 0
.venv/bin/python $Q build runs/study45-role-choice --configs 24000 --pilot 300
.venv/bin/python $Q pilot runs/study45-role-choice --workers 10
.venv/bin/python $Q run runs/study45-role-choice --workers 10
.venv/bin/python $Q report runs/study45-role-choice      # report.md, analysis.json, configs.jsonl
```
