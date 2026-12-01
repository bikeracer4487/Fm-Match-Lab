# Study 31 (Part A): one player's condition and sharpness, random design on saved matches — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A resumable study script that replays the user's saved matches with every starter's kick-off condition,
sharpness and attributes drawn at random, then fits one regression giving the cost of one player at each condition and
sharpness level, by position, plus the attribute exchange rate and the quality interaction.

**Architecture:** One script, `port/validation/study31_player_condition.py`, in the shape of
`port/validation/random_study.py` (build → pilot → run → report) but on the user's saved matches instead of synthetic
squads. Build edits each match's default scenario through the app's own validator and encoder (as `scripts/study.py`
`edit_scenario` does), writes one scenario file per configuration and a `design.json`; `overnight.run` plays them;
report reads `results.jsonl` and fits ordinary least squares with a constant per saved match
(`random_study.regress`).

**Tech Stack:** Python 3.12 standard library for build, pilot and run; numpy for the analysis only (already optional in
`requirements.txt`). The engine host `private/engine/fm27_native/fm27_mac_host`.

**Spec:** `~/Github/fm26-lineup-optimizer/docs/superpowers/specs/2026-11-30-fm27-condition-sharpness-lab-study-design.md`
(Part A, sections 3, 5 and 8). Parts B (whole-squad checks, existing `scripts/study.py`) and C (the swap) are not in
this plan.

## Global Constraints

- Levels and chances, per starter, drawn independently:
  - condition 100 (1/2); 90, 85, 80, 70, 60 (1/10 each);
  - sharpness 100 (1/2); 90, 75, 60, 50, 35 (1/10 each), written to both `sharpness` and `sharpness_secondary`;
  - every attribute +3 (1/4), unchanged (1/2), −3 (1/4) in-game points, held within 1 to 20 (stored ×5: 5 to 100).
- Starters at level 100 are set to 100 explicitly (10000), whatever the saved value. Substitutes are set to 100
  condition and sharpness and are never randomised; their attributes are unchanged. The opponent is unchanged.
- The tested side's in-match management is `assistant` in every replay.
- Position groups: GK, FB, CB, DM, AM, ST (`random_study.GROUP_OF` over `neutral_study.position_group` of the
  in-possession slot). "Outfield" = the five non-GK groups.
- Attributes shifted: the 54 catalogue attributes minus `LeftFoot`, `RightFoot` and the hidden ones
  (`Consistency`, `Dirtiness`, `ImportantMatches`, `InjuryProneness`, `Versatility`); outfield players skip
  `random_study.GK_ONLY`. The shift set must match the attributes the lineup app's rating uses (spec step 4); keep it
  in one constant, `HIDDEN`, so it can be changed in one place.
- Default sizes: 15,000 configurations, pilot = the first 2,000. Each configuration plays once on its own seed.
- Outputs only in the git-ignored `runs/` (or another folder outside the repository). No club, player or manager
  names from the save in tracked files, tests or this plan's code comments.
- Each script starts with a docstring saying what it does and how to run it; compact style as in
  `random_study.py`; English only. Pass absolute paths to the host.
- `.venv/bin/python -m unittest discover tests` passes before every commit. Commit locally; push only when the user
  asks.

## Review Focus

1. **Too few or unsuitable matches.** Friendlies, or fewer than 10 different fixtures (two files of the same fixture
   count once). Build must list the matches it uses, accept `--exclude` substrings, and warn below 10 different
   fixtures (key: competition folder, home, away). Test in Task 1.
2. **Rebuilding into a folder that already has results.** The configuration-to-match mapping changes when the match
   list changes, so old results would be joined to the wrong design. Build refuses if `results.jsonl` exists. Test
   in Task 1.
3. **Saved sharpness below 100 at the "100%" level.** Saved players often start below 100 (the sample match has a
   starter at 75.65% sharpness). Level 100 must write 10000, not keep the saved value. Test in Task 1.
4. **Matches the host rejects or never finishes.** `overnight.run` skips them; the analysis must use only the
   configurations that have results and never index the design by position. Test in Task 3.
