# Chapter 3 — THE MISSING HOUR: Mission specification

Design-level requirements; objective adapters must bind to verified existing scenes/jobs. Never require a missing resource or a stunt; use stated recovery. Keep narrative flags and traditional job rewards distinct.

## M11 — Seven on the Dial (25m)
**Entry:** M10 committed; **Exit:** X05; **State:** PROOF_SIGNAL_1, OVERLAP_LESSON. Dex case continuation portable.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M11_O01 | puzzle @ Frequency / record shop | Tune interference and record first independent signal | waveform comparison saved |
| M11_O02 | navigate @ Water tower / Dixwell | Observe independent source at existing 07:00 overlap or wait | OVERLAP_LESSON |
| M11_O03 | inspect @ Signal record / optional Afterglow | Compare station call with existing clock and cabinet date | PROOF_SIGNAL_1 |

**Failure/recovery:** Wait until 07:00 through existing story control; no mandatory arcade win.
**Reward:** Signal lead and clock tutorial.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## X05 — Lights at the Pearl (45m, after M11)
**Entry:** M11 committed; **Exit:** M12; **State:** VISUAL_REPEAT, REMY_TRUST; distinct recording introduced for M12 and frame evidence for M14.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| X05_O01 | outing @ Neon Pearl / Frequency | Support artist's original show with timing or music activity | existing effect/printed frame comparison recorded |
| X05_O02 | puzzle @ Projection or record shop | Match repeating visual frame to signal log | VISUAL_REPEAT source saved |
| X05_O03 | talk @ Venue exit | Check guests leave normally and debrief tech | REMY_TRUST |

**Failure/recovery:** Use Frequency alternative if projection/venue inaccessible.
**Reward:** Venue relationship and additional independent clue.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## M12 — A Night at the Lyric (30m, R3)
**Entry:** X05 committed; **Exit:** M13; **State:** PROOF_SIGNAL_2, R3; concert expansion can later stage live band night as optional variant.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M12_O01 | branch @ Lyric/Frequency OR Undertow | LAW signed soundcheck; STREET witnessed gear delivery; independent Remy session | route-specific PA record |
| M12_O02 | puzzle @ Sound controls | Complete original phrase match or accessible comparison | comparison logged without performance score |
| M12_O03 | escort/talk @ Public venue exit | Help guests leave safely and request log consent | PROOF_SIGNAL_2 and R3 |

**Failure/recovery:** Replay phrase, venue fallback; no forced dance/violence.
**Reward:** Audio evidence and optional valid venue reward once.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## M13 — Mrs Bell's Fare (30m)
**Entry:** M12 committed; **Exit:** X06; **State:** FARE_TOKEN, BELL_ACCESS.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M13_O01 | drive @ Cab rank / Bell Street | Book Mrs Bell and stop near actual objective marker | fare delivered within overlap |
| M13_O02 | puzzle @ Vacant hotel entrance | Compare brass token and two-short-one-long signal | BELL_ACCESS |
| M13_O03 | talk @ Bell lobby | Meet Ruth and recover permission to return | FARE_TOKEN and Ruth dialogue |

**Failure/recovery:** If missed book again / wait; safe driver reset.
**Reward:** Brass fare, hotel access.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## X06 — Somebody Else's Yesterday (40m, after M13)
**Entry:** M13 committed; **Exit:** M14; **State:** WITNESS_CONTINUITY, FRANKIE_TRUST, JUNE_TRUST; later M39 changes if promise kept.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| X06_O01 | inspect @ Westville Open Studios / print works | Compare resident's volunteered portrait and archive photo | two copies with privacy flags |
| X06_O02 | talk @ Fairhaven | Bring tea tin and ask June what she remembers | JUNE_TRUST and witness continuity |
| X06_O03 | talk @ Cab rank | Listen to Frankie and archive only consented memory | FRANKIE_TRUST |

**Failure/recovery:** If source declines preserve independent image and no disclosure.
**Reward:** Optional relationship scene with M39 callback.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## M14 — The Empty House (35m)
**Entry:** X06 committed; **Exit:** M15; **State:** PROOF_HOUSING_1; resident protection; optional Dex legacy case.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M14_O01 | inspect @ Westville / Dwight | Compare occupied dwelling, work notice, archive sound | contradictory proof collected |
| M14_O02 | photo/talk @ Public street / print shop | Ask consent for record or anonymity, photograph physical evidence | privacy safe proof logged |
| M14_O03 | phone @ Current news | Review Ward's public statement against evidence | PROOF_HOUSING_1 |

**Failure/recovery:** Access via street, not mandatory climbing or private entry.
**Reward:** Housing corroboration and casebook hook.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## M15 — The Door They Forgot (30m)
**Entry:** M14 committed; **Exit:** M16; **State:** PROOF_ARCHIVE, CONCOURSE_OPEN. All route variants reconverge at Union.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M15_O01 | inspect @ Crossing | Observe call sequence with Otis | seven-chime evidence and hint |
| M15_O02 | puzzle @ Signal box and Stacks | Compare morning/evening editions and route switchboard | PROOF_ARCHIVE |
| M15_O03 | navigate @ Union | Descend to Concourse via verified waypoint | CONCOURSE_OPEN and entry checkpoint |

**Failure/recovery:** Wait or hint; return surface, retain clue.
**Reward:** Access to tunnel and chapter transition.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.
