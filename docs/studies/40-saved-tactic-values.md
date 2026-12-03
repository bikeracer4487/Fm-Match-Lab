# Study 40: what each attribute is worth in each slot of the saved tactic

**Status:** done, 2 December 2026, FM27 27.1.1.
- **Run:** 39,960 random replays.
- **Design:** the lineup app wrote it (its `2026-12-02-fm27-attribute-values-in-the-saved-tactic-lab-study-design.md`).

**Question.** On the owner's two saves, with the tactic and roles he plays, what is one level of each attribute worth
for each slot? This is Study 13b again, on real squads and the saved tactic instead of a synthetic squad and a preset.

**In short:**
- **The same order as Study 13b and the forum:**
  - Pace, Acceleration, Jumping Reach, Stamina, Anticipation lead;
  - the correlations are 0.86 with 13b by group and 0.94 with the forum's four-tactic weights.
- **Pace and Stamina are worth more here** for wingers, full backs and midfielders than on 13b's Gegenpress. Centre backs gain less from Jumping Reach and Anticipation.
- **Against the app's emphasis, on the app's own footing** (each value ÷ the team's × the position's overall level):
  - the striker and the full backs (D (L)/D (R)) agree, within 1 SE;
  - the defensive midfielder wants less Jumping Reach (about 0.2 against 1.0) and Acceleration (about 1.1 against 1.5);
  - the centre back wants less Stamina (0.45 against 1.0);
  - the wide attacking midfielders want more Stamina than FM26's tables give (1.42 against 0.69).
- **No bend** within ±4 levels of the players' own values.
- **The weaker foot:** nothing measurable, by group or flank.
- **Expected points cannot see the goalkeeper's shot-stopping or finishing.**
  - **The goalkeeper, on real points:** Agility 0.63 a season, Reflexes 0.47, Aerial Reach 0.23. These are close to the app's table.
  - **The striker's Finishing, on real points:** 0.23.

## Design

- **Matches:** Study 37's 19 saved matches from the two saves.
  - The squads are as saved.
  - Every player is at full fitness, with 0 jadedness.
  - The saved tactic is used, and the assistant manages.
- **The draw:**
  - Every attribute of every starter, the hidden ones and the weaker foot among them, moves −4, 0 or +4 levels at random in every replay.
  - The goalkeeping attributes move for the goalkeeper only.
  - That is 60 fields a player.
- **Size:** 40,000 configurations, each on its own seed, with a constant per saved match.
- **Pilot (passed):**
  - Every change was accepted.
  - Six fabricated effects of ±0.010 xPts a game were recovered within 3.5 SE.
- **Groups, by slot:**
  - full backs (38 slots), centre backs (38), wide attacking midfielders (38), strikers (30);
  - the first layout's two midfielders, MC in possession and DM out (22);
  - the second layout's DM, DM/MC and AMC/MC (8 each);
  - the goalkeeper (19).

## Results

**The team's value per season** (38 matches, one level, one outfield player; SE about 0.010):

| Attribute | Value | Attribute | Value |
|---|---|---|---|
| Pace | 0.22 | Dribbling | 0.06 |
| Acceleration | 0.19 | Pressure | 0.05 |
| Jumping Reach | 0.14 | Concentration | 0.04 |
| Stamina | 0.14 | Composure | 0.04 |
| Anticipation | 0.08 | Vision | 0.03 |
| Balance | 0.06 | Dirtiness | −0.03 |

**By group, Pace / Acceleration / Jumping Reach / Stamina, a season:**

| Group | Pace | Acceleration | Jumping Reach | Stamina |
|---|---|---|---|---|
| ST | 0.28 | 0.21 | 0.24 | 0.14 |
| W | 0.27 | 0.20 | 0.08 | 0.20 |
| FB | 0.23 | 0.17 | 0.15 | 0.16 |
| CB | 0.13 | 0.20 | 0.23 | 0.06 |
| MC/DM | 0.22 | 0.19 | 0.03 | 0.17 |

**One level on every attribute** of one player, a season of expected points:
- ST 1.45, W 1.38, FB 1.16, CB 1.06, MC/DM 0.76 (SE 0.14-0.18);
- the goalkeeper 0.30 expected, but 1.7 real points (SE 0.6).

**The ends of the pitch:**
- attackers' pace, stamina and jumping work on goals scored;
- defenders' acceleration and pace work on goals conceded: Acceleration in a centre back −0.30 xG against a season (t −12).

**The bend:** per level from −4 to 0 against 0 to +4, no difference reaches |t| 2. Pace leans a little toward less gain
upward (0.25 against 0.20, t 1.6).

## Interpretation

- **The app's rating has the right attributes in the right order.**
- **Its position emphasis agrees for the striker and the full backs.** For this tactic it needs:
  - less Jumping Reach and Acceleration for the defensive midfielder;
  - less Stamina for the centre back;
  - more Stamina for the wide attacking midfielders.
- **The app's points table** (`resultsWorthRules`) is twice the measured value for the striker and close elsewhere.

## Caveats

- **Two saves, one tactic each.**
- **Every attribute moves at once.**
- **±4 levels around values that are mostly 9-14.**
- **Three midfield groups have only 8 slots each.**
- **Expected points from xG miss finishing and goalkeeping.** Real points are about three times noisier.

## Findings for the app

`docs/app-findings/2026-12-02-saved-tactic-values.md`. Its data files are `runs/study40-tactic-values/squads.json` and
`configs.jsonl`.

## Reproduce

```sh
P=port/validation/study40_saved_tactic_values.py
.venv/bin/python $P build runs/study40-tactic-values --configs 40000   # Study 37's 19 matches
.venv/bin/python $P pilot runs/study40-tactic-values --workers 6       # must print PILOT PASS
.venv/bin/python $P run runs/study40-tactic-values --workers 6 && .venv/bin/python $P report runs/study40-tactic-values
```

**History:** 3 December 2026: the comparison with the app's emphasis corrected. The first version set raw ratios
(group ÷ team) against the app's multipliers, which divide by the position's overall level first and leave cells
within a margin at 1. It also set the full backs against the app's WB, not D (L)/D (R). The striker and full-back
suggestions are withdrawn; the DM's differences are Jumping Reach and Acceleration.
