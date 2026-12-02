# Study 37: two real starters exchanging slots, with their own attributes

**Status:** done, 2 December 2026, FM27 27.1.1: Part A in its shorter form, 42,403 replays. Part B was not needed.
The lineup app wrote the design (its `docs/superpowers/specs/2026-12-01-fm27-real-swap-lab-study-design.md`).

**Question.** Study 35 found that position ratings cost little. If the app takes that up, its rating of a player's
attributes for the slot's role is what keeps a centre back out of the striker's slot. So when two real starters exchange
slots, each with his own attributes, what does it cost? And do the lab's own figures (Study 35's rule for the ratings,
Study 13b's values for the attributes) predict it?

**In short:**
- **A far swap costs about a third of the prediction.**
  - A centre back and the striker exchanged costs −0.043 expected points a game (t −3.6). That is 1.26 attribute
    points for the two together, against 2.57 predicted.
  - A full back and a central midfielder: −0.022 (t −1.9), 0.65 against 3.21.
- **The position ratings carry almost all of it.**
  - Exchanging only ratings and feet costs as much as the whole swap (CB-ST 1.22, FB-MC 0.69 attribute points).
  - Exchanging only the rest costs nothing measurable (0.19 and −0.46, SE 0.34).
  - The parts add up (t −0.3 and +0.9).
- **The near swaps cost 0.2-1.0 attribute points** for the two together: full back and winger 0.24, central and
  attacking midfielder 0.67, winger and striker 0.66, centre back and DM/MC 1.02 (t −3.0).
- **The lab's prediction is too high for five of the six swaps** (beyond 2 SE), always in the same direction. Across
  the six, the measured cost is 0.30 of the prediction.
  - On ratings alone, real swaps cost 0.22-0.54 of Study 35's rule. Part D found 0.56 on levelled players.
  - Study 13b's attribute values agree with the Attributes only arms: both small.
- **The assistant takes players out of position off earlier,** often by 10-17 minutes, which limits the cost.
- **Part B (split slots) was not needed:** Part D's centre back and midfielder swap cost less than the rule, not more.

## Design

- **Matches:** Study 35 Part D's 19 saved matches (the user's club and a Championship club from another save), squads
  as saved.
- **Fitness:** every player of the team at 100% condition and sharpness and 0 jadedness. The assistant manages.
- **Six swaps of two starters,** found in each XI:
  - near: full back and the winger on his flank; centre back and a DM/MC; central and attacking midfielder; winger
    and striker;
  - far: centre back and striker; full back and central midfielder.
- **Arms**, each against the unchanged match on the same 200 seeds:
  - **Whole:** the two exchange every attribute, the position ratings and feet, and the profile (personality, hidden
    attributes, traits, height, age and the rest).
  - **Ratings only:** the two exchange position ratings and feet.
  - **Attributes only:** the two exchange the rest.
  - Team and club cohesion stay with the slot.
- **The shorter version of the design was run:** the Whole arm of all six swaps, and the two part arms of the far
  swaps only. The rest was not added, because the far swaps' parts add up.
- **The pilot:**
  - the engine's input had the written values on the right two players (0 mismatches);
  - every swapped replay differed from the unchanged one;
  - a check swap of the goalkeeper and the striker, on 160 seeds a match, conceded +0.36 goals a game (SE 0.06).
    Exchanging what tells two players apart moves them on the pitch.
- **Attribute points:** cost ÷ 0.0338, Study 34's value on the same matches unlevelled.

## Results

Expected points a game against the unchanged match (t); E = attribute points over the two players (SE about 0.34).

| Swap | Arm | xPts (t) | xGD | Goals for | Goals against | Possession (pp) | Minutes (the two) | E |
|---|---|---|---|---|---|---|---|---|
| FB-W | Whole | −0.008 (−0.7) | −0.025 | −0.017 | −0.006 | −0.04 | 80 / 88 | 0.24 |
| CB-M | Whole | −0.034 (−3.0) | −0.077 | −0.048 | +0.035 | −0.19 | 78 / 83 | 1.02 |
| MC-AM | Whole | −0.023 (−2.0) | −0.048 | −0.031 | +0.034 | −0.21 | 87 / 78 | 0.67 |
| W-ST | Whole | −0.022 (−1.9) | −0.055 | −0.066 | −0.007 | −0.10 | 85 / 82 | 0.66 |
| CB-ST | Whole | −0.043 (−3.6) | −0.090 | −0.065 | +0.003 | −0.28 | 78 / 79 | 1.26 |
| CB-ST | Ratings only | −0.041 (−3.6) | −0.092 | −0.088 | +0.067 | −0.28 | 78 / 79 | 1.22 |
| CB-ST | Attributes only | −0.006 (−0.6) | −0.015 | −0.014 | +0.003 | +0.17 | 95 / 87 | 0.19 |
| FB-MC | Whole | −0.022 (−1.9) | −0.042 | +0.006 | +0.007 | −0.20 | 77 / 87 | 0.65 |
| FB-MC | Ratings only | −0.023 (−2.0) | −0.046 | −0.033 | −0.003 | −0.28 | 77 / 87 | 0.69 |
| FB-MC | Attributes only | +0.016 (+1.4) | +0.023 | +0.014 | −0.020 | −0.07 | 93 / 83 | −0.46 |

