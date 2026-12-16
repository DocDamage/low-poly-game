# Chapter 4 — BENEATH AVALON: Mission specification

Design-level requirements; objective adapters must bind to verified existing scenes/jobs. Never require a missing resource or a stunt; use stated recovery. Keep narrative flags and traditional job rewards distinct.

## M16 — Descent (30m)
**Entry:** M15 committed; **Exit:** M17; **State:** RELAY_KNOWN, platform names; Anwar first case.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M16_O01 | inspect @ Concourse / Relay | Use existing labels to identify lights separate from fictional clock | RELAY_KNOWN |
| M16_O02 | puzzle @ Sump | Perform authored drainage puzzle with assistance option | safe level marker and task complete |
| M16_O03 | inspect @ Platform gate tiles | Record names and unlock authorized gate marker | platform roster clue |

**Failure/recovery:** Reset staged puzzle only, no timed death.
**Reward:** Concourse safety and technical evidence.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## M17 — The Lost Mail Car (35m)
**Entry:** M16 committed; **Exit:** X07; **State:** Dead Letters dives 1/2 imported, PROOF_WRECK, corroborates sixty.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M17_O01 | dive @ West River Shore/Deep | Gather Three Red Floats or read existing completed log | certified flow record |
| M17_O02 | dive @ East Shore | Inspect Torn Coupling via existing task or assisted mapping | PROOF_WRECK |
| M17_O03 | talk @ Safe shoreline | Compare car number and log independent corroboration | wreck/flow verified without altering case sequence |

**Failure/recovery:** Oxygen automatic recovery, optional separate salvage/task provenance.
**Reward:** Existing once-only salvage reward only if actually completed.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## X07 — The Ridge Survey (45m, after M17)
**Entry:** M17 committed; **Exit:** M18; **State:** NATURAL_ANCHOR_PROOF, evidence bonus. Explains separation of natural overlap and private exploit in M38.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| X07_O01 | navigate @ East Rock cave gate / chart | Choose supported path to Glass Grotto or survey fallback | gate entry or surface assisted review logged |
| X07_O02 | inspect @ Graph-connected cave marker | Record dated survey mark before private apparatus | NATURAL_ANCHOR_PROOF |
| X07_O03 | navigate @ Chart verified exit | Return safely and validate photo/log | survey corroboration committed |

**Failure/recovery:** Return via existing cave exit; no extra chamber completion forced.
**Reward:** Natural anchor evidence.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## M18 — The Four Chambers (40m, R4)
**Entry:** X07 committed; **Exit:** M19; **State:** PROOF_CONTINUITY_1, R4 route, cave exit acknowledged. Esc returns safely; progress saved.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M18_O01 | branch @ West Rock or Old Quarry or East Rock | Select law survey, street freight or independent accessible approach | R4 route saved and actual gate selected |
| M18_O02 | navigate @ Bell Pit / Pump Room / Deep Station / Echo Vault | Traverse actual connected path with rope markers or guided alternative | Meridian seal and car record observed |
| M18_O03 | inspect/navigate @ Safe exit | Compare seal and exit via cave chart | PROOF_CONTINUITY_1 |

**Failure/recovery:** Esc exit and resume, route graph never invented; optional survey fallback available.
**Reward:** Field proof, no duplicate Dead Letters reward.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## M19 — The Train That Waited (35m)
**Entry:** M18 committed; **Exit:** X08; **State:** TRAIN_READY, VALE_BOND evidence, original 1928 gate preparations.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M19_O01 | inspect @ Ironworks / Motor Row | Acquire insulated joint and brake handle via existing workshop props | parts confirmed |
| M19_O02 | train @ Depot to Platform 7 | Drive repaired train through two marked stops or assisted stop tutorial | two stop markers recorded |
| M19_O03 | inspect @ Platform 7 | Inspect warm lunch and ticket marked Vale | TRAIN_READY and VALE_BOND |

**Failure/recovery:** Retry from last stop; no score gate.
**Reward:** Rail operation unlocked, evidence.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## X08 — The Night Shift (45m, after M19)
**Entry:** M19 committed; **Exit:** M20; **State:** WORKER_LEDGER, crew support, recurring supplier contract. Corroborates modern fraud, establishes crew readiness.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| X08_O01 | job @ Motor Row / Foundry | Review duplicate work order and choose bench or supplier delivery | correct component signed for |
| X08_O02 | drive @ Verified northern road / depot | Transport authorized part, optional farm support order | safe delivery accepted |
| X08_O03 | talk @ Worker bench | Confirm crew handled repair and original ledger copy | WORKER_LEDGER and crew support |

**Failure/recovery:** Road rerouting and repair job fallback if route unavailable.
**Reward:** Regular contractor/delivery pay, no duplication.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## M20 — The Meridian Room (40m)
**Entry:** X08 committed; **Exit:** M21; **State:** CONSPIRACY_REVEALED, three evidence pillars acquired, next phase unlock; first public proof strength.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M20_O01 | talk @ Council / Meridian briefing | Hear public resilience pitch and compare proof pillars | minimum core pillars reviewed |
| M20_O02 | choice @ Private review area | Present consented or anonymous corroboration; hear Vale's role | Iris decision honored and conspiracy known |
| M20_O03 | escort @ Council exit | Guide residents during staged brief outage to safe marker | CONSPIRACY_REVEALED and exit clear |

**Failure/recovery:** If source unavailable use existing independent copies; safe reset.
**Reward:** Public proof opportunity, no instant conviction.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.
