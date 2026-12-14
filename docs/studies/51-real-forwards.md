# Study 51: real forwards in the forward slots

**Status:** done, 14 December 2026, FM27 27.2.0. 59,940 replays of 73 saved matches.

**Question.** Between real forwards, is the better man worth more at striker than at wide or central attacking
midfield? And does the forward with more Finishing score more than his other attributes predict?

**Why.** Study 40 moved attributes one by one and found the lineup app's rating differences worth 1.35 times as much
at striker slots (SE 0.08). Study 38 put whole real players into slots and found 0.75 (SE 0.16), and 0.91 (SE 0.22)
for forwards alone. Study 38 also could not see Finishing among forwards (+0.02 goals minus xG a level, SE 0.18).
This study repeats Study 38's method on the forward slots only, with four times the replays there.

**In short:**
- **No. The better forward is not worth more at a striker slot.** Three yardsticks for "better", none shows a
  premium at striker:

  | Yardstick | Striker slots | Wide and central attacking midfield | Striker ÷ the others |
  |---|---|---|---|
  | Study 13b's values for the slot's position | 1.00 (0.10) | 1.58 (0.14) | 0.64 (0.08) |
  | Study 13b's values, one value an attribute for every position | 1.28 (0.12) | 1.18 (0.12) | 1.09 (0.15) |
  | Current ability, expected points a season for 10 points | 0.35 (0.08) | 0.69 (0.08) | 0.51 (0.13) |

- **By one common yardstick a forward's quality is worth the same in every forward slot** (ratio 1.09, SE 0.15).
  Study 13b's position values are right in size at striker and half again too small at the attacking-midfield
  slots, which is why they give 0.64.
- **Study 40's 1.35 at striker slots does not carry over to real forwards.** Both designs are sound; this one is the
  choice the selector makes, one real man or another.
- **Finishing shows among real forwards:** the man with one more level scores +0.21 goals a season beyond his
  chances at a striker slot (SE 0.065, t 3.2). Study 50's experiment gave +0.27 (SE 0.04). Study 38's +0.02 was
  noise.
- **But he does not score more in total** (+0.08 goals a season a level, SE 0.08; real points +0.06, SE 0.06). Among
  these men, the ones with more Finishing bring fewer chances (expected points −0.05 a season a level at striker,
  −0.13 at the other slots, t −4.3).
- **A lead on the three-striker tactic:** with three strikers, Study 13b's values hold at 1.46 (SE 0.25) at striker
  slots, against 0.91 (SE 0.12) with two; t 2.0. Current ability shows no such difference.

## Design

Study 38's method, on the forward slots only.

- **Saved matches:** 73 of the user's club. Study 38's 19 (11 with two strikers and two wide attacking midfielders,
  8 with a lone striker, two wide attacking midfielders and an attacking midfielder behind) and 54 newer league and
  cup fixtures from Study 48's folders (43 with two strikers and two wide attacking midfielders, 11 with three
  strikers and no attacking midfielders). Friendlies are left out.
- **Set-up:** the squads as saved, every player at 100% condition and sharpness and no jadedness, the saved tactic,
  the assistant managing.
- **Forward slots:** a slot whose in-possession position is striker, wide attacking midfield or attacking midfield
  centre.
- **The draw:** each forward slot, independently, is unchanged half the time. Otherwise its man takes the attributes
  and profile of another member of the match-day squad who is rated 15 or more at striker or at an attacking
  midfield position, drawn evenly (6 to 11 such men a match). The slot keeps its own man's position ratings and
  feet, so familiarity does not change. Every other slot is as saved.
- **Size:** 60,000 configurations, each on its own seed; 59,940 finished. Slots changed: striker 61,282, wide
  attacking midfield 51,064, attacking midfield centre 3,275. 4,316 replays were unchanged (1.93 expected points and
  1.96 real points a game, 2.31 goals for, 1.29 against). 574 donor and saved-match pairs.
- **Pilot:** the engine's input read back for eight configurations, 0 mismatches.
- **Fits:** the outcome on the predicted or measured difference between the donor and the slot's own man, summed
  over the changed slots of each kind, with a constant for each saved match.

**Departures from the specification.** 60,000 replays, not 40,000: the dry run gave an SE of 0.10 for the slope at
striker slots only at that size (0.098 measured). Study 38's matches alone hold too few forward slots, so both sets
of fixtures are used and reported apart. The attacking midfield centre slot is thin (8 matches), so it is read
together with the wide slots.

