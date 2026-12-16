# Chapter 8 — THE LAST TRAIN: Mission specification

Design-level requirements; objective adapters must bind to verified existing scenes/jobs. Never require a missing resource or a stunt; use stated recovery. Keep narrative flags and traditional job rewards distinct.

## M36 — Dead Air (25m)
**Entry:** M35 committed; **Exit:** X15; **State:** EVIDENCE_RATING calculated, public support allocated; optional public/private Dead Letters outcome honored.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M36_O01 | puzzle @ Lyric / Frequency | Choose reviewable historical, physical/signal, procurement and impact proof | rating 0–4 calculated |
| M36_O02 | choice/talk @ Public hearing | Choose consented witness, physical anonymous route, or alternate record | hearing proof with privacy flags |
| M36_O03 | talk @ Hearing exit | Hear Ward's response and resolve limited proof transparently | EVIDENCE_RATING recorded |

**Failure/recovery:** Replay choices, insufficient proof unlocks trustee fallback; no conviction claim.
**Reward:** Civic rating; no false testimony.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## X15 — Witnesses, Not Pawns (40m, after M36)
**Entry:** M36 committed; **Exit:** M37; **State:** WITNESS_REVIEW_COMPLETE, alliance changes, alternate evidence rating update. The vote later uses current eligibility.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| X15_O01 | branch @ Council OR Depot/Side B OR independent meeting | Review willing witness and obligations with law/street/independent team | reviewable proof and consent validated |
| X15_O02 | choice @ Neutral review point | Keep Mercer agreement, exit with consequences, or choose independent oversight | active alliance and proof disposition saved |
| X15_O03 | talk @ Election contact | Recalculate evidence and summarize available options | WITNESS_REVIEW_COMPLETE |

**Failure/recovery:** If witness declines use verified anonymous copy, fallback always.
**Reward:** Eligibility updated; no forced betrayal.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## M37 — The Vote That Counts (20m)
**Entry:** X15 committed; **Exit:** M38; **State:** PROVISIONAL_GOVERNANCE and choices, no world mutation until safe commit in M38/M40.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M37_O01 | inspect @ Green / Council | Review physical plans, accountable budgets and existing endorsements | eligible civic choices shown with locks |
| M37_O02 | choice @ Election app | Choose green, vale, mayor, shadow or trustee according to explicit requirements | PROVISIONAL_GOVERNANCE saved |
| M37_O03 | talk @ Council/Union route | Confirm provisional notice and stop before lot mutation | final commit deferred |

**Failure/recovery:** If ineligible use voluntary remaining cases or trustee; reopen if M38 changes alliance.
**Reward:** Provisional political plan, no premature changes.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## M38 — Cut the Loop (35m, R8)
**Entry:** M37 committed; **Exit:** X16; **State:** MERIDIAN_OFF, fate_Ward exposed/discredited/leverage/referral based evidence, STABILITY; Shadow path may be revoked if switched evidence handoff before ratification. Never let Ward retain unilateral control.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M38_O01 | branch @ Council/Relay OR Depot/Relay OR community survey | Choose actual legal closure, street duplicated leverage, or independent witnessed isolation | R8 and permission/corroboration recorded |
| M38_O02 | puzzle @ Relay / Platform | Complete fictional separation while preserving lamp and passenger route | MERIDIAN_OFF, STABILITY |
| M38_O03 | choice/talk @ Safe debrief | Refer evidence, retain legitimate review, or street leverage; recalculate civic eligibility | chosen Ward disposition stored |

**Failure/recovery:** Reset puzzle checkpoint; choose assisted controls; if Shadow locked re-open ballot.
**Reward:** Exploit disabled, final choices unlocked.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## X16 — The All-Clear (35m, after M38)
**Entry:** M38 committed; **Exit:** M39; **State:** PASSENGER_CLOSURE, neighborhood reconciliation; legacy original M39–40 follows. No new temporal crisis after shutdown.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| X16_O01 | inspect @ Union | Verify sixty passenger confirmations and four X11 callbacks | PASSENGER_CLOSURE |
| X16_O02 | talk @ Union or confirmed communication point | Scripted Vale reunion / status and farewell | relationship reconciliation state (no forced forgiveness) |
| X16_O03 | navigate @ Green / Eddie's / neighborhood | Deliver arrival reports, observe ordinary services | closure reports with privacy preserved |

**Failure/recovery:** If actor can't stream use confirmed status and recorded callback.
**Reward:** Closure, postgame notices.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## M39 — A Last Meal (20m)
**Entry:** X16 committed; **Exit:** M40; **State:** scripted relationship closure, postgame notices. No forced romance.

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M39_O01 | talk @ Eddie's / Fairhaven | Attend scripted meal or brief visits; use bond-specific variants | relationship closure stored |
| M39_O02 | choice @ Cab rank / archive | Keep photo or leave duplicate, preserve actual evidence | photo keepsake choice |
| M39_O03 | navigate @ Union | Respond to final signal and arrive at accessible gate | final decision ready |

**Failure/recovery:** Missed visit can receive phone message, no relationship artificially rewritten.
**Reward:** Farewell, unlock personal choices.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.

## M40 — Where You Belong (20m)
**Entry:** M39 committed; **Exit:** EPILOGUE; **State:** see authored scene choices; preserve preceding flags

| Stable objective | Type / destination | Player action | Success event |
|---|---|---|---|
| M40_O01 | inspect @ Union / Platform 7 | Verify all sixty safe, exploit disabled, eligible civic plan and bridge requirements | final transaction ready |
| M40_O02 | choice @ Final platform / confirmation UI | Select home, present, past or earned bridge with preview; reconfirm civic outcome | governance and personal commit atomic |
| M40_O03 | navigate @ Correct epilogue / labeled snapshot | Watch or skip corresponding ending and regain control with effects applied once | ending saved and correct postgame available |

**Failure/recovery:** If eligibility changes reopen clearly; failed save rolls back transaction; no duplicate grants.
**Reward:** One-time governance consequences + epilogue/NG+.
**QA:** load before each objective; repeat the completion signal (no double grant); cancel activity and use recovery; verify destination and state after save/load; confirm next family remains reachable.
