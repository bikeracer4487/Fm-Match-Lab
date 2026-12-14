# Engine studies: plan and index

Questions about how FM27's match engine responds to what you control. Each study gets its own page here when it
finishes. Pages for studies still running say so.

| # | Question | Status | Page |
|---|---|---|---|
| 1 | What is each attribute worth? | **done** (27.0 and 27.0.1) | [01-attribute-values.md](01-attribute-values.md) |
| 2 | Are attribute values in real matches the same as in "everyone 12" tests? | **done**: levelling squads changes little; the test match shrinks most effects | [02-real-vs-levelled.md](02-real-vs-levelled.md) |
| 3 | What does tactical familiarity do? | **done**: familiarity = trained and played area values; training counts double | [03-tactical-familiarity.md](03-tactical-familiarity.md) |
| 4 | Do attributes matter more at high familiarity than at low? | **done**: no; attributes and familiarity add up | [04-attributes-x-familiarity.md](04-attributes-x-familiarity.md) |
| 5 | Of everything else we can change, what matters and by how much? | **done**: sharpness, condition, positions and cohesion lead; pressing trap and mentality confirmed | [05-everything-else.md](05-everything-else.md) |
| 6 | Do tactics differ, and does the best tactic depend on familiarity? | **done**: the team's own tactic (STORMBRINGER) is best; defensive presets far worse | [06-tactics-x-familiarity.md](06-tactics-x-familiarity.md) |
| 7 | How do tactics do against each other? | **done** (neutral ground: synthetic squads, other clubs' matches): every community tactic beats every preset; STORMBRINGER and ARGUS lead; Park the Bus last | [07-tactic-league.md](07-tactic-league.md) |
| 7b | An 18-tactic league: does it reproduce, and do particular matchups matter? | **done**: Study 7 reproduces; newer ZaZ Aces stronger; overall strength predicts almost every head to head | [07b-tactic-league-18.md](07b-tactic-league-18.md) |
| 8 | What do FM27's in-match Tactical Tweaks do, and does it depend on the opponent's tactic? | done | 08-tactical-tweaks.md |
| 9 | Are attribute values tied to the tactic? Physical and passing attributes under five playing styles | done | 09-attributes-by-style.md |
| 10 | Are attributes worth more together? Four groups of four, alone and together | **done**: no; groups add up, carried by Jumping Reach, Anticipation, Dribbling and Balance | [10-attribute-combinations.md](10-attribute-combinations.md) |
| 11 | Which hidden and personality attributes matter, and does Important Matches count in big matches? | **done**: Pressure (low) is the one clear effect; Consistency barely matters and is often not read; Dirtiness and Temperament drive cards | [11-hidden-attributes.md](11-hidden-attributes.md) |
| 12 | Are there thresholds? 13 attributes from 1 to 20 | **done**: mostly straight lines; Work Rate has a floor, Jumping Reach pays above 9-12, Pace and Acceleration diminish above 12; Strength works through goals, not xG | [12-thresholds.md](12-thresholds.md) |
| 13 | What is an attribute worth in each position, and is one player one-eleventh of the team? | **done**: no clear position-specific values; Jumping Reach pays everywhere; the first few jumpers are worth most | [13-value-by-position.md](13-value-by-position.md) |
| 13b | Attribute values by position from 50,000 random configurations (every attribute of every starter ±5 in every match), goalkeeper included | **done** (Gegenpress and Catenaccio): positions differ (Jumping Reach for centre-backs and strikers, Pace and Acceleration everywhere); goalkeeper Agility and Reflexes each about −0.8 to −1.1 goals a season per level in both styles; the style changes the sizes, not the order | [13b-value-by-position-random.md](13b-value-by-position-random.md) |
| 14 | Do attribute values and rankings hold for strong and weak sides, favourites and underdogs? | **done**: yes; same ranking at every strength (rank correlation 0.84), no attribute differs (p 0.81) | [14-team-strength.md](14-team-strength.md) |
| 14b | Are attributes worth the same from the Premier League to the National League? | **done**: yes; Pace, Acceleration and Jumping Reach lead in every league; no attribute differs (p 0.86) | [14b-attributes-across-leagues.md](14b-attributes-across-leagues.md) |
| 15 | How big is home advantage, does it depend on the ground, and does morale matter? | **done**: home 1.54 v away 1.18 points (+0.21 xG); differs by ground, not by level; morale no measurable effect | [15-home-advantage-morale.md](15-home-advantage-morale.md) |
| 15b | Home advantage on 86 grounds: stadium size, pitch, or the match? | **done**: grounds of 40,000+ give +0.39 xG, smaller ones +0.15-0.18; pitch size nothing; the same stadium differs from match to match | [15b-home-advantage-by-ground.md](15b-home-advantage-by-ground.md) |
| 17 | Does an unfamiliar in- or out-of-possession position cost more? (and 17b: where the cost of playing out of position comes from) | **done**: neither measurably; other-position ratings and the goalkeeper's rating carry the cost | [17-positions-in-and-out-of-possession.md](17-positions-in-and-out-of-possession.md) |
| 19 | Which tactic suits which club? A whole real season with each preset, for a favourite, an underdog and a National League side | **done**: Gegenpress, Control Possession and Fluid Counter-Attack lead for all three (rank correlation 0.95); Park the Bus last; tactics matter most lower down (31 points a season) | [19-a-season-per-tactic.md](19-a-season-per-tactic.md) |
| 20 | Does Current Ability play a role in the match? | **done**: no; CA 40-200 with attributes fixed changes nothing measurable, alone or with Passing or Decisions | [20-current-ability.md](20-current-ability.md) |
| 21 | What makes a goalkeeper good? Eighteen attributes alone, all together, and the position rating (21b) | **done**: no single attribute clear; all +5 together +4-5 points of save rate, +0.26 points per game; position rating 10 concedes +0.69 goals per game | [21-goalkeepers.md](21-goalkeepers.md) |
| 24 | Which tactical familiarity areas are worth training? One area at a time (24), then every area at a random level (24b), Gegenpress and Control Possession | **done**: in-possession shape and pressing trap matter most in both styles (about −0.08 xPts per game each when neglected, t 6-7), line of engagement third; raising any area above 50 gains nothing | [24-familiarity-areas.md](24-familiarity-areas.md) |
| 25 | What is each familiarity area worth at every level (8 to 95, the pies on the Tactical Effectiveness panel)? Every area at random, 80,000 matches | **done**: in-possession shape and pressing trap each worth 6-7 points a season from bottom to top, most of it from crossing the middle (37 → 58: about 4.5); line of engagement about 3 (keep above 40); chance creation about 1 above 70; the rest within a point; overall, buy-in and next-match information nothing; the opponent's familiarity matters as much; areas add up | [25-familiarity-every-level.md](25-familiarity-every-level.md) |
| 26 | Do player traits change results? 25 traits added to or removed from the whole squad | **done**: no (all \|t\| < 2); traits change the style as their names say (Shoots From Distance +4.6 shots a game, no xG gain) | [26-traits.md](26-traits.md) |
| 27 | What are Pressure, Professionalism, Sportsmanship and Temperament worth? Each at 1 and at 20 for the whole squad | **done**: Pressure 1 costs −0.68 points a game (t −6.8), mostly finishing; Professionalism 1 −0.41, Sportsmanship 1 −0.26 (cards, broken play); Temperament 1 +0.4 cards; values at 20 add little | [27-personality.md](27-personality.md) |
| 28 | What are Stamina and Natural Fitness worth within a match? | **done**: Stamina −5 costs −0.33 points a game (t −3.4, mostly conceding), +5 gains little; Natural Fitness changes nothing (600 identical replays) | [28-stamina-natural-fitness.md](28-stamina-natural-fitness.md) |
| 29 | Max the two leading familiarity areas or spread training? Three splits head to head | **done**: spreading wins: the two leading areas at 85-87 and four others at 42 beat 100 and 28 by +6.8 expected points a season (t 7.7); an even split at 42 is worst | [29-training-split.md](29-training-split.md) |
| 30 | What did the 27.1 update change in the match engine? | **done**: matches a little scrappier: pass completion −0.8 points, +1.6 lower-quality shots, cards +0.4, xG and results unchanged; 27.0.1 behaviour is still in the game and replays exactly | [30-game-update-27-1.md](30-game-update-27-1.md) |
| 31 | What does one starter below 100% condition or sharpness cost, and does it depend on ability, the player's quality or the tactic? 45,000 random replays, levelled squads and the user's own | **done**: one outfield starter at 80% condition costs about −0.07 expected points a game, at 60% −0.14 to −0.15 (about 7 a season); sharpness costs less (50%: −0.07); in attribute points the cost is the same in every run (60% condition = 4.3 points worse on every attribute, sharpness 35% = 2.7); a player better than the others loses more, about half as much more as a multiplying factor predicts; condition the same under three tactics, the user's own tactic pays a little more for mild unsharpness; no position has its own curve | [31-player-condition-sharpness.md](31-player-condition-sharpness.md) |
| 32 | Does jadedness cost anything in a match? The whole squad at −500 to 1,500 | **done**: nothing up to 400; from 500 a growing cost (whole squad at 700: −0.34 expected points a game, at 1,000 −0.66); per player modest, 700 ≈ 90% condition, 1,000 ≈ 85% | [32-jadedness.md](32-jadedness.md) |
| 33 | What does one player's rating for the position he plays cost? 10,000 random replays | **done**: small, about a straight line: one outfield starter at 15 −0.014 expected points a game, at 10 −0.018, at 5 −0.033 (at most about 1 attribute point); no position differs; the larger out-of-position cost is in the ratings of the positions around the slot (Study 17b) | [33-position-familiarity.md](33-position-familiarity.md) |
| 34 | A jaded player who is also unsharp: the kick-off drop in sharpness (453 readings) and the cost of the two together (17,975 random replays) | **done**: at kick-off the engine lowers a jaded player's sharpness by 1 point per 20 jadedness above ~383, not below 50% (a player under 50% is lifted to it); costed at that effective sharpness, nothing solid is left for jadedness (at most 0.25 attribute points, t 1.7); separate sharpness and jadedness costs overstate an unsharp jaded player by 0.73 (t +5.0); one starter at 600-850 costs 0.8-1.1 attribute points, as Study 32 ÷ 11 | [34-jadedness-and-sharpness.md](34-jadedness-and-sharpness.md) |
| 35 | What does a player out of position cost, counting the positions around his slot? 14,972 random replays and 11,845 swap replays | **done**: the slot's own rating costs at most about 0.9 attribute points (−0.025 expected points a game at 1, t −3.2; flat below 5); the ratings next to it and elsewhere about 0.3 a group (t −2.8 pooled); all at 1, 1.3 points (×0.86 for the app, against its ×0.10); costs add up, and ten players reproduce Study 17b; both phases count; real swaps cost a fifth to a half of what this rule predicts, so the rule is an upper bound | [35-position-neighbours.md](35-position-neighbours.md) |
| 36 | Condition lost in a match: the engine's in-match condition found and checked against the game, then 8,983 random replays | **done**: an outfield starter loses 29.7 points over a whole match (96 minutes), the game stores 6 back afterwards (23.7 net); a fixed number of points, not a share; Stamina 0.60 a level, Work Rate +0.24, Natural Fitness nothing; GK 0.37 of an outfield player, outfield positions within 3 points; tactics under 1.5 points; the engine changes neither sharpness nor jadedness | [36-condition-loss.md](36-condition-loss.md) |
| 37 | Two real starters exchange slots, with their own attributes: six swaps, whole and split into ratings and attributes, 42,403 replays | **done**: a far swap costs about a third of the lab's prediction (centre back and striker: −0.043 expected points a game, 1.26 attribute points for the two, against 2.57); the position ratings carry almost all of it, the attributes moved with the player about nothing (0.19, SE 0.34); the parts add up; real swaps cost 0.2-0.5 of Study 35's rule | [37-real-swap.md](37-real-swap.md) |
| 38 | Any squad member in any slot: each outfield slot at random takes another squad member's attributes, ratings or both (copied), 39,927 replays | **done**: who stands where is worth about half of how good the man is (out of his group 0.45-1.2 attribute points a player); Study 35's familiarity rule at 0.62 (SE 0.06) of its size on real squads; Study 13b's values right in size (1.10), their position part about half (0.57); the parts add up; position costs chances scored, not conceded; the feet nothing measurable | [38-any-slot.md](38-any-slot.md) |
| 39 | Injuries in a match: the engine's injury found (incident type 6), counted over 1,995 replays, then 39,982 random replays drawing condition, sharpness, jadedness and Injury Proneness | **done**: condition at kick-off drives injuries but only below about 75% (×1.3 at 75-79%, ×1.5 at 70-74%, ×2.7 at 65-69%, ×6 at 60-64%), late in the match when in-match condition is low; jadedness ×1.12 at most; sharpness only through condition; Injury Proneness ×1.5 for 16-20 against 1-5; risks multiply; substitutes are hurt at a fresh starter's rate a minute; every injury ends the player's match; length of absence not in the engine | [39-injuries.md](39-injuries.md) |
| 40 | What each attribute is worth in each slot of the saved tactic: Study 13b again on the owner's squads and tactics, every attribute and the weaker foot −4/0/+4 at random, 39,960 replays | **done**: the same order as Study 13b and the forum (correlations 0.86 and 0.94); pace and stamina worth more for wingers, full backs and midfielders; against the app's emphasis on its own footing, the striker and full backs agree, the DM wants less Jumping Reach and Acceleration, the centre back less Stamina, the wide men more (corrected 3 December); no bend within ±4; the weaker foot nothing; goalkeeping and finishing show only in real points (Agility 0.63, Reflexes 0.47 a season) | [40-saved-tactic-values.md](40-saved-tactic-values.md) |
| 41 | Does the lineup app's eleven win more than simpler picks? The app's own selector (commit 7228d6b) against the saved eleven and a pick by position rating, and with one rule off at a time; fitness as saved and drawn as in a busy run of fixtures, 32,406 replays | **done**: with tired players the app beats a pick by rating by +0.18 expected points a game (t 15.7, 8 a season) and the saved eleven by +0.17, almost all from looking at fitness (the app ignoring fitness: +0.02); with everyone fit the picks are equal (±0.025); a 70% condition floor beats 85% by +0.03 (t 3.0); the familiarity cost earns its place (−0.05 without it, t −4.4); the role share 0.08 or 0.30 makes no difference | [41-app-lineup.md](41-app-lineup.md) |
| 42 | Does a player's fit to his role matter? Each outfield slot's in- and out-of-possession roles and its man changed at random, set against the app's own position and role scores, 23,968 replays | **done**: the fit to a role is worth about 5% of a rating (role share 0.06, SE 0.04, once each role's own effect is taken out), confirming the app's move from 0.30 to 0.05; the role chosen matters more than the fit (striker Poacher +0.022 a game against Target Forward −0.024; DM Screening Central Midfielder out of possession −0.031); the app's position score is on the right scale (5.4 points per attribute point); three role names differ between the app and the game | [42-role-fit.md](42-role-fit.md) |
| 43 | Does Stamina change what low condition costs? Each outfield starter at random condition (60-100%) and Stamina (±5), 15,968 replays | **done**: no; five more Stamina levels move the cost of 60-90% condition by −2% to +4%, none solid, and the one pooled fit points slightly the other way (t −2.3); the condition costs repeat Study 31's (90% 1.1, 80% 2.4, 70% 3.4, 60% 4.6 attribute points); Stamina worth +0.0048 expected points a level per starter at any condition (0.22 a season); the app keeps one condition curve | [43-stamina-condition.md](43-stamina-condition.md) |
| 44 | How large should the familiarity cost be, in play? The lineup app's selector (commit 5a1b2b5) at six sizes of `familiarityCost.perPoint` (0-0.075) and without its four emphasis cells, on 5,000 states (tired players, or 2-4 starters missing), 73,939 replays | **done**: keep 0.05; smaller costs lose (0.025 −0.012 expected points a game, t −3.1; no cost −0.062, t −11.6, 2.8 a season), while 0.0375 to 0.075 play the same (within 0.003, SE 0.003); the gain is in xG for; at 0.05 the app fields 0.39 starters a match rated under 6 at their slot; the emphasis cells worth +0.004 (t 1.5, weak) | [44-familiarity-cost-size.md](44-familiarity-cost-size.md) |
| 45 | The game's roles and duties, and the choice of role again: every role by phase and position as the game spells it, with the duties it allows (Part 0, no replays); Study 42's draw of roles on fresh seeds with each role at the game's duty or at none, 23,974 replays (Part C) | **done**: the app's role names are the game's; FM27 gives each role exactly one duty, so Study 42's duty 0 was one no tactic carries; 6 of Study 42's 18 role effects hold (Ball-Playing Centre-Back +0.013, Box-to-Box Midfielder +0.016, False Nine −0.019; out of possession Tracking Winger +0.012, Winger +0.009, Inside Outlet Winger −0.018), Poacher, Target Forward, Channel Midfielder and No-Nonsense Centre-Back do not; duty none against the game's duty changes nothing measurable (2 of 63 roles at 2 SE) | [45-roles-and-duties.md](45-roles-and-duties.md) |
| 46 | One fixed mentality, or one sized to the opponent? The user's current squad against all 74 of this season's fixtures (every opponent stronger, by 0-59 CA), each of the seven mentalities held for the whole match (the in-match manager resets mentality to Positive at kick-off, so the host holds it) and the assistant's in-match management, 17,745 replays | **done**: mentality barely matters; Very defensive to Attacking all within ±0.025 expected points a game of Positive (none solid), Very attacking −0.043 (t −2.7, concedes more); no rule by strength gap or venue beats keeping Positive out of sample (+0.004, t 0.3; best per fixture, an upper bound, +0.012); each step down trades chances for and against about evenly; the assistant's in-match changes equal Positive held | [46-mentality-vs-opponent.md](46-mentality-vs-opponent.md) |
| 47 | Were the position-rating studies right? All ten outfield starters at once at each slot rating, on FM27 27.2 and at the engine's 27.1.1 setting; Study 35's design again; 0 to 10 starters out of position at random; the engine's own number for a player in a slot read at kick-off; every starter natural in one other position (related or not) at seven slot ratings, and one position group at a time; one phase low against both; 147,250 replays | **done**: yes; a real player out of position costs 0.28 attribute points at a rating of 15, 0.57 at 10, 0.71 at 5, 0.85 at 1 (0.59 if his natural position is related), which is the old 0.05 a point held at 5; this study's first run read 1.04 at 10 because lowering a specialist's only natural rating leaves him natural nowhere, which the engine treats far worse; the engine keeps a live number per player that results follow (−0.002 to −0.003 expected points a point), and another position counts in it only at 15 or more; a stranger at striker costs about twice the average (1.9 attribute points) and in defence about half; one low rating of a slot's two costs 0.2 points when the other is natural; costs add up over players; no change from 27.0.1 to 27.2; the stored record is not read | [47-position-ratings-check.md](47-position-ratings-check.md) |
| 48 | What a player out of position costs by slot and by phase: each position group at slot ratings of 15, 12, 10, 5 and 1, defence against midfield, 1, 2, 4 or 10 at once, the captain, the closer against the easier fixtures (random design, 79,863 replays on 50 fixtures); each phase of a two-position slot on the current tactic (29,915); attacking midfield centre and defensive midfield as slots on the earlier tactic (23,909); related positions on new seeds (10,789) | **done**: Study 47's curve holds (0.25 attribute points at 15, 0.59 at 10, 0.91 at 1); the striker pays 1.8 times the rest at every rating (SE 0.16; a fixed extra 0.46 fits as well); an attacking midfielder centre behind a lone striker costs more still (2.06 at a rating of 1, SE 0.28) and wide attackers' size differs by tactic (0.9 and 1.5 times the average); defence costs the same as midfield (−0.05, SE 0.14, at a rating of 1); several players add up (squared term t 1.0); a slot's two ratings add up, about 60% on the out-of-possession one (t 2.8); a related natural position takes a fifth off under a rating of 10 (t 4.2); the team-mate whose move lowers everyone's number is the captain, and in play it costs nothing extra (+0.006, SE 0.005); the cost in attribute points is the same in closer and easier fixtures; no saved match has a wing back | [48-position-cost-by-slot.md](48-position-cost-by-slot.md) |
| 49 | Does FM27 27.2 change what the lineup app relies on? Seven earlier studies' own configurations (Studies 31, 34, 36, 39, 40, 42, 43) replayed on 27.2.0 and set beside their 27.1.1 results, 95,524 replays; Study 34's kick-off drop read again | **done**: no; condition, sharpness and jadedness cost the same in attribute points (largest difference 0.17, SE 0.15, but for sharpness 35% at −0.32, t −2.0), a match takes 30.1 points of condition against 29.7, the kick-off drop is the same rule (386 against 383), attribute values by slot agree as two runs of one engine would (19 of 392 moved by 2 SE, 17.8 by chance), the role share stays near zero (0.02, SE 0.05); injuries are 1.19 times as frequent (SE 0.02; strikers 1.66 times) with the same shape by condition; an attribute point is worth about 8% more expected points (t 2.8) | [49-recheck-on-27-2.md](49-recheck-on-27-2.md) |
| 50 | What is one level of Finishing worth in goals and real points for a striker and a wide attacking midfielder, and is a level worth the same from 8 to 20? Finishing, Strength and Composure set to one level for one group in 16 paired arms on Study 40's 19 saved matches, 82,160 replays on 27.2.0 | **done**: a striker's level is +0.27 goals minus xG a season (SE 0.04) and 0.13 real points, a wide attacking midfielder's +0.13 (SE 0.04) and 0.06 to 0.07; expected points, shots and xG do not move; a straight line from 8 to 20 fits (strikers lean to more below 12, t 1.7) and the app's curve shape does not (p 0.008); Strength adds goals for wide men (+0.16, SE 0.06) and strikers (+0.27, SE 0.07), Composure for strikers (+0.17, SE 0.08); a lead that Finishing is worth most where the tactic puts the shots | [50-finishing-by-level.md](50-finishing-by-level.md) |
| 51 | Between real forwards, is the better man worth more at striker than at wide or central attacking midfield, and does the forward with more Finishing score more? Study 38's method on the forward slots only: each takes another squad forward's attributes half the time; 73 saved matches, 59,940 replays on 27.2.0; data files for the app's own scoring | **done**: no premium at striker: Study 13b's position values hold at 1.00 (SE 0.10) at striker slots and 1.58 (SE 0.14) at the other forward slots (ratio 0.64, SE 0.08), one value an attribute for every position gives 1.09 (SE 0.15), current ability 0.51 (SE 0.13); Finishing among real forwards is +0.21 goals minus xG a season a level at striker (SE 0.065), but the forwards with more of it bring fewer chances, so total goals and points do not move | [51-real-forwards.md](51-real-forwards.md) |

