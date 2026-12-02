# Condition lost in a match: about 30 points over a whole match in the engine, 24 once the game's fixed +6 after the match is counted; a fixed number of points, not a share; Stamina 2.5% a level, Work Rate 1%; positions close to the app's

**Status:** final.
**Study:** docs/studies/36-condition-loss.md · **Runs:** runs/study36-condition, runs/condition-part0 (not committed) · **Game:** FM27 27.1.1 · **Finished:** 2 December 2026
**Evidence label for the app:** FM27 measured (FM27 Match Lab, Study 36), checked against the game on one match

## What was measured

- **Part 0: the reading.**
  - The engine keeps each player's condition during the match in its own player record (u16, 0-10000), separate from the stored condition the host writes.
  - The host now reports it at kick-off, whenever a player leaves the pitch, and at full time.
  - It was checked against the game on one match the owner played (below).
- **Part A: the random run.** 8,983 replays on the two clubs' own squads (Study 34's 20 saved matches), each on the saved tactic and on two presets: Gegenpress, which presses high, and Catenaccio, which plays at a low tempo.
  - **Each starter's draws:**
    - condition at kick-off: 100% (half), else 90, 80 or 70%;
    - Stamina, Work Rate and Natural Fitness: each as saved (half) or ±5, held within 1-20.
  - **Everyone else:** sharpness and jadedness as saved, and the substitutes as saved, so players who came on were read too. The assistant manages.
  - **Readings:** 128,703 from the tested side, 68,411 of them starters who played the whole match. One regression with a constant per saved match.
