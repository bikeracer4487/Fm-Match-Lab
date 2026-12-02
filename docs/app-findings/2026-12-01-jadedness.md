# Jadedness in a match is lost sharpness: model it as effective sharpness, not as a cost of its own

**Status:** final for the in-match cost (Study 34, Parts 1 and 2; Study 32). Recovery and injury effects are not measured.
**Study:** docs/studies/34-jadedness-and-sharpness.md (and 32-jadedness.md) · **Runs:** runs/study34-part1, runs/study34-others-jadedness, runs/jadedness (not committed) · **Game:** FM27 27.1.1 · **Finished:** 1 December 2026
**Evidence label for the app:** FM27 measured (FM27 Match Lab, Study 34)

## What the app should build

**Effective sharpness alone.**
- At kick-off the engine lowers a jaded player's match sharpness (Part 1, below).
- Once that lower sharpness is costed on the sharpness curve, nothing solid is left over for jadedness at any level:
  −0.05 to +0.25 attribute points, no term beyond |t| 1.7. Pooled over 600-850, what is left is 0.20 (SE 0.10), under
  the app's tolerance of 0.3.
- The app's present form, a sharpness factor times a jadedness factor, gets the jaded and unsharp player wrong:
  - the 50% floor makes the two together cheaper than the two added, by 0.73 attribute points (t +5.0, unsharp at 75%
    and below with jaded at 600 and above);
  - the two forms differ by up to 0.65 attribute points at pairs of levels a real player reaches (35-60% sharpness
    with 600-1,000 jadedness);
  - that is above the app's tolerance.

    effective sharpness = max(50%, sharpness − (jadedness − 383) ÷ 20)   if jadedness > 383, else sharpness
    cost = sharpnessCost(effective sharpness)                             and no jadednessCost

The app gains two parameters, the threshold (383; its `jadedThreshold` of 400 is close enough) and the rate (1 point
per 20 jadedness), and the floor of 50%. It loses `jadednessCost`.

## Parameters

E = the cost in attribute points for one outfield starter: expected points ÷ 0.0338 (SE 0.0013), the value of one
point on every attribute of an outfield starter in this run, on the two clubs' own squads.

| Parameter | Now (app) | Now (evidence) | Measured (Study 34) | Suggested | Confidence |
|---|---|---|---|---|---|
| `jadednessCost` 400 | 0 | FM27 measured (Study 32 ÷ 11) | −0.001 xPts (t −0.2); E 0.03 (0.13) | drop the parameter: effective sharpness gives 0.03 | solid |
| `jadednessCost` 500 | 0.2 | FM27 measured (Study 32 ÷ 11) | −0.004 (t −1.0); E 0.12 (0.13); left over 0.02 (0.13) | drop: effective sharpness gives 0.21 | solid |
| `jadednessCost` 600 | 0.7 | FM27 measured (Study 32 ÷ 11) | −0.027 (t −5.6); E 0.79 (0.14); left over 0.25 (0.14) | drop: effective sharpness gives 0.40 (+0.25 left, t 1.7) | likely |
| `jadednessCost` 700 | 0.9 | FM27 measured (Study 32 ÷ 11) | −0.030 (t −6.5); E 0.90 (0.14); left over 0.19 (0.14) | drop: effective sharpness gives 0.64 | likely |
| `jadednessCost` 850 | 1.3 | FM27 measured (Study 32 ÷ 11) | −0.037 (t −7.9); E 1.11 (0.14); left over 0.17 (0.14) | drop: effective sharpness gives 0.98 | solid |
| `jadednessCost` 1,000 | 1.8 | FM27 measured (Study 32 ÷ 11) | −0.034 (t −7.3); E 1.01 (0.14); left over −0.05 (0.14) | drop: effective sharpness gives 1.21 | solid |
| new: jadedness threshold of the drop | none | none | 383 fitted (Part 1, 453 readings) | 383, or keep `jadedThreshold` 400 | solid |
| new: rate of the drop | none | none | 1.00 sharpness point per 20 jadedness, the same at every sharpness | 0.05 points per jadedness | solid |
| new: floor of the drop | none | none | 50%; a jaded player below 50% is lifted to it | 50% | solid |
| `sharpnessCost` | 90%: 0.2; 75%: 1.0; 60%: 1.7; 50%: 2.1; 35%: 2.7 | FM27 measured (Study 31) | at effective sharpness: 90%: 0.37 (0.14); 75%: 1.06 (0.13); 60%: 1.45 (0.14); 50%: 1.90 (0.12); 35%: 2.55 (0.16) | keep Study 31's; this run agrees within about 0.25 | solid |
| `sharpnessCostUntested` | 0%: 2.8 | derived | not reached: the floor lifts every jaded player to 50%, so effective sharpness never goes below the stored 35% | keep, labelled untested | n/a |
| `jadedThreshold` | 400 | FM27 observation | no cost or drop at 300; a drop of 0.5 points at 400 | keep 400 as the rule's line | solid |

