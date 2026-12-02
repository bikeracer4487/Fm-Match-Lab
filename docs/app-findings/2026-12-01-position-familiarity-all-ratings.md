# Position familiarity over all fourteen ratings: the slot's rating costs at most about 0.9 attribute points, the ratings around it about 0.3 a group; the app's steps are far too harsh

**Status:** final (Parts A, C and D). Supersedes `2026-12-01-position-familiarity.md`.
**Study:** docs/studies/35-position-neighbours.md (with 33-position-familiarity.md) · **Runs:** runs/study35-partA, runs/study35-partD (not committed) · **Game:** FM27 27.1.1 · **Finished:** 1 December 2026 (Part A)
**Evidence label for the app:** FM27 measured (FM27 Match Lab, Studies 35 and 33; Study 17b agrees)

## Parameters

- E = the cost in attribute points: the cost in expected points ÷ 0.0315 (SE 0.0007), the value of one point on every
  attribute of an outfield starter in this run.
- Suggested factor = 1 − 0.105 × E, the design's exchange rate.
- The slot's figures are from the line fitted to both studies: E = 0.06 × (20 − max(rating, 5)).

| Parameter | Now (app) | Now (evidence) | Measured (xPts per game, t) | E | Suggested | Confidence |
|---|---|---|---|---|---|---|
| `familiaritySteps` minimum 18 | 1.00 | carried over | Study 33: +0.009 (+1.5) at 18 | 0.1 | 1.00 | solid |
| `familiaritySteps` minimum 15 | 0.95 | carried over | −0.006 (−1.2) at 15; Study 33 −0.014 (−2.3) | 0.3 | 0.97 | likely |
| `familiaritySteps` minimum 13 | 0.90 | carried over | Study 33: −0.031 (−5.2) at 13 (above the line, noise) | 0.4 | 0.96 | likely |
| `familiaritySteps` minimum 10 | 0.80 | carried over | −0.016 (−2.1) at 10; Study 33 −0.018 (−3.0) | 0.6 | 0.94 | solid (both studies) |
| `familiaritySteps` minimum 8 | 0.60 | carried over | Study 33: −0.023 (−3.8) at 8 | 0.7 | 0.92 | solid (line) |
| `familiaritySteps` minimum 5 | 0.35 | carried over | −0.023 (−2.9) at 5; Study 33 −0.033 (−5.7) | 0.9 | 0.91 | solid |
| `familiaritySteps` minimum 0 | 0.10 | carried over | −0.025 (−3.2) at 1; 5 and 1 differ by +0.003 (t 0.4) | 0.9 | 0.91 | solid |
| new: ratings next to the slot | none | none | mean of them 10 or below: −0.007 (−1.3) at 10, −0.009 (−1.7) at 1 | 0.25 | ×0.97 (optional, see the rule) | weak alone, likely pooled |
| new: every other outfield rating | none | none | mean of them 10 or below: −0.013 (−2.4) at 10, −0.008 (−1.4) at 1 | 0.3 | ×0.97 (optional, see the rule) | weak alone, likely pooled |
| `outOfPositionBelow` | 10 | derived | 10 in the slot costs 0.6 attribute points | 0.6 | keep 10 as a warning label; it is not a large cost | solid |
| `depthSolidFamiliarity` | 15 | derived | 15 costs 0.3, 10 costs 0.6, in both phases | 0.3 / 0.6 | 10 (×0.94); 15 is stricter than the engine needs | likely |
| `depthCoverFamiliarity` | 10 | derived | 1 costs 0.9; with every rating around it low too, 1.3 (−0.042, t −3.3) | 0.9 / 1.3 | 5, or no floor: anyone plays at ×0.86 or better | likely |
| `defensivePhaseWeightIP` | 0.5 | carried over | split starters, each phase at 1 alone: in possession −0.022 (−2.7), out of possession −0.029 (−3.5); in-possession share 0.43 (about 0.12) | n/a | 0.5 | likely |
| `otherPhaseWeightIP` | 0.7 | carried over | as above: the two cannot be told apart (difference t 0.6), and 0.7 is about 2 standard errors from 0.43 | n/a | 0.5 | weak |

Per season (× 46): one starter at 10 in his slot in every game costs about 0.75 expected points. At 1 in the slot
with every rating around it at 1, the cost is about 1.9.

## The rule

A player's cost at a slot, in attribute points:

    E = E_slot + E_next + E_other          (they add up: both interactions |t| < 1.5)