5. **Clamped attributes.** A player at 20 cannot go +3, so the regressor is the realised mean shift, not the drawn
   sign. Test in Task 1.

---

### Task 1: Design draw, scenario edit and build

**Files:**
- Create: `port/validation/study31_player_condition.py`
- Create: `tests/test_study31.py`

**Interfaces:**
- Produces, in `study31_player_condition.py`:
  - constants `CONDITION = (90, 85, 80, 70, 60)`, `SHARPNESS = (90, 75, 60, 50, 35)`, `STEP = 3`,
    `HIDDEN = {'Consistency', 'Dirtiness', 'ImportantMatches', 'InjuryProneness', 'Versatility'}`,
    `OUTFIELD = ('FB', 'CB', 'DM', 'AM', 'ST')`
  - `draw(rng: random.Random, n: int = 11) -> dict` with keys `cond`, `sharp`, `sign` (lists of `n` ints; sign in
    −1/0/+1)
  - `attribute_fields() -> list[tuple[str, int]]` (label, attribute id), from `study.attribute_ids()`
  - `apply_config(base: dict, side: int, xi: list[tuple[int, str]], cfg: dict, fields: list[tuple[str, int]]) ->
    tuple[dict, list[float]]`: a deep copy of `base` with the changes above, and each starter's realised mean
    attribute shift in in-game points (float, in `xi` order). `xi` = [(roster index, group)] in lineup order. Pure:
    no validator, no I/O.
  - `fixtures(matches: list[dict]) -> int`: the number of different fixtures
  - `build(a)`: writes `OUT/bins/{c}.bin`, `OUT/jobs_all.json`, `OUT/jobs.json`, `OUT/design.json`, `OUT/meta.json`
- `design.json`: `{"configs": [{"c": int, "k": int, "seed": int, "cond": [11], "sharp": [11], "sign": [11],
  "shift": [11 floats]}]}`. `meta.json`: `{"title", "team", "matches": [{"name", "path", "side", "competition",
  "xi": [[roster index, group], ...]}], "configs", "pilot", "control_seeds": 20, "fields": [labels]}`.
- Jobs (format `overnight.run` reads): configuration `['P', f'P|{c}|{k}', path, bin, {}, 1, seed]` with
  `k = c % M` and `seed = c // M + 1` (M = number of matches); control `['P', f'C|{k}', path, control_bin_k, {}, 20]`
  (seeds 1-20), where the control scenario is `apply_config` with every level 100 and every sign 0.

- [ ] **Step 1: Write the failing tests** (`tests/test_study31.py`, `sys.path` as in `tests/test_app.py` plus
  `port/validation` and `scripts`; a synthetic base: two teams of 18 players, each with 69 attributes at 50 (index
  ≥ 15) and `native_profile` `{'condition': 9000, 'sharpness': 7565, 'sharpness_secondary': 7565}`, lineup 0-10,
  roster_size 18, `in_match` `'saved'`)
  - `test_draw_frequencies`: over 20,000 draws × 11, the share of condition 100 is within 0.5 ± 0.01, each other
    condition and sharpness level within 0.1 ± 0.006, sign +1 and −1 each 0.25 ± 0.008, and no value outside the
    allowed levels.
  - `test_level_100_overwrites_saved`: a config with every level 100 and sign 0 gives every starter and substitute
    `condition == sharpness == sharpness_secondary == 10000`, and the opponent's players are identical to the base.
  - `test_levels_written`: starter 3 at condition 70 and sharpness 35 gets 7000 / 3500 / 3500; `in_match` is
    `'assistant'` on the tested side and unchanged on the other.
  - `test_shift_clamped_and_realised`: a starter with one field at 95 and one at 10 and sign +1 gets 100 and 25; with
    fields `[('A', id1), ('B', id2)]` its realised shift is `(1 + 3) / 2 == 2.0`.
  - `test_gk_only_and_outfield`: with a field labelled `Reflexes`, an outfield starter's value is unchanged and the
    GK's moves by the sign × 15.
  - `test_fixtures_counts_duplicates_once`: two files of the same competition/home/away plus one other count 2.
  - `test_build_refuses_existing_results`: `build` on a folder containing `results.jsonl` raises `SystemExit`.
  - `test_attribute_fields` (skip unless `private/catalog.json` exists): 47 fields, none named in `HIDDEN` or the
    feet, every id ≥ 15.

