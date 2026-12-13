# The game's roles: their names as FM27 spells them, where each is allowed, and the one duty the game gives each

**Status:** final
**Study:** docs/studies/45-roles-and-duties.md (Part 0) · **Runs:** none (no replays) · **Game:** FM27 27.1.1 · **Finished:** 3 December 2026
**Evidence label for the app:** FM27 game data (FM27 Match Lab, Study 45, Part 0)

## Parameters

| Parameter | Now (app) | Measured | Suggested | Confidence |
|---|---|---|---|---|
| role names in `fm27_roles.json` | "Half Back", "Wide Covering Central Midfielder", "Wide Covering Defensive Midfielder", "Box-To-Box Midfielder", … | all 79 of the game's roles are in the app's file, each spelled as the game spells it | no change. Study 42 said three differ: the lab's own labels differed (now corrected), not the app's | the game's own text |
| a role's duty | not modelled (the app's tactics name a role and no duty) | one duty a role: 73 of the 73 roles seen carry the same duty in every one of 4,356 cells | nothing to change: name the role, the duty follows | the game's own tactics |

## How to convert

- **Names:** use the "Game's name" column as the role's name. Where "Also spelled" lists another spelling, the game itself uses it
  elsewhere in its text (help pages, advice). Read both from saved tactics and training marks; write the first.
- **Duties:** FM27 gives each role one duty and the tactics screen offers no choice of duty. A role names its duty.
  The lab's own editor and Study 42 gave a changed role duty bits 0 ("none"), which no game-written tactic has (Study 45, Part C, measures what that did).
- **Where a role is allowed:** the game's eligibility depends on the formation. The table lists a role at a position if it is allowed there in any of
  the four contexts the lab's catalogue keeps; a context in brackets means the role is allowed there only then.

## What was measured

- **Names:** the game's English language file (`languages.fmf`, `english.ltc`), its table of role names (string ids 688068-688146),
  read in place. The lab's earlier labels came from its own spelling of the game's role ids (`src/catalog_en.py`), not from this file.
- **Duties:** the duty bits of every role cell in the 90 tactic presets installed with the game and in 54 saved matches
  (both sides, both phases): 4,356 cells. The bit names are the game's own (`OPDefendDuty`, `OPSupportDuty`, …, in its metadata).
- **Positions:** the game's role-eligibility function, called by the lab's host for every role and position (`--policy-audit`).

## In possession