**If the app keeps a jadedness cost of its own** anyway, the per-player figures at 100% saved sharpness are the
"Measured" E column. But it must then add the interaction: −0.73 attribute points for a starter at 75% sharpness or
below with jadedness 600 or above. Effective sharpness needs neither.

## The kick-off drop in sharpness (Study 34 Part 1)

The engine lowers a jaded player's match sharpness when the match starts. This is read from each player's record after
the engine's preparation, with no match played: 453 players in 12 preparations of 4 saved matches from both saves,
starters and substitutes on both sides. Every pair of saved sharpness (100, 90, 75, 60, 50, 35%) and jadedness (0, 300,
400, 500, 600, 700, 850, 1,000) was written for at least 9 players, half at 100% condition and half at 70%.

**The formula, as the app should apply it to the sharpness it imports (FMRTE's stored value, before the drop):**

    if jadedness > 383:  kick-off sharpness = max(50%, saved sharpness − (jadedness − 383) ÷ 20)
    otherwise:           kick-off sharpness = saved sharpness

- **Threshold:** 383, fitted. At exactly 400 the drop is 0 to 1.3 points, and whether a player is touched varies a
  little by player. The app's `jadedThreshold` of 400 is close enough.
- **Rate:** 1.00 sharpness point per 20 jadedness. The form is points, not a share: the same number of points at 100,
  90 and 75%. A share of the saved sharpness fits twice as badly (residual SD 1.48 points against 0.78).
- **Floor: 50%.** No jaded player kicks off below it.
- **A jaded player saved below 50% is lifted to 50%.** At 35% sharpness and jadedness 500 or more, every player read
  kicks off at 50%. This is in the formula: max(50%, …).
- **Spread:** residual SD 0.78 points. The largest miss in Part 1 was 2.2 points away from 400. In Study 34's checks
  one starter misses by 2.9, so the pilot allows 3.5.
- **What else moves it:** nothing the app needs. Each of these changes the drop by less than half a sharpness point
  (about 0.03 attribute points):
  - Natural Fitness above 13: −0.45 points, t −5.6;
  - Stamina above 13: +0.2, t 2.5;
  - condition 70% against 100%: +0.13, t 1.6;
  - substitute against starter: +0.08, t 1.0;
  - age: +0.04.
- **Unchanged:** a substitute's sharpness is lowered too. Condition and the second sharpness field are never changed.

Measured sharpness points taken off, means over 9-10 players (the full table, with ranges, is in Study 34's page):

| Saved sharpness | 300 | 400 | 500 | 600 | 700 | 850 | 1,000 |
|---|---|---|---|---|---|---|---|
| 100% | 0 | 0.6 | 5.5 | 10.6 | 15.8 | 23.6 | 30.8 |
| 90% | 0 | 0.7 | 5.7 | 10.9 | 16.3 | 23.2 | 30.7 |
| 75% | 0 | 1.1 | 6.2 | 11.2 | 15.4 | 23.4 | 25.0 (floor) |
| 60% | 0 | 1.3 | 5.5 | 9.9 (floor) | 10 (floor) | 10 (floor) | 10 (floor) |
| 50% | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 35% | 0 | lifted for some | −15 (lifted to 50) | −15 | −15 | −15 | −15 |

## Does the cost add up over players?

Study 32 set the whole squad (starters and substitutes) at each level and divided by eleven. Study 34 measured one
starter at a time, with the substitutes rested.

| Jadedness | One starter (Study 34), E (SE) | Whole squad ÷ 11 (Study 32), E |
|---|---|---|
| 500 | 0.12 (0.13) | 0.2 |
| 600 | 0.79 (0.14) | 0.7 |
| 700 | 0.90 (0.14) | 0.9 |
| 850 | 1.11 (0.14) | 1.3 |
| 1,000 | 1.01 (0.14) | 1.8 |

- **Up to 850 they agree,** so costs add up over players.
- **At 1,000 the whole squad cost more** than eleven single players (0.8 a player more). The likely reason is Study
  32's jaded substitutes: the assistant made fewer substitutions there, and the ones it made brought on tired players.
  For one jaded starter the app should use the one-player figures, which effective sharpness reproduces.

## The goalkeeper

A jaded goalkeeper costs something, but not in a pattern the app can use.

| Jadedness | xPts | t |
|---|---|---|
| 400 | −0.041 | −3.0 |
| 500 | −0.033 | −2.4 |
| 600 | −0.036 | −2.7 |
| 700 | −0.052 | −3.8 |
| 850 | −0.080 | −6.0 |
| 1,000 | −0.018 | −1.4 |

- **The pattern is irregular:** 400 costs as much as 600, and 1,000 least.
- **Goals against barely move:** up to +0.09 a game, the largest t 2.3.
- **What is left over** once effective sharpness is counted is similar.
- **For the app:** use the same effective-sharpness rule for the goalkeeper. A goalkeeper's sharpness costs goals
  through shot-stopping: +0.17 to +0.19 goals against at 60% and below, t about 5.

## How to convert

- **Effective sharpness:** from the formula above, with the sharpness the app imports from FMRTE. That is the stored
  value, before the kick-off drop.
- **Cost:** the app's own `sharpnessCost` curve at that sharpness (Study 31's figures, which this run confirms).
- **Factor:** the app's own conversion from attribute points to a factor for its squad (its point scale).

## What was measured

**Part 1.** No replays.
- **What was written:** a saved sharpness of 35-100% and a jadedness of 0-1,000, for every player of both sides of 4
  saved matches, in 12 preparations.
- **What was read:** each player's sharpness after the engine's preparation, from 453 readings.

**Part 2 (Study 34).** 17,975 replays of 20 saved matches, on the two clubs' own squads, not levelled. In every
replay, each starter got random draws of:
- condition: 100% half the time, otherwise 90, 85, 80, 70 or 60%;
- sharpness: 100% half the time, otherwise 90, 75, 60, 50 or 35%, for a jaded starter too;
- jadedness: 0 half the time, otherwise 400-1,000;
- his slot rating;
- a cap on his other position ratings;
- ±3 on every attribute.

About a quarter of starter-replays carried both jadedness and sharpness below 100%. The substitutes were rested, and
the assistant managed.

There were two fits of the same replays, each with a constant per saved match:
- separate costs, with their interaction;
- effective sharpness, whose jadedness terms are what is left over.

**The pilot** checked the engine's input, and found 0 mismatches. It also checked, for 55 jaded starters, their
sharpness after the engine's preparation against Part 1's formula, and found 0 mismatches.

## What the lab changed from the design, and why

- **The host's readback.** It stopped any replay in which a jaded player's sharpness had been written, because the
  engine changes it in preparation. That made the design's Part 1 reading impossible as written.
  - **What changed:** the host (`port/mac_host/fm27_mac_scenario.h`) now logs each jaded player's sharpness after
    preparation and accepts the change. The pilot then checks that logged value against Part 1's formula.
- **The pilot's tolerance is 3.5 sharpness points.** Part 1's largest miss away from 400 was 2.2. One Study 34
  starter misses by 2.9, a player with nothing unusual about his Natural Fitness, Stamina or age. 3.5 points of
  sharpness is about 0.15 attribute points.
- **The analysis curve uses straight lines between Study 31's levels.** Its "terms of its own below 35%" could not
  be fitted: the floor lifts every jaded player to 50%, so no effective sharpness falls below 35%.

## Caveats

- **Jadedness is written, not earned.** A player written to 700 has not played the matches that would put him
  there.
- **The substitutes were rested.** A tired bench is not in Study 34, only in Study 32, where it may be the extra cost
  at 1,000.
- **Two saves,** lower leagues and one Championship club.

## Not answered

- Jadedness's effect on recovery (`conditionRecoveryByJadedness`) and injury risk: outside a single match.
- `jadednessPerMatch`, `jadednessRecoveryPerDay`: between matches. The engine changes neither condition, sharpness
  nor jadedness in the player's record during a match (Study 36's host reading), so the game applies them afterwards.
- Rest advice (`restLimitRules`, `holidayMargin`). The case for resting a player at 400-600 rests on recovery and
  injury, not on what he costs in the match.

**History:** 1 December 2026: first version (Study 32). Same day: the kick-off mechanism, then Study 34 Part 1's
formula (floor 50%, lift). Same day: Study 34 Part 2. Effective sharpness alone, and the file is final.
