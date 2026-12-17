# Chapter 2 — THE MAN IN THE PHOTOGRAPH: Mission specification

Design-level requirements; objective adapters must bind to verified existing scenes/jobs. Never require a missing resource or a stunt; use stated recovery. Keep narrative flags and traditional job rewards distinct.

## M06 — The Weight of Water (25m)
**Entry:** M05 committed; **Exit:** X03; **State:** PROOF_PHYSICAL_1; Sal case advances. New interactive marina extension can later expand this mission, but current Wharf/Jetty/Ferry is sufficient.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M06_O01 | job @ Wharf / Long Wharf | Complete crane or fisheries delivery shift | safe valid load marked |
| M06_O02 | inspect @ Pier / tide gauge | Compare repair claim with physical pier and water mark | independent field mark recorded |
| M06_O03 | talk @ Eddie's | Confirm supplier delivery and document procurement anomaly | PROOF_PHYSICAL_1 |

**Failure/recovery:** Use assisted quay inspection or authorized manifest review.
**Reward:** Existing job pay; Sal field corroboration.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## X03 — The Coast Isn't Lying (40m, after M06)
**Entry:** M06 committed; **Exit:** M07; **State:** INDEPENDENT_TIDE, additional physical/signal corroboration.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| X03_O01 | outing @ Billa Billa Paddle & Pay / Pearl Lab | Observe three reef markers by kayak or accessible shore route | three observations or certified shoreline review |
| X03_O02 | photo @ Tern Point / Juniper | Record an ordinary coastline observation without disturbing wildlife | observation logged, species not required |
| X03_O03 | inspect @ Cal's weather contact | Compare Billa and municipal tide times | INDEPENDENT_TIDE |

**Failure/recovery:** Stop kayak at gate; use surface fallback; no active storm outing.
**Reward:** Pearl Lab existing optional reward only when earned, signal corroboration.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## M07 — Two Routes to One Invoice (30m, R2)
**Entry:** X03 committed; **Exit:** X04; **State:** see authored scene choices; preserve preceding flags

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M07_O01 | branch @ Exchange/Council OR Mill River freight | LAW retrieve signed audit; STREET complete observed delivery; independent public record | route-specific record copy captured |
| M07_O02 | talk @ Worker / Ada | Ask worker consent to public attribution or private verification | consent recorded, independent corroboration retained |
| M07_O03 | inspect @ Chosen route contact | Compare owner numbers and duplicate lot signature | PROCUREMENT and R2 |

**Failure/recovery:** Resume route, rebook witness, privacy never blocks core proof.
**Reward:** Regular paid job or lawful contract per route; independent proof.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## X04 — The Van That Came Twice (45m, after M07)
**Entry:** M07 committed; **Exit:** M08; **State:** REPEATED_DELIVERY, EXTRA_PROCUREMENT_SOURCE, Iris contact reason; alternate evidence survives if witness privacy chosen.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| X04_O01 | branch @ Grand Avenue/Mill River OR Long Wharf | Trace duplicate delivery through lawful inspection or witnessed freight job | two route receipts and one physical delivery |
| X04_O02 | talk @ Neutral cafe / crew stop | Choose direct worker reimbursement or approved crew aid fund | job reward obligation logged once |
| X04_O03 | phone @ Room 309 contact | Compare client code and source contact invitation | REPEATED_DELIVERY and Iris contact received |

**Failure/recovery:** If contact unavailable call from neutral spot; preserve source privacy.
**Reward:** Crew trust and extra procurement evidence.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## M08 — The Brass Postmark (30m)
**Entry:** X04 committed; **Exit:** M09; **State:** import DEAD_LETTERS dive 0 if completed; POSTMARK; optional bird observation.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M08_O01 | inspect @ New Haven Green bandstand | Open or review Dead Letters postbag | postbag clue or existing opened log confirmed |
| M08_O02 | dive @ Lake Wintergreen | Complete existing brass postmark or arrange assisted shore mapping | verified postmark / corroboration |
| M08_O03 | inspect @ Shore/wharf | Compare survey mark to pier plans | POSTMARK with provenance |

**Failure/recovery:** Air recovery returns safely; already completed dive gets no duplicate payout.
**Reward:** Existing salvage payout only through existing system.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## M09 — The Source at 309 (35m)
**Entry:** M08 committed; **Exit:** M10; **State:** ROOM309, SOURCE_CONTACT, Iris protected/disclosed. No death softlock; later evidence fallback.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M09_O01 | navigate @ Paradise Hotel / Brass Key | Meet Iris at verified entrance / approved temporary set | ROOM309 source scene reached |
| M09_O02 | escort @ Hotel stair/fire escape route | Guide willing source through staged blackout via safe route | Iris arrives alive at approved safe location |
| M09_O03 | choice @ Cab / neutral public stop | Protect source or request willing disclosure; recover map copy | SOURCE_CONTACT + consent stored |

**Failure/recovery:** If interior unresolved use lobby safe set; fallback map from source message.
**Reward:** Trust and source evidence; fee-free escape ride.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## M10 — One Dollar (30m)
**Entry:** M09 committed; **Exit:** M11; **State:** PROOF_DEED, TRUST_CLAUSE; Eddie privacy/public. Ch3 time gate available.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M10_O01 | inspect @ Wharf / Eddie's | Retrieve or review existing dispatch case and deed box | deed available without duplicate collectible |
| M10_O02 | puzzle @ Quad / Kline of Inquiry | Compare seal/survey stone and test altered clause using original UV logic | TRUST_CLAUSE revealed |
| M10_O03 | choice @ Stacks / Eddie's | Keep private copy or publish permitted certified scan | PROOF_DEED with provenance |

**Failure/recovery:** Existing case retrieval and hint path; do not force fishing score.
**Reward:** Deed anchor; kitchen trust.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.
