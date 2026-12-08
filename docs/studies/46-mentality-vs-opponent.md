# Study 46: one fixed mentality, or a mentality sized to the opponent?

**Status:** done, 6 December 2026, FM27 27.1.1. 17,745 replays.

**Question.** The game's coach recommends a mentality per match, apparently from how much stronger or weaker the
opponent is. Is it better to keep one mentality for every match, or to size it to the opponent? If sized, by what?
The user's club is weaker than every opponent this season: some by a lot, some only just.

**In short:**
- **Mentality barely matters, and sizing it to the opponent gains nothing measurable.**
  - Every level from Very defensive to Attacking is within ±0.025 expected points (xPts) a game of the saved
    Positive. That is under 1.2 points a 46-match season, and none of these differences is solid (|t| ≤ 1.6).
  - Very attacking is the one level that costs: −0.043 xPts a game (t −2.7), about 2 points a season. It concedes
    +0.07 xG a game and creates nothing more.
- **No rule for choosing per match beats keeping Positive** when scored on seeds it was not chosen on:
  - the best single level: −0.005 a game (t −0.3);
  - the best level per third of the fixtures by strength gap and venue: +0.004 (t 0.3);
  - even the best level picked fixture by fixture, an upper bound no rule can reach: +0.012 (t 0.9), half a point a
    season.
- **The strength gap does not change which level is best.** Per 10 points of current ability (CA) in the user's
  favour, no level's gain moves by more than 0.018 xPts a game (largest |t| 2.0, Defensive, among 21 estimates). The
  habit of dropping a level away or against much stronger sides has no support here.
- **Mechanism.** Each step down from Positive cuts chances at both ends by about the same amount. Very defensive
  creates 0.19 xG a game less and concedes 0.15 less (both t ≈ −7). The trade is close to even, so the result hardly
  moves.
- **The assistant changing mentality in the match** (Positive at kick-off, raised when behind; what the game does when
  it sims the match, see below) plays the same as Positive held all match: −0.003 a game (t −0.2).

## Why the mentality had to be held

At kick-off the side's mentality is reset to Positive, then raised when the side is not winning. This is the user's
instant-result **match plan**, "Play for the win", stored in every saved match the fixtures are built in (settled
after this study, see below). A replay that only sets the tactic's mentality therefore plays Positive whatever was
set. This is why `optimise.py`'s mentality dimension found nothing.

For this study the host got a research option, `FM27_MAC_HOLD_MENTALITY="side:value"`. Before each engine step it
writes the held value to the side's live tactic; after the step it undoes any change the manager made, and logs how
many it undid (`research_mentality_held`). Substitutions stay with the assistant.

In 66 of the user's own saved matches replayed unchanged, the side kicked off at Positive with Positive in the tactic.
So the reset is invisible in normal play. The AI opponents set their own level before kick-off (Cautious, Balanced,
Positive or Attacking).