## Common design

Unless a page says otherwise, every study uses the same set-up.

- **Bases: real saved matches.** Ten matches of a Premier League team ("the team") the game saved on holiday under 27.0 (Fleetwood, Brentford,
  Burnley, Chelsea, Man City, Stoke, Man Utd, Norwich, West Ham, Young Boys), replayed on the 27.0.1 engine. Each
  match keeps everything stored in it: both squads, both tactics, fitness, morale and the opponent's selection.
- **In-match decisions are live.** In these matches the assistant and the AI substitute and adjust during the match,
  as with an instant result (checked: different seeds give different substitutions).
- **Paired comparison.** Each condition changes one thing for the team only and replays every match on the same 30
  seeds as the unchanged version. The effect is the average paired difference over 10 × 30 = 300 matches. The t value
  says how clearly it differs from zero: |t| ≥ 2 is about 95% confidence, and |t| ≥ 3 is solid.
- **Outcomes:** points per game (ppg), expected-goal difference (xGD), goals for and against, shots and xG per shot.
  xGD is the most sensitive; ppg is what you ultimately care about but is noisier.
- **Resolution:** with 300 pairs, effects of about 0.1 ppg or 0.1 xGD can be detected. Smaller ones read as "no
  clear effect", not as "no effect".
- **Many comparisons:** a study with 100 conditions will show a few |t| ≈ 2 results by chance. The pages call out
  only effects that are large, consistent in direction (both +5 and −5) or confirmed with more seeds.
