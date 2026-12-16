# Chapter 5 — THE PRICE OF TOMORROW: Mission specification

Design-level requirements; objective adapters must bind to verified existing scenes/jobs. Never require a missing resource or a stunt; use stated recovery. Keep narrative flags and traditional job rewards distinct.

## M21 — Room Zero (25m)
**Entry:** M20 committed; **Exit:** X09; **State:** HOUSING_1, Nia case decision, privacy. No photographing vulnerable people without consent.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M21_O01 | inspect @ Westbrook / The Hill | Compare occupied room count with plan and bread orders | HOUSING_1 via signed or anonymous account |
| M21_O02 | talk @ Mrs Soto consented meeting | Offer signed statement or enclosed occupancy claim | consent recorded without revealing name |
| M21_O03 | inspect @ Council desk | Compare both proposals and correct count | housing discrepancy validated |

**Failure/recovery:** Use anonymous count and source fallback.
**Reward:** Housing proof, resident trust.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## X09 — Every Name on the List (45m, after M21)
**Entry:** M21 committed; **Exit:** M22; **State:** NEIGHBORHOOD_SAMPLE, genuine housing consent, extra electorate connection for M37.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| X09_O01 | choice @ Hill/Dixwell/Whitneyville/Dwight | Choose two neighborhoods, survey volunteered aggregate routes | two district samples validated |
| X09_O02 | drive/talk @ Harbor Park or agreed outdoor site | Bring consenting residents or accepted records | meeting complete without sport win |
| X09_O03 | inspect @ Nia meeting | Compare actual aggregate with budget | NEIGHBORHOOD_SAMPLE |

**Failure/recovery:** Remote records route, rebook if time unavailable.
**Reward:** Community network/civic corroboration.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## M22 — Who Gets the Shore? (30m, R5)
**Entry:** X09 committed; **Exit:** M23; **State:** BOND_LEDGER and R5; optional certified accounting vs independent leverage.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M22_O01 | branch @ Council / Law & Disorder OR Nine Bells meeting | LAW review permitted bond archive; STREET meet willing supplier; independent public archive | route source documented |
| M22_O02 | inspect @ Approved meeting space | Match V.V. initials to rail joint and account | BOND_LEDGER |
| M22_O03 | choice @ Holt/Mercer or archive debrief | Keep independent copy or certified review under source permission | R5 and provenance saved |

**Failure/recovery:** Venue alternative if Nine Bells closed; no mandatory golf or dress purchase.
**Reward:** Independent procurement proof.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## M23 — The People Who Pay (30m)
**Entry:** M22 committed; **Exit:** M24; **State:** FERN_SECURED, MARKET_PLAN, ally endorsements. Criminal support does not automatically erase affordable-housing protections.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M23_O01 | talk @ Fern / Dixwell / Grand Avenue | Meet three traders or permitted signatures and review closure notice | FERN_SECURED plan ready |
| M23_O02 | choice @ Fern or tenant board | Choose existing ownership/signature route, lawful guarantee, or explicitly repayable Mercer contract | chosen obligation and tenant protection stored |
| M23_O03 | job @ Northfield / supplier | Arrange reclaimed stock or contractor selection | MARKET_PLAN ready |

**Failure/recovery:** No mandatory purchase; tenant signature or grant route.
**Reward:** Tenant/market endorsement and documented cost.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## M24 — A Good Dry Roof (35m)
**Entry:** M23 committed; **Exit:** X10; **State:** HOUSING_DELIVERED, REAL_BUDGET, Wren/Nia endorsements, construction records and recurring businesses. Nia case phases update idempotently.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M24_O01 | inspect @ Depot / Old Town | Inspect sorting hall and actual infrastructure access | safe viable plan logged |
| M24_O02 | choice/job @ Northfield/Motor Row | Choose salvage boiler now or quieter grant later, supply materials using existing jobs | temporary housing and supply plan committed |
| M24_O03 | build/inspect @ Historic arcade / sorting hall | Use existing build or repair stages, inspect actual rooms | HOUSING_DELIVERED and REAL_BUDGET |

**Failure/recovery:** Grant/crew route if cash short; save planned lots before commit.
**Reward:** Existing construction costs/lot effects, Wren/Nia endorsements.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## X10 — A Benefit for Room Zero (45m, after M24)
**Entry:** M24 committed; **Exit:** M25; **State:** BENEFIT_COMPLETE, volunteer network, no forced money payment. M37 endorsements/aid context.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| X10_O01 | job @ Lyric / Harbor Park, stadium only if audited | Arrange equipment, volunteers and receipts using existing delivery/soundcheck | safe event setup complete |
| X10_O02 | choice @ Benefit desk | Choose transparent free-entry donations or sponsor terms | ledger records real permitted funds |
| X10_O03 | outing/talk @ Event exit | Optional sport/music session, verify totals and thank volunteers | BENEFIT_COMPLETE |

**Failure/recovery:** If stadium/event tech absent use court or small venue; no payout duplication.
**Reward:** Civic volunteer network, no money required.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## M25 — The Offer (30m)
**Entry:** X10 committed; **Exit:** M26; **State:** POLITICAL_INTENT, EARTH_GRAPH; 1928 transit unlocked.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M25_O01 | talk @ Green / East Ridge | Hear Vale's father and separate legitimate housing needs from Meridian | safeguard intention recorded |
| M25_O02 | choice @ Green civic meeting | Negotiate safeguards, organize trust, bid for civic administration, or build independent/street caucus | POLITICAL_INTENT (not locked) |
| M25_O03 | train @ Union terminal | Prepare stable transit and take name card | 1928 crossing authorized |

**Failure/recovery:** Repeat consultation; no irreversible vote before finale.
**Reward:** 1928 chapter unlocked.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.
