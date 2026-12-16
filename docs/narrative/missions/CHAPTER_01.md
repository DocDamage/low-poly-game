# Chapter 1 — A STRANGER AT HOME: Mission specification

Design-level requirements; objective adapters must bind to verified existing scenes/jobs. Never require a missing resource or a stunt; use stated recovery. Keep narrative flags and traditional job rewards distinct.

## M01 — The Other Key (20m)
**Entry:** INTRO committed; **Exit:** M02; **State:** evidence PHOTO, CASE7; trust_June via honesty, never required to complete.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M01_O01 | photo/inspect @ Fairhaven apartment | Inspect key, profile mail and photograph | three highlighted clues logged |
| M01_O02 | talk @ Grocer/row houses | Ask clerk about the duplicate delivery and inspect brass seven | consented delivery log or anonymous copy and CASE7 |
| M01_O03 | talk @ June's apartment | Choose tell June the truth or keep the photograph private | choice confirmed and photo preserved |

**Failure/recovery:** Recover apartment clue at door if lost; retry conversation without losing key.
**Reward:** Lease tutorial and photo evidence; no fee.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## M02 — An Honest Day (25m)
**Entry:** M01 committed; **Exit:** X01; **State:** CLOCK_PUNCH; legitimate_job tag; no lifestyle lock. First earned money is not gated behind success on a timed bonus.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M02_O01 | job @ Cab rank | Choose actual taxi, delivery, grocery or Eddie service shift | valid job accepted and normal shift payout |
| M02_O02 | vehicle/job @ Chosen workplace | Complete one shift or an accessible standard shift alternative | shift completion event and receipt |
| M02_O03 | inspect @ Union terminal | Compare pay punch with Otis's damaged punch | CLOCK_PUNCH logged |

**Failure/recovery:** Abort or missed shift rebooks with dispatcher; bonus scores are optional.
**Reward:** Existing shift payout once; first transit contact.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## X01 — The First Saturday (35m, after M02)
**Entry:** M02 committed; **Exit:** M03; **State:** FIRST_SATURDAY_RECEIPT, found-family bond, destination memory. Later M34 references chosen venue.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| X01_O01 | outing @ Dizzy World / Harbor Park / Kickturn | Choose family outing and participate or observe | venue session or spectator interaction complete |
| X01_O02 | talk @ Venue lost property / exit | Request receipt from willing staff | dated admission record logged |
| X01_O03 | talk @ Cab rank | Hear Frankie's repeated-queue story | FIRST_SATURDAY_RECEIPT and bond stored |

**Failure/recovery:** If venue missing, use verified Harbor Park gathering; no ride or score requirement.
**Reward:** Shared outing cost covered, first Saturday clue.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## M03 — Cab Zero (25m)
**Entry:** X01 committed; **Exit:** M04; **State:** RIDE_NETWORK public/private; optional original Tess case advances if conditions match, no double reward.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M03_O01 | inspect @ Courtyard/row houses | Compare chalk drawing and missing street from Kit | ride network map assembled |
| M03_O02 | puzzle @ Fairhaven call post | Repeat light pattern and find overlapping bookings | existing signal challenge solved with hint option |
| M03_O03 | drive/talk @ Cab rank and safe corner | Complete one safe ride or route approval then choose public ride board or private calls | RIDE_NETWORK recorded |

**Failure/recovery:** Rebook if stalled; replay pattern at own speed.
**Reward:** Casebook Tess state via official completion only, mobility network.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## M04 — The Missing Frame (25m)
**Entry:** M03 committed; **Exit:** X02; **State:** PHOTO_AUTH, PIER_MATCH. Optional B-Sides photography integrates, not required.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M04_O01 | inspect @ Print works / Stacks | Compare seventh frame and paper record | photo metadata matched |
| M04_O02 | photo @ Pier / ferry | Use existing postcard interaction to match rail scar and ferry silhouette | photo match or assisted observation |
| M04_O03 | talk @ Lena near library | Submit two independent observations | PHOTO_AUTH and PIER_MATCH |

**Failure/recovery:** Photo assist or direct marker inspection if aim unavailable; no rare weather wait.
**Reward:** Photo album evidence and archive access.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## X02 — A Job With Your Name On It (40m, after M04)
**Entry:** M04 committed; **Exit:** M05; **State:** INVESTIGATOR_BACKGROUND_CONFIRMED, CLIENT_CODE (not full evidence).

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| X02_O01 | inspect @ Regent Grand Hotel | Request a duplicate invoice with consent | client code and chosen-name match |
| X02_O02 | inspect @ Motor Row workshop | Compare coupe service invoice with earlier map | independent corroboration |
| X02_O03 | talk @ Stacks / public terminal | Recover occupational background from permitted insurer listing | INVESTIGATOR_BACKGROUND_CONFIRMED |

**Failure/recovery:** If hotel interior unavailable use authorized outside meeting; no private guest data.
**Reward:** Background proof; not full memory reveal.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## M05 — A Place at Table Seven (25m)
**Entry:** X02 committed; **Exit:** M06; **State:** ROUTE_R1; first career board; optional branch menu opens; no forced violent act.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M05_O01 | job @ Eddie's | Serve three orders or provide two catches via existing shift | restaurant help recorded |
| M05_O02 | talk @ Table seven / pier | Meet Ruth during short overlap, accept warning | deed lead logged |
| M05_O03 | choice @ Council contact / Side B / phone | Choose Holt, Mercer or independent | R1 committed |

**Failure/recovery:** Rebook the table; always provide independent affiliation.
**Reward:** Open career board; regular shift reward if earned.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.