- **Limits:** all bases are one club, mostly Premier League matches, so results describe a lower-table side
  against stronger teams.

Throughput is about 5,400 matches per hour on this machine (6 workers). Running costs are noted per study.

## Study 1: attribute values

Each of the 54 non-position attributes is moved by ±5 in-game points (±25 stored) for the team's whole squad and
clamped to 1–20. That gives 109 conditions × 300 = 32,700 matches, about 6 hours.

**Done.** Pace and Acceleration lead by far (about +0.07 ppg and +0.10 xGD per point), followed by Jumping Reach,
Stamina, Anticipation, Dribbling and Concentration. Finishing converts chances rather than creating them, and most
technical attributes show no clear effect. 27.0.1 matches 27.0 (r = 0.98). See
[01-attribute-values.md](01-attribute-values.md).

## Study 2: real matches against "everyone 12" tests

**Done.** Earlier tests on the original tool's sample match, with every attribute levelled to 12, suggested that
physical attributes dominate and mental ones barely register. Study 2 shows that this came from the test match,
not the engine: in real matches Anticipation and Concentration are clearly rewarded, even with every player levelled
to 12, while on the sample match most effects shrink and several vanish. Not every mental attribute matters
(Decisions, Teamwork, Determination and Flair show no clear effect anywhere). See
[02-real-vs-levelled.md](02-real-vs-levelled.md).