## Results

### 1. Study 13b's values, by the kind of slot

The outcome's change for each expected point a game that Study 13b's values predict from the donor's attributes
against the own man's. A slope of 1 in expected points means the values are right in size. A typical difference
between two forwards (one SD) is 0.022 expected points a game at a striker slot, 0.8 points a season.

| Outcome | Striker slots | Wide and central attacking midfield | Striker ÷ the others | Difference | Wide | Central |
|---|---|---|---|---|---|---|
| expected points | 1.00 (0.10) | 1.58 (0.14) | 0.64 (0.08) | −0.57 (0.17), t −3.3 | 1.52 (0.15) | 2.05 (0.43) |
| real points | 1.08 (0.22) | 2.18 (0.33) | 0.50 (0.13) | −1.10 (0.40), t −2.8 | 2.25 (0.35) | 1.58 (0.99) |
| goals for | 2.02 (0.28) | 3.07 (0.40) | 0.66 (0.13) | −1.05 (0.49), t −2.1 | 3.10 (0.43) | 2.83 (1.23) |
| goals minus xG | 0.46 (0.23) | 0.66 (0.34) | 0.69 (0.50) | −0.20 (0.41), t −0.5 | 0.73 (0.36) | 0.13 (1.04) |

The two sets of fixtures agree, in expected points:

| Fixtures | Replays | Striker slots | Wide and central | Striker ÷ the others |
|---|---|---|---|---|
| Study 38's 19 | 15,605 | 0.99 (0.16) | 1.52 (0.19) | 0.65 (0.13) |
| the 54 newer | 44,335 | 1.01 (0.12) | 1.64 (0.22) | 0.61 (0.11) |

And by tactic:

| Tactic | Replays | Striker slots | Wide and central |
|---|---|---|---|
| lone striker (8 matches) | 6,570 | 0.88 (0.28) | 1.65 (0.23) |
| two strikers (54) | 44,348 | 0.91 (0.12) | 1.53 (0.18) |
| three strikers (11) | 9,022 | 1.46 (0.25) | no such slots |

- **Study 13b's striker values are right in size** for real forwards at striker slots (1.00, SE 0.10).
- **Its attacking-midfield values are half again too small** (1.58, SE 0.14): a difference between two real men at
  a wide or central attacking-midfield slot is worth more than those values say.
- **Real points move with expected points,** and at the wide slots a little more (2.25 against 1.52): the better
  wide man by Study 13b's values also finishes better (goals minus xG 0.73, SE 0.36).

### 2. One yardstick for every slot

Study 13b's position values differ between the striker and the attacking midfielder, so the table above mixes two
things: the slot, and the values used for it. With one value an attribute for every position (Study 38's
"position-blind" values), the same difference between two men is measured the same way wherever they stand:

| Outcome | Striker slots | Wide and central attacking midfield | Striker ÷ the others | t of the difference |
|---|---|---|---|---|
| expected points | 1.28 (0.12) | 1.18 (0.12) | 1.09 (0.15) | +0.6 |
| real points | 1.37 (0.28) | 1.66 (0.27) | 0.82 (0.22) | −0.7 |
| goals for | 2.61 (0.35) | 2.43 (0.34) | 1.07 (0.21) | +0.4 |

- **The same forward quality is worth the same at striker and at attacking midfield** (1.09, SE 0.15).
- **The blind values are about a quarter too small for forwards everywhere** (1.28 and 1.18).
- Study 40's 1.35 was the app's own rating at striker slots, a different yardstick. The app's scoring of these
  replays gives the like-for-like figure.

### 3. Current ability

The outcome's change for 10 points of current ability of the donor over the own man. One SD of the difference
between two forwards is 12 points.

| Outcome | Striker slots | Wide and central | Striker ÷ the others | Wide | Central |
|---|---|---|---|---|---|
| expected points a game | 0.009 (0.002) | 0.018 (0.002) | 0.51 (0.13), t −3.0 | 0.017 (0.002) | 0.037 (0.007) |
| expected points a season | 0.35 (0.08) | 0.69 (0.08) | | 0.66 (0.08) | 1.40 (0.27) |
| real points a season | 0.50 (0.18) | 1.14 (0.18) | 0.44 (0.17), t −2.5 | 1.14 (0.19) | 1.03 (0.65) |
| goals for a season | 0.64 (0.22) | 1.58 (0.22) | 0.41 (0.15), t −3.0 | 1.56 (0.23) | 1.94 (0.80) |

