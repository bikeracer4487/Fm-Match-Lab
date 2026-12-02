# Study 36: condition lost in a match

**Status:** done, 2 December 2026, FM27 27.1.1.
- **Part 0:** the engine's in-match condition was found and checked against the game on one match.
- **Part A:** 8,983 random replays.
- **Design:** the lineup app wrote it (its `2026-12-01-fm27-condition-at-full-time-lab-study-design.md`).

**Question.** How much condition does one player lose in a match, by his position, his Stamina, Work Rate and Natural
Fitness, his minutes and the condition he started at? And does the engine change sharpness and jadedness?

**In short:**
- **An average outfield starter loses 29.7 points over a whole match** in the engine (sd 4.8 over players and seeds),
  in 96 minutes with stoppage time.
- **The game then stores 6 points more,** never above the kick-off value. So a whole match costs 23.7 points of stored
  condition.
- **It is a number of points, not a share.** Kicking off at 70% instead of 100% loses only 2.0 points less (a share
  would be 8.9 less).
- **Stamina:** 0.60 points a level, 2.5% of the stored loss.
- **Work Rate:** 0.24 points a level, the other way: a harder worker tires more.
- **Natural Fitness:** nothing during a match.
- **The goalkeeper loses 0.37 of an outfield player's loss in the engine,** 0.21 of the stored loss.
- **Outfield positions differ by less than 3 points.**
  - Centre backs and strikers lose least: 0.94 and 0.92.
  - Wing backs, the right back and MC/DM midfielders lose most: 1.06-1.09.
- **The loss is in proportion to the minutes on the pitch,** about 0.31 points a minute. With the fixed +6 after the
  match, a short appearance costs almost nothing.
- **Tactics barely matter.** Gegenpress −0.4 and Catenaccio −1.4 points against the owner's saved tactics.
- **The engine changes neither sharpness nor jadedness during a match.** The game updates them afterwards. On the one
  match checked: jadedness about +85 for a whole match, sharpness +1 to +3.

## Part 0: the reading, and the check against the game

- **The stored condition the host writes (profile field 15) does not change during the match.** The engine plays from
  its own copy in the player record, P_(0x1bc8), a u16 from 0 to 10000.
  - It starts at the stored condition rounded down to a whole point.
  - It falls as the match is played and rises at half time.
  - It dips briefly during sprints and recovers.
- **The host logs it** at kick-off (`native_condition_kickoff`), whenever a player leaves the pitch
  (`native_on_pitch_change`, `condition`) and at full time (`native_condition_full_time`, with the stored condition,
  sharpness and jadedness).
- **The check against the game:** the owner played one league match.
  - The app's FMRTE imports just before and just after it give each player's condition, sharpness and jadedness.
  - The replay of the saved match on its own seed has the same players playing the whole match, taken off and coming
    on as in the game.
  - **For all fifteen who played, the stored condition after the match is the engine's figure at full time (or when he
    left) plus 6, never above the kick-off value.**
    - Eleven are exactly +6, two substitutes are held at their kick-off value, and two are a point off (+7, +5).
    - The goalkeeper's +6 shows it is fixed, not a share.
  - The table is in the findings file.

## Part A: the run

- **Matches:** Study 34's 20 saved matches of the two saves, the clubs' own squads, each on the saved tactic and on two
  presets: Gegenpress (high pressing) and Catenaccio (low tempo, wing backs).
- **Draws for each starter of the tested side:**
  - condition at kick-off: 100% (half), else 90, 80 or 70%;
  - Stamina, Work Rate and Natural Fitness: each as saved (half) or ±5, within 1-20.
- **Everyone else as saved,** sharpness and jadedness included. The assistant manages.
- **The pilot passed.** Every player who took the field was read, no reading rose during play, and the goalkeeper lost
  least.
- **Readings:** 128,703, 68,411 of them starters who played the whole match. Regression with a constant per saved
  match.

| Slot (in possession / out) | n | Against the average outfield slot, points | Load |
|---|---|---|---|
| GK | 8,803 | −18.8 | 0.37 |
| ST | 7,123 | −2.3 | 0.92 |
| DC | 16,334 | −1.8 | 0.94 |
| AMC/MC | 1,009 | −1.0 | 0.97 |
| DM/MC | 542 | −0.4 | 0.99 |
| AML, DL, AML/ML | 8,053 | −0.1 to +0.1 | 1.00 |
| AMR | 1,779 | +0.9 | 1.03 |
| AMC/AML, DM, AMR/MR | 11,089 | +1.4 to +1.6 | 1.05 |
| WBL, DR | 6,778 | +1.7 to +1.9 | 1.06 |
| MC/DM | 2,125 | +2.2 | 1.07 |
| AMC/AMR | 2,829 | +2.4 | 1.08 |
| WBR | 1,947 | +2.7 | 1.09 |

Standard errors are under 0.1 points except DM/MC (0.2).

| Term | Points of condition | Share of the average loss |
|---|---|---|
| Stamina, per level | −0.60 | −2.0% |
| Work Rate, per level | +0.24 | +0.8% |
| Natural Fitness, per level | +0.01 | 0 |
| Kick-off 90% / 80% / 70% (against 100%) | −0.76 / −1.40 / −2.02 | −2.6% / −4.7% / −6.8% |
| Gegenpress / Catenaccio (against the saved tactic) | −0.41 / −1.35 | −1.4% / −4.6% |

- **Stamina bends a little:** a squared term of −0.007 a level² (t −11).
- **The minutes:**
  - Starters taken off lose 28.5 points per 90 minutes, from zero.
  - Substitutes lose 30.9 per 90 minutes.
  - Starters who play the whole match lose 29.7 in 96.1 minutes.

## Interpretation

- **A match costs a fixed number of points.** The app's form (a fixed cost × position × Stamina) is the right one.
- **The app's figures, by comparison:**
  - 0.25 a match is the stored loss (0.237).
  - The positions are close: GK 0.21, CB 0.92, ST 0.90, others 1.0-1.1 on the stored basis, against the app's 0.2,
    0.8, 1.0 and 1.2.
  - Stamina is 0.025 a level against the app's 0.015.
- **Work Rate is a new, smaller cost:** 0.010 a level.
- **The +6 after the match matters for substitutes and short appearances:** they lose almost nothing.

## Caveats

- **The in-match field dips briefly during play,** so the study reads it only at full time and when a player leaves the
  pitch.
- **The values are written, not the player's own:** condition, Stamina, Work Rate and Natural Fitness.
- **The assistant chooses substitutions.**
- **Two saves, three tactics.**
- **The check is one match.** The sharpness and jadedness steps after the match come from that match only.
- **Recovery between matches is not measured.**

## Findings for the app

`docs/app-findings/2026-12-02-condition-loss.md`.

## Reproduce

```sh
P=port/validation/study36_condition_loss.py
.venv/bin/python $P check NEWEST                       # Part 0: a saved match on its own seed, each player's condition
.venv/bin/python $P build runs/s36                     # 20 matches × 3 tactics, 3,000 configurations a tactic
.venv/bin/python $P pilot runs/s36 --workers 6         # must print PILOT PASS
.venv/bin/python $P run runs/s36 --workers 6 && .venv/bin/python $P report runs/s36
```