- **E_slot** = 0.06 × (20 − max(r, 5)), where r is his rating for the slot's position. That gives 0.3 at 15, 0.6 at
  10, 0.9 at 5 and below.
- **Split slots.** Where the slot's two positions differ, take 0.5 × E_slot(r_in) + 0.5 × E_slot(r_out).
  - At 10 this matches the measurement: each phase cost about half of the whole slot (0.28 and 0.26 against 0.52).
  - At 1 each phase measured about the whole slot's cost (0.71 and 0.93 against 0.80). The excess is not solid
    (t −2.2); see Caveats.
- **E_next** = 0.025 × (20 − max(m_next, 10)), where m_next is the mean of his ratings for the positions next to the
  slot. That is 0 at 20 and 0.25 at a mean of 10 or below.
  - Next to means the same strip one line away, or the same line one strip away.
  - The lines are D; WB/DM; M; AM; ST. The strips are left, centre and right.
  - The positions next to each slot:

| Slot | Next to |
|---|---|
| DL | DC, WBL |
| DC | DL, DR, DM |
| DR | DC, WBR |
| WBL | DL, DM, ML |
| WBR | DR, DM, MR |
| DM | DC, WBL, WBR, MC |
| ML | WBL, MC, AML |
| MC | DM, ML, MR, AMC |
| MR | WBR, MC, AMR |
| AML | ML, AMC |
| AMC | MC, AML, AMR, ST |
| AMR | MR, AMC |
| ST | AMC |

  For a split slot, use the positions next to either of its two, leaving out the two themselves.
- **E_other** = 0.03 × (20 − max(m_other, 10)), where m_other is the mean of every other outfield rating, leaving out
  the goalkeeper. That is 0.3 at a mean of 10 or below.
- **Factor** = 1 − 0.105 × E. The worst case, 1 everywhere, is E = 1.45, a factor of ×0.85. The measured figure is
  1.32 (SE 0.40), ×0.86.

**The app can leave out E_next and E_other.** Most players are already low around their own slot: the typical saved
natural's ratings fall 12.5 points short of 20 next to his slot and 17.3 elsewhere. So between two real candidates
for a slot, the "around" terms differ by at most 0.55 attribute points, and usually by much less.

- **A typical natural** with his saved ratings measured 0.20 (SE 0.20) against natural everywhere, so the app's ×1.00
  stands for him.
- **A specialist** (1 everywhere but his slot) measured 0.53 (SE 0.23). That is 0.33 more than a typical natural,
  about the app's threshold of 0.3.
- **So a versatile player should rate at most about ×0.03 above a specialist.** Reading only the slot's ratings is
  within the app's tolerance. If the app reads all fourteen ratings, the rule above is the measured shape. Its "around"
  part is not solid on its own (|t| 1.3 to 2.4 per level; 2.8 pooled).

## How to convert

Measured cost per level → E = cost ÷ 0.0315 → factor = 1 − 0.105 × E.

- **0.105 is the design's figure** from the app's own rating profile on the captured squad: one point lower on every
  attribute takes an outfield starter to ×0.898.
- **Study 33's figures** use its own attribute value (0.033). Its E values (0.35 at 15, 0.55 at 10, 1.0 at 5) agree with
  this run's (0.18, 0.52, 0.72) within one standard error at every level. The line 0.06 × (20 − max(r, 5)) runs between
  the two.
- **Form: a fixed cost.** Study 33 found that a better player does not lose noticeably more, so the factor can be
  computed once.
- **Per position: none.** No position group differs from the pooled result at |t| ≥ 3, in either study.

## What was measured

