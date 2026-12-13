# Study 42: does a player's fit to his role matter?

**Status:** done, 3 December 2026, FM27 27.1.1. 23,968 random replays.
- **Rerun:** Study 45, Part C (`45-roles-and-duties.md`) repeated the role draw at the game's duties. 6 of the 18
  role effects at |t| ≥ 2 here hold; Poacher, Channel Forward, Target Forward, Channel Midfielder and No-Nonsense
  Centre-Back do not.

**Question.** Until 3 December the lineup app gave the role score 30% of every outfield rating (`roleShare`, a
derived number). Its own scoring of Studies 38 and 40 then put the share at 0.04-0.08, and it moved to 0.05.

This study measures the share directly. The roles in the saved tactic and the men in its slots were changed at random.
The results were then set against the app's own position and role scores for the man in each slot.

**In short:**
- **A man's fit to his role is worth about 5% of a rating** once the roles themselves are accounted for.
  - The implied role share is 0.06 (SE 0.04), with the role score at t 1.3.
  - That agrees with the app's new 0.05 and is well below its old 0.30.
- **The role itself matters more than the man's fit to it.**
  - Choosing between the roles the game allows at a slot moves the result by up to about 0.05 expected points a game for
    one slot, whoever plays it.
  - Example at striker, in possession: Poacher +0.022 and Channel Forward +0.016 against Target Forward −0.024 and False
    Nine −0.021, each against the mean of the striker roles.
  - Without that correction, the role score looks bigger (share 0.14, SE 0.04), because men tend to score well in
    the roles that do well anyway.
- **It makes no difference whether the role or the man changed.** A role-score point counts the same either way:
  +0.0002 (SE 0.0006) beside the total.
- **The app's position score is on the right scale.** One point of it in one slot is worth 0.0062 expected points a
  game (SE 0.0005). That is 5.4 points for each point on every attribute (0.0338 ÷ 0.0062), near the 5.26 of
  straight-line scaling.

## Design

- **Matches:** Study 37's 19 saved matches.
  - The squads, the saved tactic and the opponents are as saved, and the assistant manages.
  - Every player of the team is at 100% condition and sharpness, with 0 jadedness.
- **One configuration per replay,** each on its own seed. For each of the ten outfield slots, independently:
  - **in-possession role:** the saved one half the time, otherwise one of the others the game allows at that slot
    (evenly);
  - **out-of-possession role:** drawn the same way, separately;
  - **the man:** the saved one two thirds of the time. Otherwise another squad member's whole record (attributes,
    profile, ratings, feet) is copied in, as in Study 38's "both" arm.
- **A changed role:**
  - takes duty bits 0 ("none"; the lab's editor calls it the default duty). Study 45 found that FM27 gives each role one
    duty and that no game-written tactic has duty 0; Study 45, Part C, reruns the role effects at the game's duties;
  - keeps the slot's player instructions that the new role allows, as the game does;
  - the other instructions go back to the default.
- **Draws per configuration:** on average 5.0 in-possession roles, 5.0 out-of-possession roles and 3.3 men changed.
- **The app's scores:** from the app's LineupEngine at commit 7228d6b, through the lab's harness (`private/app_select`,
  `app-roles`). For each man, slot and role, the harness gives:
  - his position score in each phase;
  - his role score.
  - Phases are weighted as the app weights them.
- **Fits:** one regression with a constant per saved match.
  - The changes in the slots' summed position score and summed role score.
  - Study 35's familiarity rule, for the man moved.
  - In the "roles" fit, a dummy for each role at each slot group and phase. It takes out what a role does whoever plays it.
  - The implied role share is b_role ÷ (b_position + b_role).
- **Roles not drawn:** the lab's labels for three roles did not match the app's catalogue, so the harness could not
  score them: Half Back (in possession, DM), Wide Covering Central Midfielder (out of possession, M(C)) and Wide Covering
  Defensive Midfielder (out of possession, DM). The app's spellings are the game's own; the lab's labels ("Half-Back",
  "Wide Cover …") came from its own spelling of the game's role ids (corrected by Study 45, Part 0).
- **Pilot (passed):**
  - 120 role cells read back from the engine's own tactical slots, with 0 mismatches;
  - 100% of replays gave results;
  - 300 of 300 configurations played differently from the unchanged match.
- **The run:** 23,968 of 24,000 configurations gave results. The engine rejected the other 32, which were skipped.

## Results

**The app's scores against the results** (xPts a game per score point, summed over the slots; SE in brackets):

