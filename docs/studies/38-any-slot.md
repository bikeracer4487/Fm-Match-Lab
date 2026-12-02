# Study 38: any squad member in any slot, at random

**Status:** done, 2 December 2026, FM27 27.1.1.
- **Run:** 39,927 random replays.
- **Design:** the lineup app wrote it (its `2026-12-02-fm27-squad-member-in-any-slot-lab-study-design.md`).

**Question.** Over the ways of filling the ten outfield slots from the match-day squad, which lineups win, and what
predicts it: the position ratings (Study 35's rule), the attributes (Study 13b's values), or plain current ability?

**In short:**
- **Who stands where is worth about half of how good the man is.**
  - Out of his group, a player's position costs 0.45-1.2 attribute points: 0.70 on average over the copies drawn.
  - The man's overall quality varies by 0.82 (sd).
- **Study 35's familiarity rule is 1.6 times too large on real squads:** slope 0.62 (SE 0.06). This pins the size Study 37 left open.
- **Study 13b's attribute values are right in size** (slope 1.10, SE 0.08). Their differences between positions predict at about half (0.57, SE 0.18).
- **The parts add up:** ratings and attributes together cost their sum (both-term −0.05, SE 0.07).
- **A man out of position costs chances scored,** not chances conceded.
- **Current ability alone** explains 80% of what the attribute values explain.
- **The feet:** nothing measurable, either way.

## Design

- **Matches:** Study 37's 19 saved matches.
  - The squads are as saved.
  - Every player is at 100% condition and sharpness, with 0 jadedness.
  - The saved tactic is used, and the assistant manages.
- **Each outfield slot, independently:**
  - Two thirds of the time it is unchanged.
  - Otherwise a donor is drawn from the other outfield players of the match-day squad, substitutes included.
  - The slot's man takes the donor's **attributes** (and profile), his **ratings** (fourteen position ratings and both feet), or **both**, a third each.
  - The donor's values are copied, not exchanged.
- **Size:** 40,000 configurations, each on its own seed. About 3.3 slots change in each, and each kind is drawn about 44,000 times. There is a constant per saved match in every fit.
- **Pilot (passed):**
  - 0 input mismatches;
  - every changed configuration differs from the unchanged match;
  - unchanged ones repeat it exactly;
  - the striker's values in goal concede +1.05 goals a game (SE 0.07).
- **Groups:**
  - **FB:** full backs and wing backs;
  - **CB;**
  - **DM:** DM and MC;
  - **AM:** wide and attacking midfielders, wingers;
  - **ST.**
  - A player is counted in the group of his highest outfield rating; all 315 had one of 18 or more.

## Results

**The slopes** (xPts a game; 1 = the prediction is right in size):

| Term | Slope (SE) |
|---|---|
| Study 35's rule on the ratings | 0.62 (0.06) |
| Study 13b's values on the attributes | 1.10 (0.08) |
| Both, on slots that took both | −0.05 (0.07) |
| 13b without the position / 13b's position part | 1.16 (0.08) / 0.57 (0.18) |
| Current ability, per 10 points | +0.022 xPts (0.002), 0.65 attribute points |

**What a natural in one group costs in another,** the position part alone, in attribute points a player (one point on
every attribute = 0.0338 xPts a game):

| Natural ↓ / slot → | FB | CB | DM | AM | ST |
|---|---|---|---|---|---|
| FB | 0.57 | 0.62 | 1.19 | 0.79 | 0.76 |
| CB | 0.54 | 0 | 1.16 | 0.92 | 0.72 |
| DM | 0.67 | 0.90 | 0 | 0.59 | 0.75 |
| AM | 0.67 | 1.04 | 0.97 | 0.34 | 0.44 |
| ST | 0.75 | 0.85 | 1.21 | 0.46 | 0 |

- **FB in FB** is a left back on the right or the other way. **AM in AM** is across the line, for example a winger in the centre.
- **The measured tables** (attributes, ratings, whole; 75 cells, SE 0.3-0.6 each) are in the findings file. On average they agree with these fitted lines to within 0.05-0.17.
- **Minutes:** out of his group a man plays about 80 minutes, against 87-96 in it.

**Goals:**
- The rule acts on chances scored: xGF slope 1.08, xGA −0.11.
- 13b's attributes act on both ends: xGF 1.19, xGA −0.86.

**Its own fit** (each attribute in each group) has no term with |t| ≥ 3. It has a correlation of −0.08 with Study 13b
over 13b's 50 values, and 3 of the 50 differ by more than 2 SE, about what chance gives.

**The feet,** on 35,500 flank slots:
- the stronger foot on the flank's side: 0.13 attribute points (SE 0.14);
- one level of the weaker foot: 0.01 (SE 0.02).

## Interpretation

- **For the app's familiarity:** 0.6 of Study 35's rule, E_slot = 0.036 × (20 − max(r, 5)), at most 0.54 a player.
  - Study 37's real swaps (0.22 and 0.54 of the rule) and Study 35 Part D (0.56) agree with it.
- **No floor is needed for cover:** any outfield player covers any outfield slot at ×0.87 or better.
- **The attribute weights by position matter less than their spread suggests.** The app can test its own profile against the data files.

## Caveats

- **A copy is not a real selection:** the same man can play twice, and the bench is as saved.
- **The assistant takes a man out of position off sooner.**
- **Two saves.** Roles stay with the slot.
- **11 of the 75 cells differ from the fitted lines by more than 2 SE** (4 expected). The largest is a centre back's whole self on an attacking midfielder's slot: 1.92 against 0.85.

## Findings for the app

`docs/app-findings/2026-12-02-any-slot.md`. Its data files are `runs/study38-any-slot/squads.json` and `configs.jsonl`.

## Reproduce

```sh
P=port/validation/study38_any_slot.py
.venv/bin/python $P build runs/study38-any-slot --configs 40000   # Study 37's 19 matches
.venv/bin/python $P pilot runs/study38-any-slot --workers 6       # must print PILOT PASS
.venv/bin/python $P run runs/study38-any-slot --workers 6 && .venv/bin/python $P report runs/study38-any-slot
```