## Study 3: tactical familiarity

**Step 0: find the input (done).** Screenshots of the game's panel before two matches identified it. FM27's familiarity is
the Tactical Understanding part of Tactical Effectiveness: per-area values in the effectiveness record, plus
tactical ability and tactic complexity. See [03-tactical-familiarity.md](03-tactical-familiarity.md).

**Step 1: dose-response (done).** Untrained areas cost about 0.4 points per game; well-trained areas (around 75)
gain about 0.2, and more gains nothing. Match exposure counts about half as much as training. Complexity held alone
showed no clear effect. See [03-tactical-familiarity.md](03-tactical-familiarity.md).

## Study 4: attributes × familiarity

Take the six attributes with the largest xGD effects in Study 1 (Pace, Acceleration, Jumping Reach, Stamina,
Anticipation, Dribbling). Familiarity low = all eight tactical areas held at 20, high = 80. Move each by +5 and −5 at low and at high familiarity,
giving 6 × 2 × 2 conditions plus the two familiarity baselines, × 300 ≈ 7,800 matches (about 1.5 hours).

The interaction is (attribute effect at high familiarity) − (attribute effect at low familiarity), paired on the same
matches and seeds. A positive interaction means good players need a familiar tactic to show it. A negative one means
quality compensates for unfamiliarity.