| Fit | Position score | Role score | t (role) | Implied role share | Familiarity rule (slope) |
|---|---|---|---|---|---|
| without role dummies | +0.0058 (0.0005) | +0.0009 (0.0003) | +3.7 | 0.14 (0.04) | 0.18 (0.07) |
| **with role dummies** | +0.0062 (0.0005) | +0.0004 (0.0003) | +1.3 | **0.06 (0.04)** | 0.27 (0.07) |
| with dummies, and the role change apart | +0.0062 (0.0005) | +0.0003 (0.0003) | +1.1 | 0.05 (0.04) | 0.28 (0.08) |

- **The familiarity rule** is Study 35's predicted cost for a man moved out of his group, fitted beside the app's
  position score. Its slope (0.27, against 0.62 alone in Study 38) is what the position score leaves out. The app
  charges it separately through `familiarityCost`.
- **The scale.**
  - A role score 10 points better in one slot is worth about 0.004 expected points a game, 0.17 a season.
  - A position score 10 points better is worth 0.062, 2.9 a season.

**Goals** (fit without role dummies): the role score works on goals against. It is −0.0013 xG against a point
(SE 0.0003) and +0.0002 xG for (SE 0.0003). The position score works on both ends: +0.0075 xG for and −0.0034 xG
against.

**What each role does at each slot group, whoever plays it** (xPts a game for one slot, against the mean of the
roles drawn there). Only roles with |t| ≥ 2 are listed; the full list is in `runs/study42-role-fit/report.md`.

| Slot group, phase | Better than the group's mean | Worse than the group's mean |
|---|---|---|
| ST, in possession | Poacher +0.022 (0.006), Channel Forward +0.016 (0.006) | Target Forward −0.024 (0.008), False Nine −0.021 (0.008) |
| DM, in possession | Channel Midfielder +0.020 (0.006), Box-to-Box Midfielder +0.014 (0.006) | Defensive Midfielder −0.015 (0.008) |
| DM, out of possession | Central Midfielder +0.018 (0.008) | Screening Central Midfielder −0.031 (0.008), Dropping Defensive Midfielder −0.015 (0.005) |
| AM, out of possession | Tracking Winger +0.012 (0.004), Winger +0.010 (0.004) | Inside Outlet Winger −0.015 (0.005) |
| CB, in possession | Centre-Back +0.012 (0.005), Ball-Playing Centre-Back +0.008 (0.004) | No-Nonsense Centre-Back −0.017 (0.005) |
| FB, out of possession | Full-Back +0.008 (0.003) | Holding Full-Back −0.014 (0.004) |

59 role effects were estimated, so about 3 would pass |t| ≥ 2 by chance; 18 did.

## Interpretation

- **For the app's rating:** the role score is a tie-breaker, as Study 41 found in play. There, 0.08 and 0.30 picked
  different elevens half the time with the same results. The app's move to 0.05 is right, and three estimates now
  agree: this study's 0.06, and the app's own scoring of Study 38 (0.08) and Study 40 (0.04).
- **For role advice:** the role matters more than the man's fit to it.
  - Which role a slot plays moves the result by up to 0.03-0.05 a game for one slot, about 1.5-2 points a season.
  - A man's fit to his role is worth much less: about 0.004 a game for 10 points of role score.
  - Advice that picks a role for a player should look first at what the role does in the tactic.
- **Mechanism:** a man suited to his role defends better (fewer xG against), but the gain is small. The position score
  (how good he is at the position) acts on chances made and conceded.

## Caveats

- **One squad and its saved tactic.**
  - The role effects are for this tactic, these men and a changed role at duty 0 ("none"), which the game never uses (Study 45).
  - The slot's other instructions were reset where the new role does not allow them.
  - A role's effect may change with the rest of the tactic.
- **Fitness 100% throughout.**
- **The app's scores at commit 7228d6b.** The app has since changed its role share and four emphasis cells (3 December);
  the scores here are the older ones.
- **Three roles were not drawn** because of the spelling differences above.
- **Role effects are one study's,** with 18 of 59 at |t| ≥ 2. Rerun a chosen few on more seeds before relying on
  any one of them.

## Findings for the app

`docs/app-findings/2026-12-03-role-fit.md`.

**Data for the app's own scoring** (not committed):
- `runs/study42-role-fit/configs.jsonl`: each configuration's man, in-possession role and out-of-possession role per
  place, with the results.
- `runs/study42-role-fit/roles_input.json`: the players and slots.
- `runs/study42-role-fit/role_scores.json`: the app's scores.

## Reproduce

```sh
P=port/validation/study42_role_fit.py
# needs private/app_select (the app's LineupEngine at the commit in ENGINE_COMMIT, with the app-roles harness)
.venv/bin/python $P build runs/study42-role-fit --configs 24000
.venv/bin/python $P pilot runs/study42-role-fit --workers 6   # must print PILOT PASS
.venv/bin/python $P run runs/study42-role-fit --workers 10 && .venv/bin/python $P report runs/study42-role-fit
```