| Game's name | Also spelled (in the game's text) | Lab id | Duty the game gives it (cells) | Positions | App's name |
|---|---|---|---|---|---|
| Advanced Centre-Back |  | `AdvancedCentreBack` | never seen in a game-written tactic | DC, DCL, DCR | same |
| Advanced Playmaker |  | `AdvancedPlaymaker` | Attack (12) | AMC, AMCL, AMCR, MC, MCL, MCR | same |
| Advanced Wing-Back |  | `AdvancedWingBack` | Attack (12) | WBL, WBR | same |
| Attacking Midfielder |  | `AttackingMidfielder` | Attack (118) | AMC, AMCL, AMCR, MC, MCL, MCR | same |
| Ball-Playing Centre-Back |  | `BallPlayingCentreBack` | Defend (171) | DC, DCL, DCR | same |
| Ball-Playing Goalkeeper |  | `BallPlayingGoalkeeper` | Support (90) | GK | same |
| Box-To-Box Midfielder |  | `BoxToBoxMidfielder` | Support (22) | DML, DMR | same |
| Box-To-Box Playmaker | Box-to-Box Playmaker | `BoxToBoxPlaymaker` | Support (14) | DML, DMR | same |
| Central Midfielder |  | `CentralMidfielder` | Support (32) | MC, MCL, MCR | same |
| Centre Forward |  | `CentreForward` | Attack (146) | ST, STL, STR | same |
| Centre-Back |  | `CentreBack` | Defend (192) | DC, DCL, DCR | same |
| Channel Forward |  | `ChannelForward` | Attack (65) | ST, STL, STR | same |
| Channel Midfielder |  | `ChannelMidfielder` | Attack (59) | AMC, AMCL, AMCR, MC, MCL, MCR | same |
| Deep-Lying Forward |  | `DeepLyingForward` | Attack (44) | ST, STL, STR | same |
| Deep-Lying Playmaker |  | `DeepLyingPlaymaker` | Support (97) | DMC, DML, DMR | same |
| Defensive Midfielder |  | `DefensiveMidfielder` | Defend (131) | DMC, DML, DMR | same |
| False Nine |  | `FalseNine` | never seen in a game-written tactic | ST, STL, STR | same |
| Free Role |  | `FreeRole` | Attack (6) | AMC, AMCL, AMCR | same |
| Full-Back |  | `FullBack` | Support (150) | DL, DR | same |
| Goalkeeper |  | `Goalkeeper` | Defend (81) | GK | same |
| Half Back |  | `HalfBack` | never seen in a game-written tactic | DMC, DML, DMR | same |
| Inside Forward | Inside forward | `InsideForward` | Attack (31) | AML, AMR | same |
| Inside Full-Back | Inside full-back | `InsideFullBack` | Defend (15) | DL, DR | same |
| Inside Wing-Back |  | `InsideWingBack` | Defend (9) | DL, DR, WBL, WBR | same |
| Inside Winger |  | `InsideWinger` | Support (134) | AML, AMR, ML, MR | same |
| Midfield Playmaker |  | `MidfieldPlaymaker` | Support (12) | MC, MCL, MCR | same |
| No-Nonsense Centre-Back |  | `NoNonsenseCentreBack` | Defend (36) | DC, DCL, DCR | same |
| No-Nonsense Goalkeeper |  | `NoNonsenseGoalkeeper` | Defend (27) | GK | same |
| Overlapping Centre-Back |  | `OverlappingCentreBack` | never seen in a game-written tactic | DCL (three centre backs, not one DM; three centre backs, one DM), DCR (three centre backs, not one DM; three centre backs, one DM) | same |
| Playmaking Wing-Back |  | `PlaymakingWingBack` | Support (9) | DL, DR, WBL, WBR | same |
| Playmaking Winger |  | `PlaymakingWinger` | never seen in a game-written tactic | AML, AMR, ML, MR | same |
| Poacher |  | `Poacher` | Attack (19) | ST, STL, STR | same |
| Second Striker |  | `SecondStriker` | Attack (6) | AMC, AMCL, AMCR | same |
| Target Forward |  | `TargetForward` | Attack (9) | ST, STL, STR | same |
| Wide Central Midfielder |  | `WideCentralMidfielder` | Support (9) | MCL, MCR | same |
| Wide Centre-Back |  | `WideCentreBack` | Defend (30) | DCL (three centre backs, not one DM; three centre backs, one DM), DCR (three centre backs, not one DM; three centre backs, one DM) | same |
| Wide Forward |  | `WideForward` | Attack (27) | AML, AMR | same |
| Wide Midfielder |  | `WideMidfielder` | Support (6) | ML, MR | same |
| Wing-Back |  | `WingBack` | Support (199) | DL, DR, WBL, WBR | same |
| Winger |  | `Winger` | Support (158) | AML, AMR, ML, MR | same |

## Out of possession