## Study 5: everything else

A screen over every other input the app can change, each moved one step for the team only, 300 pairs each. Then
the 10–15 largest effects are rerun with 3× the seeds to confirm them and give tighter estimates.

| group | conditions |
|---|---|
| Start state | condition 80/90/100%, match sharpness 50/75/100%, morale low/high, team cohesion low/high, club cohesion low/high |
| Body | height ±10 cm, weight ±10 kg |
| Person | age, the 7 personality fields (professionalism, temperament, pressure, …) low/high, current ability ±20, reputation |
| Position | starters' familiarity with their position: natural → accomplished → unconvincing |
| Mentality | one and two steps more defensive and more attacking |
| Team instructions | every option of every in- and out-of-possession instruction, one at a time |
| Player instructions | the main ones by position group (e.g. full-backs "get further forward", forwards "shoot more often") |
| Opposition instructions | press all / none, tight-mark all |
| Set pieces | taker order, routine frequency, throw-in strategy |
| In-match management | assistant vs fixed tactic vs AI manager |

Cost: about 150 conditions × 300 ≈ 45,000 matches (8 hours) for the screen, plus about 2 hours to confirm.

The page ranks everything by effect on ppg and xGD, with the mechanism (shots, xG per shot, chances conceded), and
gives a short "worth changing / not worth it" summary.

## Study 6: tactics × familiarity

Run the installed FM27 presets (one per style, about 20) plus the user's own .fmf tactics on the team in the 10 real
matches, 300 pairs each. That gives a ranking on real matches, which the earlier tactic league (levelled squads, no
substitutions) could not. Once Study 3 has the familiarity input, each tactic also runs at low and high familiarity,
to see whether the ranking changes: some tactics may only pay off once learned.

Cost: about 6,000 matches per familiarity level (about 1 hour each).

## Order and timing

Studies 1, 3, 4, 6, 5 and 2 ran in that order on 10 and 11 November 2026, at about 6,500 matches per hour on six
workers; the Study 5 confirmation followed.

Each page states its design, results, interpretation, caveats and how to reproduce it.