- **Points of condition:** 0-100 (the app's 0-1 × 100).

## The check against the game (Part 0), figure for figure

**The match:** the user's club's league match at Leyton Orient, played by the owner in FM27 and replayed on its own seed.
- **Before:** the app's import before the match.
- **After:** the app's import straight after it (FMRTE, as the app reads it).
- **Players:** labelled by role, not name.

| Player | Before (app) | Engine at kick-off | Engine at full time or when taken off | After (app) | After − engine |
|---|---|---|---|---|---|
| Goalkeeper, whole match | 97.2 | 97 | 83 | 89.0 | +6 |
| Outfield, whole match | 98.1 | 98 | 71 | 77.0 | +6 |
| Outfield, whole match | 97.3 | 97 | 71 | 77.0 | +6 |
| Outfield, whole match | 96.1 | 96 | 69 | 75.0 | +6 |
| Outfield, whole match | 97.0 | 96 | 69 | 76.0 | +7 |
| Outfield, whole match | 96.2 | 96 | 67 | 73.0 | +6 |
| Outfield, whole match | 96.8 | 96 | 68 | 74.0 | +6 |
| Taken off at 70' | 93.7 | 93 | 70 | 76.0 | +6 |
| Taken off at 70' | 96.7 | 96 | 78 | 84.0 | +6 |
| Taken off at 81' | 95.3 | 95 | 68 | 74.0 | +6 |
| Taken off at 88' | 95.8 | 95 | 72 | 78.0 | +6 |
| Came on at 70' | 96.7 | 96 | 87 | 92.0 | +5 |
| Came on at 70' | 96.4 | 96 | 89 | 95.0 | +6 |
| Came on at 81' | 97.4 | 97 | 92 | 97.0 | +5 (held at the kick-off value) |
| Came on at 88' | 95.4 | 95 | 92 | 95.0 | +3 (held at the kick-off value) |

- **The replay is the match.** The players who played the whole match, those taken off and those who came on are exactly the owner's lists.
- **The engine starts every player from his stored condition rounded down** to a whole point.
- **After the match the game stores the engine's figure plus 6 points, never above the kick-off value.**
  - Eleven of the fifteen are exactly +6.
  - Two substitutes are held at their kick-off value.
  - Two are a point off: +7 for one starter and +5 for a substitute.
  - The goalkeeper gets the same +6, so it's a fixed amount, not a share.
  - Players who did not play are unchanged.
- **The reading is right.** The conversion for the app is the +6.

## Parameters

"Stored loss" = the condition at kick-off − the condition the game stores after the match = the engine's loss − 6.

| Parameter | Now (app) | Now (evidence) | Measured | Suggested | Confidence |
|---|---|---|---|---|---|
| `matchConditionCost` | 0.25 | carried over (FM26) | Engine: 29.7 points over a whole match for the average outfield starter at 100% on the saved tactic (sd 4.8 over players and seeds; 96.1 minutes with stoppage time). Stored: 23.7 | **0.237** (the stored loss; the app imports stored values) | solid |
| `positionConditionLoad` GK | 0.2 | carried over | Engine 0.37 × the outfield average; stored (11.0 − 6) ÷ 23.7 = **0.21** | 0.2 (keep) | solid |
| `positionConditionLoad` centre back | 0.8 | carried over | Engine 0.94; stored 0.92 (SE under 0.01) | 0.9 | solid |
| `positionConditionLoad` striker | 1.0 | carried over | Engine 0.92; stored 0.90 | 0.9 | solid |
| `positionConditionLoad` full backs, wing backs, defensive midfielder | 1.2 | carried over | Engine 1.00-1.09; stored: left back 1.00, right back 1.07, wing backs 1.07 and 1.11, DM 1.06 | 1.1 | solid |
| `positionConditionLoad` everyone else | 1.0 | carried over | Engine 0.97-1.08; stored 0.96-1.10 (midfielders by their two positions, wide and central attacking midfielders) | 1.0, or 1.05 for MC/DM and AMC/AMR | solid |
| `staminaCostPerPoint` | 0.015 | the app's guess | −0.60 points a level (SE under 0.01), read over Stamina 1-20: 2.0% of the engine's loss, **2.5% of the stored loss** | 0.025 (with `matchConditionCost` 0.237) | solid |
| new: Work Rate per point | none | none | +0.24 points a level (SE under 0.01): 1.0% of the stored loss | 0.010, optional (Work Rate 5 against 15 is 2.4 points) | solid |
| Natural Fitness in a match | none | none | +0.01 points a level | none: it does not act during the match | solid |
| `assumedMinutes` | 90 | carried over | A whole match is 96.1 minutes on the pitch with stoppage time. The loss is in proportion to the minutes played: 28.5 points per 90 for starters taken off (from 0), 30.9 for substitutes | Keep 90 as "a whole match"; scale by minutes ÷ 90 for a part match, then add back 6 (below) | solid |
| `jadednessPerMatch` | 60 | forum | One match: +62 to +126 for a whole match (mean of six outfield starters +89; GK +65); +75 to +88 for 70-88 minutes; +18 and +21 for 20 minutes; +1 and +7 for under 10 | about 85 for a whole match, in proportion to minutes | weak (one match, the game's update, not the engine's) |
| `sharpnessGainPerMinute` | 0.001 | forum | One match: +0 to +3 points for 70-96 minutes (players below 100%) | about 0.0002 | weak (one match) |

Per season (46 matches) these are per match; the app's recovery between matches (`conditionRecoveryPerDay`) is not
measured here.

## How to convert

**The engine's loss in a match, in points:**

    engine loss = 0.309 × minutes on the pitch × load × (1 − 0.020 × (Stamina − 10)) × (1 + 0.008 × (Work Rate − 10))

- **0.309 a minute** is 29.7 points ÷ 96.1 minutes for the average outfield starter on the saved tactic, from 100%.
- **The load** is each position's engine figure: GK 0.37, CB 0.94, ST 0.92, FB/WB/DM 1.00-1.09, others 0.97-1.08.

**Stored after the match:** min(kick-off value, kick-off value − engine loss + 6).
- **This is what the app imports next.**
- **The fixed +6 means a short appearance costs almost nothing:** a substitute on for 10 minutes loses about 3 points in the engine and gets them back.

**In the app's present form,** one cost per whole match:

    condition lost = 0.237 × positionConditionLoad (stored basis above) × (1 − (Stamina − 10) × 0.025)

For a part match, the app should use 0.309 × minutes × load − 6, not 0 or below. With the app's 90-minute whole match,
that is 0.33 × minutes.

**Points, not a share.**
- **The loss barely depends on the condition at kick-off.** A starter who kicks off at 90%, 80% or 70% loses 0.8, 1.4 and 2.0 points less than at 100% (SE 0.04).
- **A share would be 3.0, 5.9 and 8.9 points less.** So the app's fixed number of points is right.
- **If wanted:** subtract 0.07 points for each point below 100 at kick-off.

**Stamina's curve:** a squared term of −0.007 a level² (t −11). The step is −0.53 a level at Stamina 5 and −0.67 at
15; a straight line is within 0.7 points everywhere.

## Tactics

- **Against the saved tactic:** Gegenpress −0.4 points, Catenaccio −1.4 (SE 0.04).
- **Under 3 points, so the app's one set of numbers stands.** The owner's saved tactics already run their players about
  as hard as the high-pressing preset.

## Sharpness and jadedness

- **The engine changes neither during a match.** The host reads each player's stored sharpness and jadedness at full
  time, and both are as at kick-off.
- **The game updates them afterwards.** The figures above are from the one match of the check. Their condition figures
  agree to the point, but the jadedness and sharpness steps are the game's, from one match:
  - **jadedness:** about 85 for a whole match, roughly in proportion to minutes;
  - **sharpness:** little. A lot of these players were at or near 100%.
  - **The app's 60 and 0.001 a minute are too low and too high.** Both need more matches before they change.

## What was changed from the design, and why

- **No reading from the game's screen at the whistle.** The owner could not read condition at full time, so the check
  used the app's FMRTE import straight after the match.
  - This answers the design's question better: it is what the app reads.
  - The rule "engine + 6, at most the kick-off value" explains all fifteen players to within a point.
- **Positions are read as slot types** (the position in possession and out, e.g. MC/DM). In the saved tactics every MC
  in possession is a DM out of possession, so separate terms for the two phases could not be told apart.
- **The tested side only.** The opponents, as saved, were not read.
- **The host changed:** it logs the engine's in-match condition (`native_condition_kickoff`, `native_on_pitch_change`
  with `condition`, `native_condition_full_time`).

## Caveats

- **The in-match field dips briefly during play** (a player can read 50% for a moment). Readings at full time and when a
  player leaves the pitch are taken at stoppages and are steady: 5 of 2,300 whole-match losses in the pilot were above 50.
- **Written condition, Stamina, Work Rate and Natural Fitness are not the player's own.**
- **The assistant decides who is taken off and when.**
- **Two saves, three tactics.**
- **Recovery between matches** (`conditionRecoveryPerDay`) is not measured.

## Not answered

- `conditionRecoveryPerDay` and how recovery depends on Natural Fitness (the app's `naturalFitness` effect lies between
  matches, not in them).
- Sharpness and jadedness steps from more than one match.

**History:** 2 December 2026: first version (final).
