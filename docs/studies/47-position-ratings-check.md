# Study 47: position ratings checked again, and what the engine does with them

**Status:** done, 13 December 2026, FM27 27.2.0. Twelve runs, 147,250 replays, and about 2,700 plays read without
being scored (the engine's number at kick-off and through a match).

**Question.** Studies 17b, 33, 35, 37 and 38 found that a player out of position costs little: about half to one
attribute point. The lineup app's familiarity cost (0.05 attribute points for each rating point below 20, held at 5)
rests on them. Forum opinion says the cost is large. Were the studies run wrongly, or read wrongly?

**In short:**
- **The earlier studies were right, and the app's old rule fits what this study measures.** With every outfield starter
  natural in one other position, as a real out-of-position player is, a slot rating of 15 costs 0.28 attribute points
  a player, 14 costs 0.37, 12 0.41, 10 0.57, 5 0.71 and 1 0.85 (SE 0.065 each). The old rule gives 0.25, 0.30, 0.40,
  0.50, 0.75 and 0.75.
- **Per game and season, for one player:** a rating of 10 in his slot costs −0.019 expected points a game (0.9 points
  a season); a rating of 1 costs −0.029 (1.3 a season), or −0.020 (0.9) if his natural position is related to the
  slot. A whole outfield at 10 costs −0.19 a game, 9 points a season.
- **The slot matters: a stranger at striker costs about twice the average, in defence about half.** At a rating of 1,
  natural in one unrelated position, one starter costs −0.063 a game at striker (SE 0.009; 1.9 attribute points, 2.9
  points a season), −0.034 in central midfield (1.0), −0.036 wide (1.1), −0.018 at centre back (0.5) and −0.013 at
  full back (0.4; the last two are not solid on their own). Striker against central midfield: t −3.2.
- **This study's first run overstated the cost, and the app took that figure on 12 December.** It lowered the slot
  rating and left the other ratings as saved: 1.04 attribute points at 10, 1.28 at 1. That design leaves a specialist
  (a striker rated 15 or more only at striker) natural nowhere, which no real player is. The figures are right for
  that state and about 1.5 to 1.8 times too high for a real one.
- **The engine does not judge by the slot rating alone.** It keeps a live number for each player (it also falls as he
  tires). At kick-off:
  - a slot rating of 15 or more keeps 85% to 100% of it;
  - under 15, what matters most is whether he is rated 15 or more in another position: he then keeps 82% at a slot
    rating of 14, 67% at 10, 50% at 1, and 67% at 1 if the other position is related to the slot;
  - rated 15 or more nowhere, he keeps about 40% at 14 and 17% at 1.
- **Match results follow that number.** In the 28 arms where the ten starters lose 12% to 83% of it, the cost is
  −0.0018 to −0.0029 expected points for each point of it lost. A point is worth about twice as much at striker as in
  midfield, and less in defence.
- **The numbers of players out of position add up.** One starter costs the same whether he is the only one or one of
  ten (curvature t −0.4 and −1.3 in 11,985 replays).
- **It is not a 27.2 change.** The engine's 27.1.1 setting gives the same costs on the same matches.
- **The record the game builds before kick-off is not read in play.** Holding its Role Suitability, Capability or
  overall value at any level changes nothing. Two saves of one fixture with different line-ups hold identical
  attributes for the players who moved.
- **Your saved line-ups against everyone natural:** −0.083 expected points a game on the current tactic (t −3.9, 3.8
  points a season) and −0.044 on the older one (t −2.4, 2.0 points). The old rule predicts −0.082 and −0.031; the
  12 December curve −0.135 and −0.050.
- **Both of a slot's ratings count, the out-of-possession one a little more (t 2.4), and one low rating costs little
  when the other is natural.** On
  the current tactic the eight starters with two positions cost −0.049 a game with the in-possession rating at 1 and
  −0.071 with the out-of-possession rating at 1 (SE 0.013 each, 2,990 replays): 0.2 attribute points a starter. At 10
  it is the same (−0.046 and −0.069).
- **The engine's number moves between the two positions during play.** At kick-off it shows only the in-possession
  rating. Read through six matches, the eight starters' numbers average 8% lower with the in-possession rating at 1
  and 10% lower with the out-of-possession rating at 1, which accounts for both costs at the usual price.

## Design

Every paired run replays saved matches of the user's club with the assistant managing, condition and sharpness at
100%, against a **reference**: every outfield starter rated 20 for the positions he plays in and out of possession,
his other ratings as saved. `port/validation/study47_position_check.py`.

| Run | Matches × seeds | What changes | Replays |
|---|---|---|---|
| A | 24 fixtures × 60 | all ten outfield starters at once: slot rating 15, 10, 5, 1; one phase; every rating; the stored record; the goalkeeper; attributes −1 and −3 | 25,899 |
| A at 27.1.1 | the same 24 × 60 | five of A's arms with the engine's 27.1.1 behaviour (`FM27_MAC_ENGINE_VERSION`) | 8,627 |
| Study 35 again | 61 and 62 fixtures | Study 35's random design on 27.2, levelled to 12 and with squads as saved | 14,978 and 14,972 |
| How many at once | 24 fixtures, 12,000 configurations | 0 to 10 starters chosen at random, at 10 or 1 in their slots | 11,985 |
| Level curve | 24 × 60 | slot rating 18, 16, 15, 14, 13, 12, 11, 10, 9, 7, 5, 1, other ratings as saved | 18,698 |
| Related or not | 24 × 50 | slot ratings 1, every other rating 1, except one other position at 20: the one the engine's number rates highest (near) or lowest (far); also every rating 1 | 5,992 |
| Realistic curve | 24 × 50 | the far arm with slot ratings 5, 10, 12, 14, 15, 17 | 8,395 |
| Current tactic | 12 saved matches × 100 | saved ratings; one phase as saved, at 10, at 1; both at 10, at 1 | 13,160 |
| Two phases | the same 12 × 150 new seeds | one phase at 10 or 1, the other at 20; both at 10 or 1 | 12,558 |
| 27.0.1 setting | 24 × 40 | four of A's arms with the engine's 27.0.1 behaviour | 4,796 |
| By position | 24 × 50 | the far arm for one position group at a time: strikers, centre backs, central midfield, full backs, wide | 7,190 |
| The number in play | 6 current-tactic matches, 3 plays each | the number of each two-position starter 80 times a match: reference, in-possession rating 1, out-of-possession rating 1 | not scored |

The 24 fixtures are the newest that are not friendlies: 17 with the older tactic (two starters with different
positions in and out of possession) and 7 with the current one (eight such starters). Run A used an earlier 24, of
which 21 are the same.

One attribute point on every attribute of one outfield starter is worth 0.0336 expected points a game (SE 0.0006,
run A). "Attribute points" below divide by it.

## The engine's own number

The engine keeps two numbers in each player's runtime record (+0x21b0 and +0x2218 on 27.2.0). They are not named in
the game's files. They move together, start at about 25 to 38 for a natural, and fall during the match as his
condition falls. The host's roster trace reads them at kick-off (`numbers` and `relations` in the script; no replays).

**By slot rating, other ratings as saved** (share of the natural value, mean of the two numbers, 240 starters):

| Slot rating | All | Strikers | Centre backs | Central midfield | Full backs | Wide |
|---|---|---|---|---|---|---|
| 18 | 94% | 92 | 95 | 94 | 94 | 94 |
| 16 | 88% | 86 | 90 | 90 | 89 | 88 |
| 15 | 85% | 81 | 87 | 86 | 87 | 85 |
| 14 | 62% | 43 | 59 | 56 | 80 | 83 |
| 10 | 52% | 34 | 50 | 47 | 67 | 72 |
| 1 | 43% | 24 | 38 | 36 | 58 | 68 |

The step between 15 and 14 is large for strikers and small for full backs and wide players. The reason is in the next
table: this squad's strikers are rated 15 or more nowhere else, its full backs and wide players are.

**By the one other position he is natural in** (slot ratings at the level, that position at 20, every other rating 1;
240 starters of 24 matches, `relations`):

| Slot ratings | Natural nowhere | Natural in an unrelated position | Natural in a related position |
|---|---|---|---|
| 1 | 8-24% | 42-57% | 61-78% |
| 10 | 19-39% | 62-72% | the same, except wide midfield and attacking midfield on one side (89-94%) |
| 14 | 26-45% | 77-85% | the same, except those pairs (90-95%) |
| 15 or more | 85-100% | 85-100% | 85-100% |

- **Related,** as the engine has it at a slot rating of 1: full back and centre back (61-68%); central and wide
  midfield, central and attacking midfield (64-67%); wide attacker and wide midfield on his side or attacking midfield
  (73-78%); defensive and central midfield (71%); wide midfield and the wide attacker on his side (87-94%). A striker
  has no related position: every other position leaves him at 36-44%.
- **The other position counts only at 15 or more.** At 14 or below it gives nothing; from 15 to 20 a related one adds a
  little more, an unrelated one nothing more (one centre back and one striker, read at ten levels).
- **The out-of-possession rating:** at kick-off a two-position starter's numbers follow his in-possession rating, and
  the other one, at 15 or more, counts as another position. In play the numbers move between two levels, one for each
  of his positions (Section 7).
- **Team-mates:** in some matches every other starter's number falls by 2 to 3 points (about 7%) when one particular
  starter is put out of position. It is the same man in six of the seven matches looked at, and a different one when
  he does not start. The cause was not traced; the captain is a guess (the saved matches name none).

## Results

### 1. Results follow the number

Each arm puts all ten outfield starters in one state. "Points lost" is the fall in the ten starters' numbers, summed.

| Arm (ten starters) | Number kept | Expected points a game (SE) | Per point lost | Attribute points a player |
|---|---|---|---|---|
| Natural elsewhere (unrelated), slot 17 | 91% | −0.042 (0.021) | −0.0016 | 0.13 |
| the same, slot 15 | 85% | −0.094 (0.022) | −0.0021 | 0.28 |
| the same, slot 14 | 81% | −0.124 (0.022) | −0.0022 | 0.37 |
| the same, slot 12 | 74% | −0.138 (0.021) | −0.0018 | 0.41 |
| the same, slot 10 | 67% | −0.192 (0.022) | −0.0020 | 0.57 |
| the same, slot 5 | 57% | −0.240 (0.022) | −0.0019 | 0.71 |
| the same, slot 1 | 50% | −0.286 (0.022) | −0.0019 | 0.85 |
| Natural in a related position, slot 1 | 67% | −0.199 (0.022) | −0.0020 | 0.59 |
| Other ratings as saved, slot 15 | 85% | −0.090 (0.020) | −0.0020 | 0.27 |
| the same, slot 14 | 62% | −0.268 (0.020) | −0.0024 | 0.80 |
| the same, slot 10 | 52% | −0.328 (0.020) | −0.0023 | 0.98 |
| the same, slot 1 | 43% | −0.410 (0.020) | −0.0024 | 1.22 |
| Every rating at 10 | 29% | −0.469 (0.020) | −0.0022 | 1.40 |
| Every rating at 1 | 17% | −0.719 (0.021) | −0.0029 | 2.14 |

- The related arm (slot 1) and the unrelated arm at slot 10 keep the same share (67%) and cost the same (−0.199 and
  −0.192).
- With other ratings as saved, the result steps between 15 and 14 (−0.090 to −0.268) exactly as the number does. With
  every man natural elsewhere there is no step (−0.094 to −0.124, a difference of 0.030 with SE 0.03).
- The loss is in attack: at slot 10, natural elsewhere, xG for falls by 0.31 a game and xG against rises by 0.09.
- The first substitution comes at the same minute in every arm (68 or 69 against 68).

**Within one position** (11,985 random replays, other ratings as saved): a lowered starter who keeps under 35% of
his number costs −0.070 a game (t −19); 35-55%, −0.030 (t −6.0); 55-75%, −0.018 (t −4.6). The same order holds inside
the strikers (−0.106, −0.043, −0.026) and the centre backs (−0.080, −0.023, −0.033).

### 2. Where the first run went wrong

Run A lowered the slot rating and left the rest as saved. Its costs (slot 15: −0.102; 10: −0.348; 5: −0.416; 1:
−0.429; t −5 to −22) are measured correctly. But this squad's saved ratings are those of specialists: most starters
are rated 15 or more only where they play. Taking that rating away leaves them natural nowhere. By position, with
other ratings as saved (cost per starter at slot 10 and at 1, SE 0.01):

| Position | At 10 | At 1 | Number kept at 1 |
|---|---|---|---|
| Strikers | −0.070 | −0.102 | 24% |
| Centre backs | −0.032 | −0.065 | 38% |
| Central midfield | −0.034 | −0.025 | 36% |
| Full backs | −0.024 | −0.040 | 58% |
| Wide | −0.007 | +0.022 | 68% |

The strikers carry most of run A's cost, and they are the ones left natural nowhere.

**The realistic cost by position** (7,190 replays): the starters of one group at a time with slot ratings 1, natural
in one unrelated position; everyone else as in the reference. Groups go by the in-possession position.

| Slot | Starters a match | The group (SE) | t | One starter (SE) | Attribute points (SE) | A season | Number kept | xG for (group) | xG against (group) |
|---|---|---|---|---|---|---|---|---|---|
| Striker | 2.3 | −0.144 (0.021) | −6.7 | −0.063 (0.009) | 1.87 (0.27) | −2.9 | 52% | −0.22 | +0.09 |
| Central midfield | 2.3 | −0.077 (0.021) | −3.6 | −0.034 (0.009) | 1.00 (0.27) | −1.5 | 60% | −0.14 | +0.04 |
| Wide | 2.0 | −0.073 (0.021) | −3.5 | −0.036 (0.011) | 1.09 (0.31) | −1.7 | 54% | −0.11 | +0.05 |
| Centre back | 2.0 | −0.036 (0.022) | −1.7 | −0.018 (0.011) | 0.54 (0.33) | −0.8 | 61% | −0.05 | +0.03 |
| Full back | 1.4 | −0.019 (0.018) | −1.1 | −0.013 (0.013) | 0.40 (0.38) | −0.6 | 56% | −0.05 | +0.00 |

- **A stranger at striker costs about twice what one costs elsewhere.** Striker against central midfield, with the
  same number of starters: −0.067 (SE 0.021, t −3.2). Against wide, per starter: −0.027 (SE 0.010, t −2.7).
- **In defence the cost is small and not solid on its own** (t −1.7 and −1.1). Even the goals conceded hardly move.
- **Every group loses about the same share of its number** (39% to 48%), so a point of it is worth more at striker
  (−0.0052 expected points) than in midfield or wide (−0.0025, −0.0023) or in defence (−0.0013, −0.0006). The
  natural-nowhere strikers in the table above pay the same price per point (−0.0054).
- **The five groups sum to −0.349** against −0.286 for all ten at once. The five arms share one reference, so the sum
  is only good to about ±0.08; the two agree.
- **In the current tactic** (7 of the 24 matches) the three strikers are attacking midfielders out of possession, the
  two wide men are full backs out of possession, and there is no full-back group.

### 3. The earlier studies

- **Study 35's design on 27.2** gives what it gave on 27.1.1. One starter at 10 in his slot: −0.031 (t −3.9) levelled
  to 12 and −0.013 (t −1.8) as saved, against −0.016 originally; at 1, −0.030 and −0.016 against −0.025. The pilot
  found every written rating in the engine's input, and every changed replay differed.
- **Its "next to" and "elsewhere" terms** are small because one other rating at 15 or more is enough: it makes no
  difference to the number whether the rest are 10 or 1.
- **Studies 37 and 38** moved real players, or copied real players' ratings, so their men stayed natural somewhere.
  They found real moves cost a third to 0.6 of Study 35's rule, and 0.047 to 0.051 attribute points a rating point.
  This study's realistic curve gives 0.047 a point from 20 down to 5.
- **Study 17b** (27.0.1): ten starters capped at 10 in their own positions cost −0.10; every position capped at 10,
  −0.30. Here the same two states (other ratings as saved) cost −0.33 to −0.35 and −0.47.
  - **The game version is not the reason.** At the engine's 27.0.1 setting the same arms cost −0.339 (slot 10),
    −0.436 (slot 1) and −0.469 (every rating 10), SE 0.025: this study's 27.2 figures.
  - **The likely reason is the squad.** Study 17b capped the ratings of another squad on neutral ground. If its men
    were rated 15 or more elsewhere they kept about two thirds of their number, against half here; its order (own
    positions a third of every position) is roughly what the number gives for such men (a third of it lost against
    71%). Its template is not in the backup, so this could not be rerun.

### 4. How many at once

Each replay puts k starters chosen at random at 10 or at 1 in their slots (other ratings as saved).

| k | At 10 | Per starter | At 1 | Per starter |
|---|---|---|---|---|
| 1 | −0.040 (0.028) | −0.040 | −0.035 (0.028) | −0.035 |
| 2 | −0.092 | −0.046 | −0.053 | −0.027 |
| 4 | −0.131 | −0.033 | −0.183 | −0.046 |
| 6 | −0.188 | −0.031 | −0.231 | −0.038 |
| 8 | −0.285 | −0.036 | −0.341 | −0.043 |
| 10 | −0.369 (0.028) | −0.037 | −0.422 (0.028) | −0.042 |

A fit with k and k squared: the squared term is −0.0003 (t −0.4) at 10 and −0.0009 (t −1.3) at 1. One starter costs
−0.032 (SE 0.006) at 10; ten cost −0.343 (SE 0.019). The costs add up.

### 5. Game version

| Arm (ten starters, other ratings as saved) | 27.2 | 27.1.1 setting |
|---|---|---|
| Slot 15 | −0.102 (0.020) | −0.077 (0.019) |
| Slot 10 | −0.348 (0.020) | −0.360 (0.020) |
| Slot 1 | −0.429 (0.020) | −0.436 (0.020) |
| Every rating 1 | −0.722 (0.020) | −0.707 (0.019) |
| Every attribute −3 | −1.006 (0.019) | −0.939 (0.019) |

### 6. The stored record, and the saved file

- **The record** (the tactical-effectiveness record the game builds before kick-off): holding Role Suitability at 100,
  50 or 10, or Capability at 10, replays the reference seed for seed. Holding the overall value at 90, 50 or 10 costs
  −0.023, +0.001 and −0.003 (SE 0.019).
- **Two saves of one fixture** with different line-ups: the 17 and 18 players in both saves have identical attributes
  and ratings in the file, including the 5 and 2 who changed slot. The file holds nothing adjusted for position.
- **One edit:** setting one starter's slot ratings to 1 changes his kick-off record in the fields above and in a few
  lists nearby. The engine works these out itself, in the lab as in the game.
- **The goalkeeper** (a control): rated 10 for goalkeeper he costs −0.32 real points a game (t −7.3, +0.53 goals
  against); at 1, −0.66. Expected points hardly see it (−0.06, −0.13), as in Study 21b.

### 7. The saved line-ups, and the two phases

| | Current tactic (12 matches × 100) | Older tactic (24 × 60) |
|---|---|---|
| Ratings as saved, against all natural | −0.083 (0.021), t −3.9 | −0.044 (0.019), t −2.4 |
| Starters a match under 10 in a slot rating | 4.2 | 1.1 |
| Number kept | 90% | 95% |
| Per point of the number lost | −0.0028 | −0.0029 |
| The old rule predicts (0.05 a point, held at 5, phases averaged) | −0.082 | −0.031 |
| The 12 December curve predicts | −0.135 | −0.050 |

On the current tactic, for the eight starters whose two positions differ (the other rating at 20):

| | In possession | Out of possession |
|---|---|---|
| As saved | −0.030 (0.021) | −0.033 (0.021) |
| At 10 | −0.068 (0.021), t −3.2 | −0.071 (0.021), t −3.3 |
| At 1 | −0.047 (0.020), t −2.3 | −0.089 (0.021), t −4.3 |

**The same arms again on 150 new seeds, with both ratings low** (12,558 replays; pooled with the table above where
the arm is in both, 2,990 replays an arm):

| Eight starters with two positions | At 10 | At 1 |
|---|---|---|
| In possession only, new seeds | −0.032 (0.017) | −0.051 (0.017) |
| Out of possession only, new seeds | −0.068 (0.017) | −0.059 (0.017) |
| In possession only, pooled | −0.046 (0.013) | −0.049 (0.013) |
| Out of possession only, pooled | −0.069 (0.013) | −0.071 (0.013) |
| Both, other ratings as saved | −0.238 (0.017) | −0.288 (0.017) |

- **Both ratings count.** Out of possession costs a little more (−0.070 against −0.048 over both levels; the
  difference is 0.022, SE 0.009, t 2.4). Study 35 found both count about equally.
- **One low rating costs 0.22 attribute points a starter (SE 0.04), the same at 10 as at 1.** The other rating is 20,
  so he is natural in a related position and plays there in the other phase. Half the realistic cost of both low
  would be 0.29 at 10 and 0.30 to 0.43 at 1.
- **Both low costs four to five times one low**, but that arm leaves most of the eight natural nowhere again (other
  ratings as saved; they keep 45% of the number). It is not what a real player costs.
- **With real ratings the two phases add up:** in-possession ratings as saved −0.030, out-of-possession as saved
  −0.033, both as saved −0.083 (which also includes the two starters with one position).

**Why the kick-off number missed this.** The number of each two-position starter was read 80 times a match in six
matches, one play an arm (first half used, before the substitutions):

| | Kick-off: points lost by the eight | In play: points lost (share) | Expected at −0.0020 to −0.0029 a point | Measured |
|---|---|---|---|---|
| In-possession rating 1 | 80 | 17 (8%) | −0.034 to −0.050 | −0.049 (0.013) |
| Out-of-possession rating 1 | 0 | 23 (10%) | −0.046 to −0.067 | −0.071 (0.013) |

- In play each starter's number moves between a high and a low level, many times a half. In the reference it does
  not move.
- Which rating pulls it down more depends on the slot. A centre back who steps into defensive midfield: the
  in-possession rating (14% lost against 2%). A central midfielder who drops to defensive midfield: the
  out-of-possession rating (11% against 1%). A striker who drops to attacking midfield or wide: both (7-17% and
  12-18%). A wide midfielder who drops to full back: both, less (3-6% and 6-10%).
- So results follow the number here too, once it is read through the match. The kick-off read is good for starters
  with one position and for both ratings low.

### 8. By strength of the favourite

In run A the cost is larger in closer matches: slot 10 costs −0.43 in the half of the fixtures where the reference
expects fewer points and −0.26 in the other half; slot 1, −0.47 and −0.39. The current tactic's friendlies show
smaller costs than its league and cup matches for the same reason.

## Caveats

- **One squad,** in two tactics, as the favourite in most matches (the reference expects 1.9 to 2.0 points a game).
- **The number is read, not understood.** Its two offsets are for 27.2.0 and were found by comparing records; the
  function that sets it was not traced. Results follow it, which does not prove the engine plays by it.
- **Positions covered** by the map of related positions are those of the two tactics as in-possession slots: full
  back, centre back, defensive, central and wide midfield, wide attacker, striker. Wing back and attacking midfield
  centre appear only as the other position.
- **Each paired arm shares its reference's luck** (about ±0.02).
- **The related arm** picks, for each starter, the other position that keeps his number highest. For strikers that
  position is no better than any other.
- **Ten at once.** The realistic curve puts all ten starters in the state; Section 4 shows the costs add up, in the
  as-saved state, and the five position groups sum to the ten within their error.
- **By position only at a rating of 1.** How the striker's extra cost shrinks toward a rating of 15 was not measured.
- **The number in play** was read in six matches, one play an arm. Enough to see it move, not to price each slot.

## Reproduce

```sh
P=port/validation/study47_position_check.py
.venv/bin/python $P build runs/s47a --team "Your Club" --exclude Friendly --matches 24 --seeds 60
.venv/bin/python $P run runs/s47a --workers 10 ; .venv/bin/python $P numbers runs/s47a ; .venv/bin/python $P report runs/s47a
.venv/bin/python $P build runs/s47v --team "Your Club" --exclude Friendly --seeds 60 --engine-word 0x1b010001 --arms ref,slot15,slot10,slot1,all1,attr-3
.venv/bin/python $P build runs/s47l --team "Your Club" --exclude Friendly --seeds 60 --arms ref,slot18,slot16,slot15,slot14,slot13,slot12,slot11,slot10,slot9,slot7,slot5,slot1
.venv/bin/python $P build runs/s47r --team "Your Club" --exclude Friendly --seeds 50 --arms ref,all1,far20,near20,slot1
.venv/bin/python $P build runs/s47x --team "Your Club" --exclude Friendly --seeds 50 --arms ref,far20+slot5,far20+slot10,far20+slot12,far20+slot14,far20+slot15,far20+slot17
.venv/bin/python $P build-count runs/s47n --team "Your Club" --exclude Friendly ; .venv/bin/python $P run runs/s47n ; .venv/bin/python $P report-count runs/s47n
.venv/bin/python $P build runs/s47g --team "Your Club" --exclude Friendly --seeds 50 --arms ref,far20@ST,far20@CB,far20@CM,far20@FB,far20@W
.venv/bin/python $P build runs/s47w --team "Your Club" --exclude Friendly --seeds 40 --engine-word 0x1b000100 --arms ref,slot10,slot1,all10,attr-3
.venv/bin/python $P relations runs/s47rel --team "Your Club" --exclude Friendly --matches 24      # no replays
.venv/bin/python port/validation/study35_position_neighbours.py build runs/s47b0 --part A --team "Your Club" --exclude Friendly --level 0   # Study 35's design, squads as saved (then pilot, run, report)
```

The current tactic's runs used a folder holding only its saved matches (`FM27_SAVED_MATCHES=<folder>`,
`--keep-repeats`); the second one adds `--seeds 150 --first-seed 101 --arms ref,ip1,oop1,ip1+oop1,ip10,oop10,ip10+oop10`.
The number in play comes from the host's roster trace (`FM27_MAC_ROSTER_TRACE_EVERY=300`, docs/RESEARCH.md).

Findings for the app: [`docs/app-findings/2026-12-13-position-rating-cost-real-players.md`](../app-findings/2026-12-13-position-rating-cost-real-players.md).