**Settled on 7 December.** The user saved one fixture several times under three plans; the saves differ only in the
plan. Replayed unchanged, each kicks off at its plan's level: "Play for the win" Positive, "Go for a big win"
Attacking, "Smash and grab" Very attacking. Set to any other level, the "Play for the win" save goes back to Positive at
minute 0, so the plan, not the tactic, sets the kick-off mentality in instant results. "Play for the win" then steps
up to Attacking around 45' and Very attacking around 75' when not winning, and moves Line of engagement one step
higher at kick-off. The plan also put its own copy of every team instruction back at kick-off, which made most
instruction edits inert on 27.1 until the host was fixed (`port/REPORT.md`, "Match plans undo team-instruction
edits"). This study varied only mentality, held by the host, so its results are unaffected.

## Design

- **Fixtures:** the 74 that `optimise.py --save` builds from the user's current save: 41 opponents of this season, at
  the fixture's venue (38 home, 36 away). Each opponent plays its current players, with its eleven and tactic picked
  and managed in the match by its AI manager.
- **The user's side:** the current squad, the saved tactic (Positive), the assistant making substitutions, and the
  eight tactical familiarity areas held at 70.
- **Strength gap:** the two elevens' average current ability, the user's minus the opponent's. It ranges from −59 to
  0 (median −20): every opponent is stronger.
- **Conditions,** each on the same 30 seeds of every fixture (paired):
  - M1 to M7: the tactic at one mentality, Very defensive to Very attacking, held for the whole match;
  - ASST: the assistant managing mentality as it does in the game.
- **Outcome:** xPts from the match's xG (Poisson), with xG difference, real points, and xG for and against.
- **Policies** are chosen on half of each fixture's seeds and scored on the other half, then the reverse.
- **Pilot and checks (passed):**
  - every held match ended at its held level (0 mismatches);
  - the manager's changes were undone in 15,546 of the 15,689 held matches (the rest: Positive held, nothing to undo);
  - Very defensive and Very attacking played measurably differently from Positive.
- **Coverage:** 99.9% of the 17,760 matches gave results; each fixture has 28-30 seeds under every condition.

## Results

Each condition against Positive held all match, per game; t in brackets.

| Condition | xPts | xG difference | Points | xG for | xG against |
|---|---|---|---|---|---|
| Very defensive | −0.015 (−1.0) | −0.043 (−1.4) | +0.064 (+1.7) | −0.189 (−7.7) | −0.146 (−7.1) |
| Defensive | +0.017 (+1.1) | +0.023 (+0.7) | +0.048 (+1.3) | −0.091 (−3.6) | −0.114 (−5.4) |
| Cautious | +0.014 (+0.9) | +0.025 (+0.8) | +0.039 (+1.1) | −0.045 (−1.8) | −0.070 (−3.4) |
| Balanced | +0.025 (+1.6) | +0.046 (+1.4) | +0.050 (+1.3) | −0.005 (−0.2) | −0.051 (−2.4) |
| Positive (saved) | 0 | 0 | 0 | 0 | 0 |
| Attacking | +0.008 (+0.5) | +0.008 (+0.2) | +0.010 (+0.3) | +0.034 (+1.3) | +0.027 (+1.3) |
| Very attacking | **−0.043 (−2.7)** | −0.076 (−2.3) | −0.026 (−0.7) | −0.003 (−0.1) | **+0.073 (+3.5)** |
| Assistant in the match | −0.003 (−0.2) | −0.006 (−0.3) | −0.035 (−1.3) | +0.023 (+1.4) | +0.029 (+2.1) |

Positive itself scored 1.73 xPts a game over these fixtures.

**By strength gap and venue.** A fit per condition of the gain over Positive on the gap and the venue, with the
fixtures as the units:

| Condition | Gain at an even match, away | Per 10 CA in your favour | Home against away |
|---|---|---|---|
| Very defensive | −0.018 (−0.6) | −0.008 (−0.8) | −0.031 (−1.0) |
| Defensive | +0.005 (+0.2) | −0.018 (−2.0) | −0.058 (−2.1) |
| Cautious | +0.013 (+0.4) | +0.004 (+0.4) | +0.018 (+0.5) |
| Balanced | −0.021 (−0.6) | −0.013 (−1.2) | +0.033 (+1.0) |
| Attacking | −0.026 (−0.9) | −0.008 (−0.9) | +0.032 (+1.1) |
| Very attacking | −0.015 (−0.4) | +0.011 (+1.0) | −0.004 (−0.1) |
| Assistant in the match | +0.001 (+0.1) | +0.002 (+0.3) | +0.003 (+0.2) |

Two of the 21 estimates reach |t| 2, about what chance gives. Read literally, Defensive does slightly better the
stronger the opponent and away from home: the coach's direction. But it is worth +0.04 to +0.05 xPts a game in the third
of the fixtures with the largest gap, it is not confirmed, and the policy scoring below finds nothing usable in it.

**Policies,** scored on seeds they were not chosen on:

| Policy | xPts a game | Against Positive (t) | A 46-match season | Chose |
|---|---|---|---|---|
| Positive always (saved) | 1.732 | 0 | 0 | Positive 74 |
| Best single level always | 1.727 | −0.005 (−0.3) | −0.2 | Attacking in one half, Balanced in the other |
| Best level per third of strength gap × venue | 1.736 | +0.004 (+0.3) | +0.2 | mostly Balanced, Cautious, Positive |
| The assistant in the match | 1.730 | −0.002 (−0.2) | −0.1 | — |
| Best level per fixture (upper bound) | 1.744 | +0.012 (+0.9) | +0.6 | Balanced, Cautious, Defensive about equally |

**xPts a game at each level, by third of the fixtures** (all seeds):

| Gap (CA) | Venue | n | V. def. | Def. | Caut. | Bal. | Pos. | Att. | V. att. | Assistant |
|---|---|---|---|---|---|---|---|---|---|---|
| −59 to −29 | home | 13 | 1.35 | 1.39 | 1.37 | 1.40 | 1.35 | 1.38 | 1.31 | 1.33 |
| −59 to −30 | away | 11 | 1.63 | 1.68 | 1.58 | 1.67 | 1.63 | 1.64 | 1.51 | 1.62 |
| −28 to −15 | home | 12 | 1.67 | 1.69 | 1.71 | 1.71 | 1.67 | 1.69 | 1.65 | 1.72 |
| −24 to −15 | away | 12 | 1.75 | 1.82 | 1.81 | 1.78 | 1.79 | 1.74 | 1.78 | 1.77 |
| −14 to 0 | home | 13 | 1.89 | 1.88 | 1.98 | 2.01 | 1.97 | 1.99 | 1.89 | 1.94 |
| −14 to 0 | away | 13 | 2.01 | 2.02 | 2.00 | 1.97 | 1.97 | 1.98 | 1.96 | 1.98 |

Within a row the levels differ by about 0.1 at most, which is the noise of a dozen fixtures. The gap itself matters
far more: about 0.6 xPts a game from the largest to the smallest third.

**The opponents** kicked off at Positive in every replay and changed mentality about 2.8 times a match. Neither
depended on the user's mentality.

## What it means for the user

- **Keep one mentality.** Positive, Balanced, Cautious and Defensive are all equally good here. Sizing it to the
  opponent gains nothing that can be measured; only Very attacking is worth avoiding.
- **The coach's advice:** its recommendations were not given for these fixtures, so it was not scored. But whatever it
  recommends, a rule can gain at most +0.012 a game here (the per-fixture upper bound), so following it can neither
  help nor hurt by much, unless it says Very attacking.
- **For instant results** the tactic's mentality is not what plays: the match plan sets it (see above).
  "Play for the win" plays like the assistant condition here, which is as good as any held level.

## Caveats

- **One club, one season, every opponent stronger.** Against weaker opponents the answer may differ.
- **Familiarity held at 70 in every area.** In the game, changing mentality may cost familiarity; here it costs nothing.
- **The opponents' elevens are picked by their AI managers** from current squads, not from their actual matches.
- **The hold is a research setting.** In the game a side's mentality changes during the match (the plan or the
  manager); a level held for 90 minutes is the cleanest test of the level, not a setting the game offers.
- **Study 5** found one step more attacking than the saved tactic costs 0.22 xG difference a game (t −4.5), without a
  hold, on another club. How that fits the kick-off reset is open.
- **Match plans were not tested here.** The plan's own copy of the tactic is not in the records the host reads, so
  other plans can only be compared through saves made under each (as for one fixture on 7 December: "Play for the
  win", "Go for a big win" and "Smash and grab" within 1 point of each other's win probability; "Smash and grab"
  −2.7 points, t −1.9).

## Findings for the app

`docs/app-findings/2026-12-06-mentality-vs-opponent.md` (provisional).

## Reproduce

```sh
P=port/validation/study46_mentality.py
.venv/bin/python $P build runs/study46-mentality --save SAVE.fm --team "Your Club" --seeds 30
.venv/bin/python $P pilot runs/study46-mentality --workers 6     # checks the hold
.venv/bin/python $P run runs/study46-mentality --workers 6       # about 6 hours
.venv/bin/python $P report runs/study46-mentality [--advice advice.json]
```

`--advice` scores the coach's recommendations: a JSON file `{"Opponent@home": "Cautious", ...}`, with the fixture
names from `fixtures.json`.