| Game's name | Also spelled (in the game's text) | Lab id | Duty the game gives it (cells) | Positions | App's name |
|---|---|---|---|---|---|
| Attacking Midfielder |  | `OPAttackingMidfielder` | Support (32) | AMC, AMCL, AMCR | same |
| Central Midfielder |  | `OPCentralMidfielder` | Support (87) | MC, MCL, MCR | same |
| Central Outlet Attacking Midfielder |  | `OPCentralOutletAttackingMidfielder` | Attack (3) | AMC, AMCL, AMCR | same |
| Central Outlet Centre Forward |  | `OPCentralOutletCentreForward` | Attack (12) | ST, STL, STR | same |
| Centre Forward |  | `OPCentreForward` | Support (246) | ST, STL, STR | same |
| Centre-Back |  | `OPCentreBack` | Defend (383) | DC, DCL, DCR | same |
| Covering Centre-Back |  | `OPCoveringCentreBack` | Defend (20) | DC, DCL, DCR | same |
| Covering Wide Centre-Back |  | `OPCoveringWideCentreBack` | never seen in a game-written tactic | DCL (three centre backs, not one DM; three centre backs, one DM), DCR (three centre backs, not one DM; three centre backs, one DM) | same |
| Defensive Midfielder |  | `OPDefensiveMidfielder` | Defend (277) | DMC, DML, DMR | same |
| Dropping Defensive Midfielder |  | `OPDroppingDefensiveMidfielder` | Defend (9) | DMC, DML, DMR | same |
| Full-Back |  | `OPFullBack` | Defend (302) | DL, DR | same |
| Goalkeeper |  | `OPGoalkeeper` | Support (98) | GK | same |
| Holding Full-Back |  | `OPHoldingFullBack` | Defend (19) | DL, DR | same |
| Holding Wing-Back |  | `OPHoldingWingBack` | Defend (11) | WBL, WBR | same |
| Inside Outlet Winger |  | `OPInsideOutletWinger` | Attack (4) | AML, AMR | same |
| Line-Holding Goalkeeper |  | `OPLineKeeper` | Defend (18) | GK | same |
| Pressing Central Midfielder |  | `OPPressingCentralMidfielder` | Attack (38) | MC, MCL, MCR | same |
| Pressing Defensive Midfielder |  | `OPPressingDefensiveMidfielder` | Support (13) | DMC (two centre backs or fewer, not one DM; three centre backs, not one DM), DML (two centre backs or fewer, not one DM; three centre backs, not one DM), DMR (two centre backs or fewer, not one DM; three centre backs, not one DM) | same |
| Pressing Full-Back |  | `OPPressingFullBack` | Support (15) | DL, DR | same |
| Pressing Wing-Back |  | `OPPressingWingBack` | Support (9) | WBL, WBR | same |
| Screening Central Midfielder |  | `OPScreeningCentralMidfielder` | Defend (10) | MC, MCL, MCR | same |
| Screening Defensive Midfielder |  | `OPScreeningDefensiveMidfielder` | Defend (24) | DMC, DML, DMR | same |
| Splitting Outlet Attacking Midfielder |  | `OPSplittingOutletAttackingMidfielder` | Attack (2) | AMCL, AMCR | same |
| Splitting Outlet Centre Forward |  | `OPSplittingOutletCentreForward` | Attack (10) | STL, STR | same |
| Stopping Centre-Back |  | `OPStoppingCentreBack` | Defend (1) | DC, DCL, DCR | same |
| Stopping Wide Centre-Back |  | `OPStoppingWideCentreBack` | Defend (2) | DCL (three centre backs, not one DM; three centre backs, one DM), DCR (three centre backs, not one DM; three centre backs, one DM) | same |
| Sweeper Keeper |  | `OPSweeperKeeper` | Attack (82) | GK | same |
| Tracking Attacking Midfielder |  | `OPTrackingAttackingMidfielder` | Defend (8) | AMC, AMCL, AMCR | same |
| Tracking Centre Forward |  | `OPTrackingCentreForward` | Defend (36) | ST, STL, STR | same |
| Tracking Wide Midfielder |  | `OPTrackingWideMidfielder` | Defend (9) | ML, MR | same |
| Tracking Winger |  | `OPTrackingWinger` | Defend (104) | AML, AMR | same |
| Wide Centre-Back |  | `OPWideCentreBack` | Defend (20) | DCL (three centre backs, not one DM; three centre backs, one DM), DCR (three centre backs, not one DM; three centre backs, one DM) | same |
| Wide Covering Central Midfielder |  | `OPWideCoverCentralMidfielder` | Support (7) | MCL, MCR | same |
| Wide Covering Defensive Midfielder |  | `OPWideCoverDefensiveMidfielder` | Defend (2) | DML, DMR | same |
| Wide Midfielder |  | `OPWideMidfielder` | Support (146) | ML, MR | same |
| Wide Outlet Wide Midfielder |  | `OPWideOutletWideMidfielder` | Attack (1) | ML, MR | same |
| Wide Outlet Winger |  | `OPWideOutletWinger` | Attack (1) | AML, AMR | same |
| Wing-Back |  | `OPWingBack` | Defend (40) | WBL, WBR | same |
| Winger |  | `OPWinger` | Support (77) | AML, AMR | same |

## Caveats

- **Six roles never appear in a game-written tactic:** Playmaking Winger, Covering Wide Centre-Back (OOP), Overlapping Centre-Back, False Nine, Half Back, Advanced Centre-Back. Their duty is not observed.
  Study 45 gives each the duty its family has (in possession: centre backs Defend, wingers Support, forwards Attack, Half Back Defend like the
  defensive midfielder; out of possession: every centre back Defend) and says so wherever they appear.
- **One language.** The English file only. The game also spells "Box-to-Box" and "Line-Holding Keeper" in some text; the role-name table is the
  one with every role once.
- **Positions by context.** The game checks the whole formation. The lab's catalogue keeps four contexts; others (for example two DMs and three
  centre backs together) follow the same function but are not listed separately.

## Not answered

- What the duty bits do in the engine when a tactic carries another duty than the game's: Study 45, Part C.

**History:** 3 December 2026: first version.