- **Matches.** 14,972 replays of 16 saved matches (the user's club and a Championship club from another save). Every
  player of both sides is levelled to 12 on attributes, and condition and sharpness are at 100%.
- **Draws.** In every replay, each outfield starter gets three independent draws.
  - The rating for his slot: 20 half the time, else 15, 10, 5 or 1.
  - The ratings next to his slot, set together: as saved (two fifths), or 20, 10 or 1.
  - Every other outfield rating, set together, with the same levels.
- **Split starters.** For the two starters a match whose positions differ in and out of possession, each phase is
  drawn on its own: 20, 10 or 1.
- **Attributes** are shifted ±3. One regression, with a constant per saved match.

## Caveats

- **Attributes that suit the slot less** are a separate cost, which the app's slot rating already covers. This
  measures the position rating alone.
- **Ratings are set together here; real ones are mixed.** The rule's linear steps between 10 and 20 for the ratings
  around the slot are an assumption: Part A tested only 20, 10 and 1, and 10 and 1 cost the same.
- **The "around" terms may overstate real, mixed ratings.** The rule gives a typical natural 0.55 attribute points
  from his saved ratings around the slot; measured directly, he costs 0.20 (SE 0.20).
- **Split starters at 1 in both phases** measured 1.64 (SE 0.40), more than the rule gives (0.9). The difference
  (t −2.2) is not solid, and these were different players from the others (two a match, in their own roles). The
  app's 0.5 weights fit the measurements at 10.
- **Study 17b adds up from these figures** (ten players: −0.36 against its −0.30). A whole team out of position costs
  ten times one player.
- **Levels not tested:** 2 to 4 in the slot (the rule takes them as 5, and 5 and 1 measured the same); 11 to 19 around
  the slot; 18 and 13 in the slot (Study 33 only).
- **Which positions around the slot carry the cost** (the design's Part B) was not run, because no single "around"
  term reached |t| 3. Part B splits the whole "around" cost into six relations; with that cost at about 0.3 attribute
  points a group, each relation would be below what the app can use.
- **Goalkeepers are not covered.** Their rating is shot-stopping and costs far more (Studies 17b and 21: at 10, about
  0.7 more goals conceded a game).

## The swap check (Part D)

Two starters exchange slots, each keeping his saved ratings, against the unchanged match: about 2,400 paired replays a
swap, 19 saved matches, every player levelled to 12. The rule above predicts each swap from both players' ratings.

| Swap | Measured, xPts (t) | Predicted by the rule, xPts (SE) | Difference (t) |
|---|---|---|---|
| Full back and winger (FB-W) | −0.015 (−1.0) | −0.062 (0.009) | +0.047 (+2.6) |
| Centre back and DM/MC (CB-M) | −0.024 (−1.5) | −0.083 (0.010) | +0.059 (+3.1) |
| DM/MC and attacking midfielder (MC-AM) | −0.009 (−0.6) | −0.065 (0.008) | +0.056 (+3.1) |
| Winger and striker (W-ST) | +0.009 (+0.6) | −0.029 (0.006) | +0.038 (+2.3) |

- **The rule overstates what a swap costs.** On average the four swaps cost −0.010 expected points a game, against
  −0.060 predicted.
- **Shared luck doesn't explain the gap.** All four share one unchanged match, whose own luck has a standard error of
  0.012, so the gap of +0.050 is about four times that.
- **The order is right, at about half the scale.** Compared with each other, which cancels the shared match, the four
  follow the rule at 0.56 times its size (SE 0.25). The centre back and midfielder swap costs most and the winger and
  striker swap least, in both.
- **So a real swap costs between a fifth and a half of what the rule says.** Per player moved to a slot he is rated 1
  at, that is roughly 0.2-0.4 attribute points rather than 0.8.
- **Why is not known.** The swaps use the two players' real, mixed ratings, while Part A set whole groups to one level.
  Part A's slot cost may also partly come from the teammates' random ratings around the player (the design limit "one
  player at a time").
- **For the app,** the rule is an upper bound on the cost of playing someone out of position. That is one more reason
  why its familiarity steps (×0.35 at 5, ×0.10 below) are far too harsh.

What this means for the parameters:

- **Use the rule's figures as the most a familiarity step should cost.** The suggested factors in the table are
  already mild (×0.91 at 5 and below), and the swaps say the truth is milder still.
- **The app could take half the rule's E** (×0.95 at 5 and below for the slot). That is within what Part D supports,
  but not solid; the difference from the table (about 0.4 attribute points at the lowest ratings) is just above the
  app's threshold.

## Not answered

- **How quickly a position is learned** (`learnabilityRules`): this happens between matches.

**History:** 1 December 2026: first version (Part A with Part C). Replaces `2026-12-01-position-familiarity.md`, whose
slot-only figures it confirms. Same day: Part D's swap check added; the rule overstates real swaps (final). Same day: Study 34, on the two clubs' own squads (not levelled), agrees: the slot at 10 −0.029 xPts and at 5 −0.028 (about 0.85 attribute points), and capping a real player's other ratings costs at most −0.006 (t −1.6). 2 December 2026: Study 37 (real squads, real swaps) confirms the rule overstates a move out of position: ratings-only swaps cost 0.22-0.54 of it; see `2026-12-02-real-swap.md`, which suggests half the rule for the slot.
