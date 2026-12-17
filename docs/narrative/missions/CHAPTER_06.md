# Chapter 6 — YESTERDAY'S CITY: Mission specification

Design-level requirements; objective adapters must bind to verified existing scenes/jobs. Never require a missing resource or a stunt; use stated recovery. Keep narrative flags and traditional job rewards distinct.

## M26 — Number Seven (30m)
**Entry:** M25 committed; **Exit:** X11; **State:** PASSENGER_ROSTER, VALE_SR_SEEN. No rescue finished yet.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M26_O01 | navigate @ 1928 Union | Meet period staff and Victor Sr.; confirm held train | VALE_SR_SEEN |
| M26_O02 | inspect @ Number Seven | Verify coaches, mail van and passenger count | PASSENGER_ROSTER |
| M26_O03 | talk/escort @ Platform | Ask consent for names and guide groups to waiting area | manifest protected and groups logged |

**Failure/recovery:** Redo manifest with help; no passenger harm required.
**Reward:** Roster, period route.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## X11 — Four Seats on Number Seven (45m, after M26)
**Entry:** M26 committed; **Exit:** M27; **State:** PASSENGER_STORIES, four callbacks, roster context.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| X11_O01 | talk @ 1928 platform | Meet Margaret, Elsie, Arthur, Sam via staged interactions | four volunteered entries match roster |
| X11_O02 | job @ Period market / waiting room | Bring approved food and locate key drawing in station log | supplies handed out and waiting route checked |
| X11_O03 | talk @ Platform lamp | Confirm four stories recorded without increasing count | PASSENGER_STORIES |

**Failure/recovery:** Assist route and optional consented record variants.
**Reward:** Four scripted callbacks for rescue/epilogue.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## M27 — A Name in Lead (35m, R6)
**Entry:** X11 committed; **Exit:** M28; **State:** PRINT_CHOICE warning/names, archival consequence. Pearl case.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M27_O01 | puzzle @ 1928 Print works / signal box | Match type plate and telegram warning | verified packet ready |
| M27_O02 | choice @ Press desk | Print warning or passenger names; keep alternate sealed record | PRINT_CHOICE committed |
| M27_O03 | inspect @ Mail record | Seal alternative information and confirm duplicate archive | historical proof not lost |

**Failure/recovery:** Try again, no incorrect permanent press result.
**Reward:** Print proof and downstream news variation.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## M28 — The Kitchen Before Eddie (40m)
**Entry:** M27 committed; **Exit:** M29; **State:** ORIGINAL_TRUST_SIGNED, ADA_FARE, market future anchors. Present Eddie inherits promise.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M28_O01 | job @ 1928 Exchange / Florist / waterfront | Use existing delivery/market interaction to bring flowers and supply | kitchen opening support |
| M28_O02 | inspect @ Survey stone and pier | Match legal boundary and marigold seal | trust boundary checked |
| M28_O03 | choice/inspect @ Deed signature | Sign trust on behalf of all under original puzzle | ORIGINAL_TRUST_SIGNED and ADA_FARE |

**Failure/recovery:** Use hint then assisted signature; no personal money required.
**Reward:** Historical title anchor.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## M29 — Exposure Seven (35m)
**Entry:** M28 committed; **Exit:** X12; **State:** PHOTO_CREATED, RUTH_ANCHOR, June/Ruth trust.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M29_O01 | inspect @ Bell darkroom | Load plate, read June's letter and check date | Ruth plate ready |
| M29_O02 | photo @ Pier seventh nail | Wait/assist tide line and match framing of customized player | PHOTO_CREATED |
| M29_O03 | choice @ Ferry / private packet | Add message to June or preserve plate exclusively | RUTH_ANCHOR and chosen message |

**Failure/recovery:** Replay exposure/assist; skip grants exact photo once.
**Reward:** Photo and relationship anchor.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## X12 — Letters for Tomorrow (45m, after M29)
**Entry:** M29 committed; **Exit:** M30; **State:** LETTER_ORIGIN, PUBLIC_SUMMARY_OR_PRIVATE_COPY; proof bonus only.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| X12_O01 | puzzle @ 1928 Print works | Make sealed archive and willing family copies | LETTER_ORIGIN |
| X12_O02 | job @ Period mail carriage / terminal | Deliver packet through actual venue interaction | packet delivery event separate from existing Dead Letters |
| X12_O03 | choice @ Platform | Select non-sensitive public summary or private copy | letter preference; existing Dead Letters outcome untouched |

**Failure/recovery:** If optional case completed use existing evidence recap, not repeat reward.
**Reward:** Historical corroboration.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## M30 — The Broken Bridge (40m)
**Entry:** X12 committed; **Exit:** M31; **State:** HISTORY_VISITED, STABILITY_KNOWLEDGE, new print reading, full return. Ending still ahead.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M30_O01 | puzzle @ 1928 Union / Relay | Separate fictional safe route from repeating clock pulse | STABILITY_KNOWLEDGE |
| M30_O02 | escort/train @ Platform to return route | Guide groups to waiting markers and ride return transition | HISTORY_VISITED and safe return |
| M30_O03 | inspect @ Present Union | Compare completed newspaper and remembered note | new reading preserved |

**Failure/recovery:** Checkpoint before pulse; no passenger loss; return assist.
**Reward:** Historical transit complete.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.