- [ ] **Step 2: Run them and see them fail**

  Run: `.venv/bin/python -m unittest tests.test_study31 -v` — Expected: errors, module not found.

- [ ] **Step 3: Implement** the interfaces above. `build(a)` (`--team`, `--exclude` (repeatable substring of the
  file path), `--configs 15000`, `--pilot 2000`, `--seed 31`): matches from `exec_real.matches(team)` (reads the
  backup, so matches the game has deleted are still there), sorted by path; base per match
  `A.validate_scenario(A.SAVED_MATCHES.open(path).default)` with `A = study.app()`; `xi` from
  `neutral_study.starters` + `random_study.GROUP_OF[neutral_study.position_group(ip)]`; draws from
  `random.Random(a.seed)`; each scenario through `A.encode_scenario(A.validate_scenario(s))`. For the first 50
  configurations, compare the validated scenario's starters with the edited ones and record any difference in
  `meta['problems']` (as `random_study.build` does). Print the matches used, the number of different fixtures, and a
  warning line starting `WARNING:` below 10.

- [ ] **Step 4: Run the tests and see them pass**

  Run: `.venv/bin/python -m unittest tests.test_study31 -v` — Expected: all pass (the catalogue test runs here,
  since set-up has been done).

- [ ] **Step 5: Smoke-build on the real matches**

  Run: `.venv/bin/python port/validation/study31_player_condition.py build runs/study31-smoke --team "Your Club" --exclude Friendly --configs 40 --pilot 20`
  Expected: the match list, `0 validator problems`, 40 bins plus one control bin per match.

- [ ] **Step 6: Commit** — `git add port/validation/study31_player_condition.py tests/test_study31.py`, message
  `Study 31 build: random per-player condition, sharpness and attributes on saved matches`.

### Task 2: Pilot and its checks

**Files:**
- Modify: `port/validation/study31_player_condition.py`
- Modify: `tests/test_study31.py`

**Interfaces:**
- Consumes: Task 1's `design.json`, `meta.json`, jobs.
- Produces:
  - `dump_mismatches(cfg: dict, xi: list, dumped: dict, natural: dict, side: int, fields: list) -> list[str]`:
    `dumped`/`natural` are host input dumps (`--dump-input`); player `profile` indices 15, 16, 17 are condition,
    sharpness, secondary sharpness (0-10000); returns one message per value that differs from what the config asked
    for, and per opponent value that differs from `natural`. Empty list = applied correctly.
  - `differ_share(rows: list[dict]) -> float`: of the configurations played on a control seed (seed ≤ 20), the share
    whose score or xG differs from the control replay of the same match and seed.
  - `pilot(a)` (`--workers 6`): dump check, runs the first `meta['pilot']` configurations plus the control jobs, then
    prints the checks and the noise; exit code 0 only if all pass.

- [ ] **Step 1: Write the failing tests**
  - `test_dump_mismatches_clean`: a dump built from a config's intended values gives `[]`.
  - `test_dump_mismatches_finds_neighbour_change`: the same dump with a second starter's condition also changed gives
    exactly one message naming that player's lineup slot.
  - `test_dump_mismatches_opponent`: an opponent attribute differing from `natural` gives one message.
  - `test_differ_share`: rows for 4 control-seed configurations, one identical to its control, give 0.75.

- [ ] **Step 2: Run them and see them fail** — `.venv/bin/python -m unittest tests.test_study31 -v`.

- [ ] **Step 3: Implement.** `pilot`: (1) for configurations 0, 1, 2, run the host once each with
  `--fixture PATH --scenario-file BIN --dump-input SNAP --inspect-fixture --output LOG` (env as
  `tests/test_integration.py` builds it), plus once without `--scenario-file` for the natural dump; any message from
  `dump_mismatches` fails the pilot. (2) Write `jobs.json` = the first `pilot` configuration jobs + the control jobs,
  `overnight.run(out, workers)`, then restore `jobs.json` from `jobs_all.json`. (3) Pass if results exist for ≥ 98%
  of the pilot configurations and `differ_share ≥ 0.95`. (The noise estimate is added in Task 3, once `fit` exists.)