A season is 38 matches. By tactic, in expected points a game: lone striker 0.011 (0.007) at striker and 0.023
(0.003) elsewhere; two strikers 0.008 (0.003) and 0.016 (0.003); three strikers 0.012 (0.004).

- **Ten points of current ability are worth about half as much at a striker slot** as at an attacking-midfield
  slot. Current ability counts a player's attributes by his own position, so it is a rougher yardstick than the
  attribute values; it still shows no premium at striker.

### 4. Finishing among these men

One level in one player, a 38-match season. The mean difference in Finishing in a changed striker slot is 3.4
levels.

| Fit | Outcome | Striker slots | Wide and central attacking midfield |
|---|---|---|---|
| Finishing alone | goals minus xG | **+0.21 (0.065), t 3.2** | +0.10 (0.07), t 1.4 |
| | goals for | +0.08 (0.08) | −0.09 (0.09) |
| | real points | +0.06 (0.06) | −0.07 (0.07) |
| | expected points | −0.05 (0.03), t −1.7 | −0.13 (0.03), t −4.3 |
| with Study 13b's prediction | goals minus xG | +0.21 (0.065), t 3.2 | +0.12 (0.07), t 1.6 |
| | goals for | +0.07 (0.08) | −0.03 (0.09) |
| | real points | +0.05 (0.06) | −0.02 (0.07) |
| | expected points | −0.05 (0.03), t −1.9 | −0.10 (0.03), t −3.1 |

Study 13b's values carry no Finishing term, so "with Study 13b's prediction" asks what Finishing adds beyond them.

- **In goals beyond his chances, yes:** +0.21 a season a level at striker slots, in line with Study 50's experiment
  (+0.27, SE 0.04) and Study 40 (+0.34, SE 0.06). At the other forward slots +0.10 to +0.12 (Study 50: +0.13).
- **In goals and points, no.** These are whole men, not one attribute. The forwards with more Finishing here have
  less of what makes chances, and more than Study 13b's values account for (expected points −0.05 and −0.10 a
  season a level with the prediction in the fit). The two cancel.
- **Fitting every attribute at once does not separate them:** 574 pairs of men are too few (Finishing's SE becomes
  0.46 goals at striker slots).
- By tactic, goals minus xG at striker slots: two strikers +0.21 (0.08), three +0.28 (0.13), lone −0.16 (0.29); at
  the other slots +0.09 (0.08) beside two strikers and +0.18 (0.17) beside one. The same direction as Study 50's
  lead, with no power to confirm it.

## Caveats

- **The men are few.** 59,940 replays, but 574 donor and match pairs from the squads of two saves. The SEs are for
  replay luck; another club's forwards could differ in ways these do not.
- **Attributes come with the man.** A slope here is for the bundle of attributes real forwards differ by, not for
  one attribute.
- **Position ratings and feet stay the slot's own man's,** so a donor who could not play the position is not
  penalised. The cost of that is Study 48's.
- **The lab's yardsticks are not the app's rating.** The app scores these replays itself (below).
- **The attacking midfield centre slot** has 3,275 changed slots in 8 matches of one tactic.

## Not measured

- The app's own rating slope at striker slots against the others: for the app's `tools/lab_scoring`.
- Slots outside the forward line.
- Finishing separated from the rest of a real forward: see Study 50 for that.

## For the app's scoring

`runs/s51/squads.json` (73 matches) and `runs/s51/configs.jsonl` (59,940 configurations) are in Study 38's format,
with each starter's minutes. Players are numbered within their match; there are no names. `ratings_and_feet_of` is
always the slot's own man.

## Reproduce

```sh
P=port/validation/study51_real_forwards.py
.venv/bin/python $P build runs/s51 --configs 60000   # needs the run folders of Studies 37 and 48 for the saved matches
.venv/bin/python $P pilot runs/s51
.venv/bin/python $P run runs/s51 --workers 10
.venv/bin/python $P report runs/s51
```

About 3 hours at 10 workers. The position-blind fit of section 2 and the splits by tactic were run on `runs/s51`
with the report's own functions (`load`, `S38.fe_ols`) and Study 38's blind values.
