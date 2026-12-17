# Chapter 7 — SOMEWHERE BETWEEN: Mission specification

Design-level requirements; objective adapters must bind to verified existing scenes/jobs. Never require a missing resource or a stunt; use stated recovery. Keep narrative flags and traditional job rewards distinct.

## M31 — The Wrong Rain (25m)
**Entry:** M30 committed; **Exit:** X13; **State:** WEATHER_WARNING, Dead Letters dive 3, PROOF_IDENTITY_1. Weather case begins physical response.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M31_O01 | inspect @ Northfield / Hillhouse Observatory | Compare real storm forecast and repeated signal | WEATHER_WARNING |
| M31_O02 | dive/inspect @ Lake Sterling before weather closure | Review A Negative in Silver or use shore assisted recovery | PROOF_IDENTITY_1 |
| M31_O03 | photo @ Tern Point or safe observer site | Record ordinary behavior / compare data then issue warning | safe weather plan |

**Failure/recovery:** If storm active close dive and use assisted recovered record.
**Reward:** Weather warning and final optional dive proof.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## X13 — Safe Haven (45m, after M31)
**Entry:** M31 committed; **Exit:** M32; **State:** HABITAT_READY, visitor safety, optional Field Notes records untouched.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| X13_O01 | choice @ Stillwater / Canopy / Emerald Basin | Choose one protected venue, collect permission and site closure info | safe destination picked |
| X13_O02 | job @ Venue entrance | Deliver existing supplies to staff and guide visitors safely | staff handoff and visitor closure verified |
| X13_O03 | inspect @ Roadside / Juniper | Log observation only if available and report all-clear for visitor route | HABITAT_READY |

**Failure/recovery:** Protected habitat locked; use entrance or remote logistics alternative.
**Reward:** Wildlife supervisor support; optional sighting saved through actual Field Notes.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## M32 — Keep People Moving (30m, R7)
**Entry:** X13 committed; **Exit:** M33; **State:** RESCUED_RESIDENTS, R7, equitable vs restricted aid. Each route different crew and destination; common safe shelter outcome.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M32_O01 | branch @ Quinnipiac Meadows / Long Wharf / Hill | LAW authorized shuttle/Medic/Ferry; STREET aid van; independent mutual aid | R7 crew and route selected |
| M32_O02 | escort/job @ Safe shelter and public stop | Transport residents/supplies, fair or preferential access choice explicit | RESCUED_RESIDENTS and aid decision stored |
| M32_O03 | inspect @ Shelter intake | Confirm safety and report remaining needs privately | shelter log active |

**Failure/recovery:** Staged road closure reroutes; rebook vehicle; no wading/flying in storm.
**Reward:** Existing rescue/contract rewards, equitable aid support.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## M33 — Above the Waterline (30m)
**Entry:** M32 committed; **Exit:** X14; **State:** ROUTE_MAP, civilian rescue capacity bonus; no skill gate based on personal aircraft.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M33_O01 | choice @ Regional airport / East Ridge | Select safe weather-lull flight survey or ground observation route | valid route selected |
| M33_O02 | photo/navigate @ Audited markers | Mark three passable emergency routes from flight or ground | ROUTE_MAP complete |
| M33_O03 | talk @ Weather contact | Submit markers and crew guidance | rescue capacity bonus |

**Failure/recovery:** If flight/weather unavailable switch ground without penalty.
**Reward:** Safe transport route and capacity.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## X14 — First Light After the Storm (45m, after M33)
**Entry:** M33 committed; **Exit:** M34; **State:** EARLY_REPAIRS, retained repair ledger, civic crew support, no requirement for full disaster overhaul.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| X14_O01 | choice/job @ Meadows / Hill / Silver Beach | Select two safe civil repair or food deliveries | actual damaged status or authored proxy verified |
| X14_O02 | build/job @ Existing contractor / farm supply | Complete staged job inspection or delivery and record costs | EARLY_REPAIRS |
| X14_O03 | inspect @ Safe occupied site | Confirm light/heat or delivered goods, report ordinary status | crew support and repair ledger |

**Failure/recovery:** If reconstruction not persistent use authored stage receipt; never delete user building.
**Reward:** Regular contract reward once, civic support.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## M34 — Your Own Voice (30m)
**Entry:** X14 committed; **Exit:** M35; **State:** IDENTITY_RECOVERED, LAST_PASSENGER_KNOWN; personal memory choice. No alternate background forced onto player appearance.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M34_O01 | inspect @ Record shop / lake evidence | Compare existing recording copies and submerged bell | own voice authenticated |
| M34_O02 | inspect @ Fairhaven suitcase and manifest | Recover fixed job papers and absent return time | IDENTITY_RECOVERED, LAST_PASSENGER_KNOWN |
| M34_O03 | choice @ Frankie / June | Record consented testimony publicly or preserve private memory with verifiable facts | memory privacy choice |

**Failure/recovery:** Replay recording or transcript, safe private route.
**Reward:** Full fixed background recall.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## M35 — The Sixty (35m)
**Entry:** M34 committed; **Exit:** M36; **State:** PASSENGERS_SAFE=60, VICTOR_SR_SAFE, VALE_NOTE, TRUST_CLAUSE_MATURE. P still last responsible passenger; Ward can no longer claim occupancy fiction, but her replacement machinery remains.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M35_O01 | train/puzzle @ Union / Platform 7 | Return with stable route and marked safety passage | rescue route authorized |
| M35_O02 | escort @ Platform group checkpoints | Count all sixty and guide groups via original safe direction | PASSENGERS_SAFE=60 and Victor Sr. safe or confirmed escort |
| M35_O03 | talk @ Present Union | Deliver note and verify status of engineer | VALE_NOTE and trust mature |

**Failure/recovery:** Retry from previous group checkpoint; no loss/forced sacrifice.
**Reward:** 60 released, trust condition.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.