- [ ] **Step 4: Run the tests and see them pass.**

- [ ] **Step 5: Pilot on the smoke build** —
  `.venv/bin/python port/validation/study31_player_condition.py pilot runs/study31-smoke --workers 6`.
  Expected: dump check `0 mismatches`, about 20 results, `PASS` (the projected error will be large on 20 matches).

- [ ] **Step 6: Commit** — `Study 31 pilot: input-dump check, changed-replay check, projected error`.

### Task 3: Analysis

**Files:**
- Modify: `port/validation/study31_player_condition.py`
- Modify: `tests/test_study31.py`

**Interfaces:**
- Consumes: `results.jsonl` rows from `overnight.run` (`cond` = `P|c|k` or `C|k`, `seed`, `score`, `xg`, `subs`,
  `end`); `random_study.regress(y, Z, S, nsettings) -> (b, se, cov)`; `league.xpts`.
- Produces:
  - `load_rows(out: Path) -> list[dict]`: one per played configuration (controls excluded): `c`, `k`, the design
    entry, and measures `xPts`, `Pts`, `xGD`, `GD`, `GA`, `xGA` for the tested side; `minutes` per starter (sub-off
    minute from `subs` where the starter's roster index is `off`, else `end`).
  - `matrix(rows: list[dict], meta: dict, per_group: bool) -> tuple[ndarray, list[str]]`, columns in this order:
    - `cond{L}|{G}` and `sharp{L}|{G}` for each level L: the number of starters of group G at that level, with G = `OUT`
      and `GK` when `per_group` is False, else each of `OUTFIELD` and `GK`;
    - `attr|{G}` for each of the six groups: the sum of realised shifts of that group's starters;
    - `attr×cond{L}|OUT` and `attr×sharp{L}|OUT`: the sum over outfield starters of shift × [level = L].
  - `fit(rows, meta, measure: str, per_group: bool) -> dict` with `names`, `b`, `se`, `cov` (lists), a constant per
    saved match `k`.
  - `differs(fit_groups: dict, name_level: str) -> dict[str, float]`: for one level (e.g. `cond80`), per outfield group,
    t of (group coefficient − inverse-variance-weighted mean of the five outfield coefficients), from `cov`.
  - `minutes_by_level(rows) -> dict`: for outfield starters whose other factor is 100, the mean minutes and count at
    each condition level and each sharpness level, 100 included.

- [ ] **Step 1: Write the failing tests** (`skipUnless numpy`)
  - `test_fit_recovers_known_effects`: 6,000 synthetic rows from `draw` (random groups from a fixed 11-player xi:
    GK, 2 FB, 2 CB, 2 DM, 2 AM, 2 ST; 5 matches), y = 0.07 × (number of outfield starters at condition 80) × (−1)
    − 0.10 × (number at sharpness 50) + 0.02 × outfield shift sum + match constant + Normal(0, 1) noise, seed fixed:
    the pooled fit's `cond80|OUT` is within 4 se of −0.07, `sharp50|OUT` within 4 se of −0.10, `cond90|OUT` within
    4 se of 0.
  - `test_fit_skips_missing_configs`: deleting every third row still fits, and the fitted `n` equals the rows left.
  - `test_matrix_columns`: the pooled matrix has 2 × 5 × 2 + 6 + 10 = 36 columns; the per-group one
    2 × 5 × 6 + 6 + 10 = 76; one known row's `cond70|OUT` equals its count of outfield starters at 70.
  - `test_minutes_from_subs`: a starter subbed off at 63.0 gets 63.0; one never subbed gets `end`.

- [ ] **Step 2: Run them and see them fail.**

- [ ] **Step 3: Implement** with numpy imported inside the functions (build and run stay standard library).

- [ ] **Step 4: Add the noise estimate to `pilot`**: after the checks, print the residual standard deviation of xPts
  from the pooled `fit` and, for `cond80` in a two-starter group (`per_group` fit, FB), the standard error projected
  to `meta['configs']` as `se_pilot × sqrt(n_pilot / configs)`, with the spec's target 0.02 beside it. Skipped with a
  note if numpy is missing.

- [ ] **Step 5: Run the tests and see them pass**, then rerun the smoke pilot (Task 2, Step 5): it now ends with the
  noise lines.

- [ ] **Step 6: Commit** — `Study 31 analysis: per-level costs by position, attribute value, interaction, minutes`.

### Task 4: Run, report and the lab's index

**Files:**
- Modify: `port/validation/study31_player_condition.py`
- Modify: `AGENTS.md` (the "Where things are" table)
- Modify: `tests/test_study31.py`

**Interfaces:**
- Consumes: Task 3's `load_rows`, `fit`, `differs`, `minutes_by_level`.
- Produces: `run(a)` (`--workers 6`; `jobs.json` = all configuration jobs + control jobs, then `overnight.run`) and
  `report(a)` (`--season-games 46`), writing `OUT/report.md` and `OUT/analysis.json`.

`report.md` sections, every number per game with t in brackets, and per season (× season games) for the main curves:
1. Matches used (competition and venue only, no names), configurations played, unchanged-replay xPts.
2. **Outfield condition curve** and **outfield sharpness curve** (pooled): cost of one starter at each level against
   100, in xPts, Pts and xGD.
3. **Goalkeeper**: the same levels in goals against, xG against and xPts.
4. **Attribute value**: per group, xPts and xGD per +1 in-game point in every attribute for one player.
5. **Does the cost grow with quality?** The ten interaction terms in xPts, with a joint Wald test (`random_study.chi2_sf`).
6. **Per-position curves**: only the (group, level) cells with |`differs`| ≥ 3, else the line "No position differs
   from the pooled curve at |t| ≥ 3."
7. **Minutes**: `minutes_by_level` as a table.
8. **For Part B**: eleven times the one-player cost (ten outfield pooled + the GK term) at condition 90 and 80 and
   sharpness 75 and 50, in points per game and xGD, the units `scripts/study.py report` uses.

- [ ] **Step 1: Write the failing test** `test_report_sections`: `report` on a folder of synthetic `design.json`,
  `meta.json` and `results.jsonl` (300 configurations, from Task 3's generator) writes a `report.md` containing the
  headings `Outfield condition curve`, `Outfield sharpness curve`, `Goalkeeper`, `Attribute value`,
  `Does the cost grow with quality?`, `Per-position curves`, `Minutes`, `For Part B`, and no `nan`.

- [ ] **Step 2: Run it and see it fail.**

- [ ] **Step 3: Implement `run` and `report`**, and add a row to the `AGENTS.md` table:
  `| port/validation/study31_player_condition.py | Study 31: one player's condition and sharpness at random levels on your saved matches (build, pilot, run, report) |`.

- [ ] **Step 4: Run the whole suite** — `.venv/bin/python -m unittest discover tests` — Expected: OK.

- [ ] **Step 5: Report on the smoke run** —
  `.venv/bin/python port/validation/study31_player_condition.py report runs/study31-smoke` — Expected: a report
  (with very wide margins at 20 matches) and no traceback. Then delete `runs/study31-smoke`.

- [ ] **Step 6: Commit** — `Study 31 run and report; listed in AGENTS.md`.

## After the plan (the user's runs, not tasks)

Once at least 10 different league fixtures are backed up:

```sh
.venv/bin/python port/validation/study31_player_condition.py build runs/study31 --team "Your Club" --exclude Friendly
.venv/bin/python port/validation/study31_player_condition.py pilot runs/study31 --workers 6    # ~2,000 replays, ~20 min
.venv/bin/python port/validation/study31_player_condition.py run runs/study31 --workers 6      # ~15,000, ~2.5 h
.venv/bin/python port/validation/study31_player_condition.py report runs/study31
.venv/bin/python scripts/backup_results.py
```