**The parts add up.** Ratings only + Attributes only − Whole: CB-ST −0.005 (t −0.3), FB-MC +0.015 (t +0.9).

**The mechanism.** The ratings are what cost.
- A centre back with a striker's ratings, and a striker with a centre back's, score fewer goals (−0.09) and concede
  more (+0.07).
- The team has a little less of the ball (−0.3 percentage points).
- With only the other man's attributes, neither shows.

## Against the lab's prediction

Ratings: Study 35's rule on the two players' saved ratings. Attributes: Study 13b's values by position (ten attributes;
the rest counted as 0).

| Swap | Arm | Measured (SE) | Rule | Attributes | Predicted | Difference (t) |
|---|---|---|---|---|---|---|
| FB-W | Whole | −0.008 (0.011) | −0.062 | −0.003 | −0.065 | +0.057 (+3.9) |
| CB-M | Whole | −0.034 (0.012) | −0.083 | −0.041 | −0.124 | +0.090 (+5.8) |
| MC-AM | Whole | −0.023 (0.012) | −0.065 | −0.002 | −0.067 | +0.044 (+3.2) |
| W-ST | Whole | −0.022 (0.012) | −0.029 | −0.008 | −0.037 | +0.015 (+1.1) |
| CB-ST | Whole | −0.043 (0.012) | −0.076 | −0.011 | −0.087 | +0.044 (+2.7) |
| CB-ST | Ratings only | −0.041 (0.011) | −0.076 | | −0.076 | +0.034 (+2.1) |
| CB-ST | Attributes only | −0.006 (0.012) | | −0.011 | −0.011 | +0.005 (+0.4) |
| FB-MC | Whole | −0.022 (0.012) | −0.104 | −0.005 | −0.108 | +0.086 (+4.9) |
| FB-MC | Ratings only | −0.023 (0.012) | −0.104 | | −0.104 | +0.081 (+4.6) |
| FB-MC | Attributes only | +0.016 (0.011) | | −0.005 | −0.005 | +0.020 (+1.8) |

- **All six swaps share one unchanged match a saved match.** That can shift every row the same way by about 0.008.
- **The average gap is +0.056,** far beyond that.
- **Swap against swap,** the measured costs follow the prediction only weakly (slope 0.17, SE 0.17). The centre back
  swaps cost most in both.

## Interpretation

- **On real squads, as on levelled ones (Part D), Study 35's rule overstates what a move out of position costs,** by
  two to five times. Part A's slot cost, measured with every teammate's ratings drawn at random, may partly be the
  teammates' cost (Study 35's caveat). Real players' mixed ratings around the slot may also soften it.
- **The attributes a man brings to the wrong slot matter little to the engine.** A centre back's attributes at striker
  and a striker's at centre back cost about nothing.
  - The app rates attributes by role from forum weights. Those weights would price these as large.
  - The app should run its own prediction from `swaps.json` (section 6 of the design) before it leans on them for far
    moves.
- **For the app:** take about half of Study 35's rule for the slot rating; no depth floor is needed. See the findings
  file.

## Caveats

- **A swap moves two men at once.** It gives the sum of two costs, not each one.
- **The assistant manages** and takes players out of position off earlier. A manager who keeps them on would pay a
  little more: about ×1.15 for CB-ST, counted per 90 minutes.
- **Fitness is full for the whole team.**
- **Roles stay with the slot.**
- **Six swaps on two saves,** in the lower leagues and one Championship club.
- **Study 13b's prediction counts ten attributes.**

## Findings for the app

`docs/app-findings/2026-12-02-real-swap.md`. The data file for the app's own prediction is
`runs/study37-real-swap/swaps.json` (not committed). It has no names: players are numbered by lineup place within
their match.

## Reproduce

Needs Study 35 Part D's folder (for its matches), Part A's analysis (the rule) and Study 34's (the attribute value).

```sh
P=port/validation/study37_real_swap.py
.venv/bin/python $P build runs/s37            # --full adds the near swaps' part arms (about 72,000 replays)
.venv/bin/python $P pilot runs/s37 --workers 6   # must print PILOT PASS
.venv/bin/python $P run runs/s37 --workers 6     # about 6 hours on six workers
.venv/bin/python $P report runs/s37              # report.md and swaps.json
```
