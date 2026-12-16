# New Avalon — Branches, Endings, Postgame and Godot Implementation
## Production rules for the narrative overhaul

This is an implementation specification, not an implementation commit. Target engine Godot 4.7.2, existing architecture and asset paths authoritative. Story writer cannot validate the runtime by reading a remote checkout; production requires actual local assets and test runs.

## 1. Pacing and mission graph

**No duration cap.** These are estimates for the 40 backbone M-families only. The [campaign catalog](../missions/CAMPAIGN.json) inserts 16 X-families for a currently drafted 56-family campaign; its extra illustrative 680 minutes bring the current planning benchmark to 1,880 minutes. Further narrative material is welcome whenever it earns its place. The graph below represents the backbone; use the explicit X-scene insertion index in the [campaign catalog](../missions/CAMPAIGN.json).

| Chapter | Mission IDs | Target minutes |
|---|---|---:|
| A Stranger at Home | M01–M05 | 120 |
| The Man in the Photograph | M06–M10 | 150 |
| The Missing Hour | M11–M15 | 150 |
| Beneath Avalon | M16–M20 | 180 |
| The Price of Tomorrow | M21–M25 | 150 |
| Yesterday's City | M26–M30 | 180 |
| Somewhere Between | M31–M35 | 150 |
| The Last Train | M36–M40 | 120 |
| **Backbone subtotal, not a target** | **40 mission families (branches inside)** | **1,200 min** |

Opening cut is separate. These are initial development budgets, not a cap or guaranteed content duration. Aim for substantive investigation/exploration/action more than travel or dialogue waits. Optional activities and case completion time are not counted toward the critical-path target. Playtest first three mission groups using travel and controller without teleport.

The critical-path backbone is eight ordered chapters, not 40 linear fetch objectives; the 16 X-missions extend these stages. Chapter missions are narrative families containing actual activities, optional evidence, distinct route versions and scenes. Preserve original narrative IDs as save anchors; the route decision determines which objectives within the family appear.

```mermaid
flowchart TD
  O[Opening: Start Over] --> A[Ch1 M01–M05: Fairhaven]
  A --> R1{R1: Affiliation}
  R1 --> L2[Law / independent]
  R1 --> S2[Street]
  L2 --> B[Ch2 M06–M10: Waterfront + deed]
  S2 --> B
  B --> C{R3: Lyric evidence route}
  C --> E[Ch3 M11–M15: Missing hour]
  E --> R4{R4: Cave survey route}
  R4 --> F[Ch4 M16–M20: Meridian revealed]
  F --> R5{R5: Bond evidence}
  R5 --> G[Ch5 M21–M25: Housing + city politics]
  G --> H[Ch6 M26–M30: 1928]
  H --> R6{Print warning or names}
  R6 --> R7{R7: Aid logistics}
  R7 --> I[Ch7 M31–M35: Storm + sixty rescued]
  I --> J[M36: Hear evidence]
  J --> K[M37: Provisional governance]
  K --> R8{R8: Final approach}
  R8 --> M[M38: Disable private exploit]
  M --> N[M39: Relationships]
  N --> P{M40: Residence / bridge}
  P --> Q[Commit civic and personal outcomes]
  Q --> Z[Postgame / epilogue / NG+]
```

R2 occurs in M07 inside Ch2, R3 in M12, R4 in M18, R5 in M22, R6 in M27, R7 in M32, R8 in M38. Any prior route choice can influence the next affiliation's access or trust but never blocks a mandatory mission; there is always an independent route or accessible legal alternate. Core data does not interpret legitimate = kind or street = cruel.

## 2. Route gates and immediate consequences

| Key | Mission | Legitimate / public | Criminal / street | Neutral / alternative | Persistent effect |
|---|---|---|---|---|---|
| R1 | M05 | Holt contract | Mercer freight | Freelance | starting job contacts, no fixed morality |
| R2 | M07 | audit Exchange/Council | freight witness Mill River | independent public records | certified or independent Procurement source, contacts and compensation |
| R3 | M12 | signed Lyric PA log | Undertow crew delivery and program copy | Remy soundcheck | venue route, witness/proof source |
| R4 | M18 | West Rock survey route | Old Quarry freight route | East Rock or accessible survey | cave approach, team and field source; same core seal |
| R5 | M22 | Council/University bond search | Prospect Hill/Nine Bells meeting | documented archive review | record provenance and Vale leverage |
| R6 | M27 | print warning | print sixty names | not a lifestyle gate | headline, public awareness, alternate sealed packet |
| R7 | M32 | Holt/local emergency transport | Mercer aid drivers | Nia/Tess mutual aid | emergency crew, fair vs preferential aid |
| R8 | M38 | legal closure with authority | Meridian leverage/alternate access | observed community isolation | Ward disposition, Mercer agreement or break |

Additional authored decisions: June honesty; public/private Tess ride board; Iris's voluntary safety choice and disclosure consent; Eddie's deed privacy; room-zero statement/anonymity; Fern guarantee/signatures/ownership or debt; salvage boiler now vs grant later; deal with Vale/traders/citizen caucus/Mercer; historical message; rescue aid distribution; proof privacy; final coalition vote, personal ending.

### Lifestyle state separate from morality
- Track affiliation and each route outcome independently from conduct.
- Street work provides actual freight/contact/venue routes and earnings/obligations. Illegal acts have in-world consequences when supported by existing wanted/justice systems; do not magically erase a player's lawful jobs, property or ability to help.
- Lawful path offers employment, civic contracts, formal records, legal witness/protection and hearings. Investigations are not shortcuts for immunity or unlimited police resources.
- Independent path uses volunteers, public sources and existing community casework. Never impose a mandatory crime on the player.
- Route changes are transparent; player can decline a favor, repay or walk away from a prior alliance, and accept the resulting loss of leverage. Do not retcon decisions.
- A specified core lead cannot depend on DLC-local assets, perfect driving, a rare bird spawn, being at a specific time without wait/rebook, or a money threshold that stops story progression.

## 3. Evidence and consent model

Evidence is a small fixed set of traceable facts, plus optional casebook details. Each proof has at least two independent possible sources. The primary mission guarantees an investigative opportunity but the strongest evidence requires a real player choice/task.

| Pillar | Proof IDs | Core acquisition | Public-review distinction |
|---|---|---|---|
| Historical/title | PHOTO_AUTH, TRUST_CLAUSE, PROOF_ARCHIVE, ORIGINAL_TRUST_SIGNED | M04/M10/M15/M28 | independently checkable plate, deed, newspaper |
| Physical/infrastructure | PROOF_PHYSICAL_1, PROOF_WRECK, PROOF_CONTINUITY_1, RELAY_KNOWN | M06/M16–18 | Sal/Anwar verification or field copy |
| Procurement/ownership | PROCUREMENT, BOND_LEDGER, CONSPIRACY_REVEALED | M07/M20/M22 | certified audit OR independently corroborated manifest/ledger |
| People/impact | HOUSING_1, HOUSING_DELIVERED, PASSENGER_ROSTER, PASSENGERS_SAFE, identity | M21/M24/M26/M34–35 | testimony only with consent; private data may be anonymized |
| Signal | PROOF_SIGNAL_1/2, FARE_TOKEN, WEATHER_WARNING | M11–13/M31 | independently recorded radio/PA/clock alignment |

M36 computes `evidence_rating` as number (0–4) of **reviewable, selected and validated** categories: historical, physical+signal, procurement, human impact. Evidence must be independently corroborated and have lawful/willing source permission or public record. A private household's name is not needed to prove systematic loss; anonymous occupancy plus original plans qualify. In mixed/street routes the player may submit independent corroboration in place of a certified document. No forced publication of a protected witness.

Player may gain missing reviewability by speaking with Sal, Lena, Nia or a willing source at the hearing or returning to casebook. Never stall the campaign: if the rating is limited, trusteeship is always available and the postgame inquiry can continue.

## 4. Civic ending eligibility / state matrix

Compute candidate options after M36 and revalidate immediately before final transaction. Show why each is locked; don't add hidden morality points. Original ballot IDs `green`, `vale`, `mayor` remain. New IDs `shadow`, `trustee` are additions guarded behind new schema. Provisional vote at M37; if affiliation changes in M38 and eligibility lost, reopen choice at Council or terminal UI before commit, no silent downgrade.

| Outcome | Eligibility | City changes in present and epilogue |
|---|---|---|
| Public Trust (`green`) | review rating >=2, >=2 civic endorsements, market/tenant plan and safe housing route; no lifestyle restriction | protected commons, original public market stalls, audited shelter funding, rents/supply improvements; Nia/traders board; local repair tasks |
| Accountable Development (`vale`) | rating >=2, signed Vale safeguards at M25 or M37 and safe housing plan | staged housing and commercial redevelopment; preserve essential historic anchor for bridge if selected; audit rents, tenants' oversight, Vale fronts truthful report; no private Continuity access |
| Citizen Mayor (`mayor`) | rating >=3, >=4 legitimate civic endorsements (preserve existing four-vote threshold), accepted public budget | player civic quarter, finance and contractor tasks, public services; active trade-offs, no unlimited cash |
| Shadow Ledger (`shadow`) | at least three STREET choices among R2,R3,R4,R5,R7,R8; Mercer agreement active; valid duplicated procurement proof and rescue complete; no legal evidence handoff severing alliance | underworld influence over freight and contract allocation, actual housing remains; recurring scrutiny, debts and rivalries; can't run Continuing machine or harm rescues; community reaction mixed, legitimate career recovery exists |
| Emergency Trusteeship (`trustee`) | always eligible, especially low rating or affiliation collapse | temporary civic board keeps housing/help operational, provisional lots and budgets, continued investigation unlocked; later reform case can choose trust/development once earned, documented as postgame change |

No ending rewards people dying. All 60 passengers are safe, private machine disabled and common rescue/shelter progress achieved at finale. Ward disposition is separate: documented public referral if reviewable proof, political discredit/oversight even if not proved, or criminal leverage if kept by Mercer. Do not assert prison or legal result without scripted postgame due process. Vale can acknowledge father regardless of political plan.

### Personal endings

| Choice | Requirements | Distinct epilogue and continued play |
|---|---|---|
| `home` | rescue + private exploit shut down | old home bus stop, return ticket; one short return-to-Avalon scene opens persistent present postgame |
| `present` | rescue + private exploit shut down | lease/keys resolution, mailbox, continue city as resident |
| `past` | same plus verified era-safe platform/room corridor | clear confirmation; live in 1928 with Ruth as studio colleague; limited era-safe epilogue; modern postgame is separate labeled pre-departure snapshot or NG+, not an invented return |
| `bridge` | four existing Mysteries locations (Lake, Print works, Depot, Beach), June/Ruth bond >=2 each, stable earth/circuit and rescue | supervised dawn bridge between two years, no unrestricted rewriting; present default, historical trips only in audited corridor. Historic trust/easement protected whichever civic outcome is chosen. |

Up to 5 x 4 = 20 **civic/personal combinations**, not twenty wholly independent campaigns or guaranteed all combinations before testing. Each pairing must pass asset and compatibility validation. If a particular governance layout invalidates the protected station/Green earth corridor, the implementation must reserve it or explain why the bridge option is locked before selection, not fake continuity.

## 5. Epilogue and postgame sample scenes

### P01 — Home, Again (if home)
EXT. UNION — DAY, weeks later. Frankie waits by the cab as P returns with a usable ticket.
FRANKIE: This one's valid any day of the week. One of those very normal inventions.
P: I remembered the station.
FRANKIE: Excellent. And the driver?
P: Don't push it, Frankie.
**Handoff:** City active, governance outcomes preserved, player may rent/buy/visit normally. Do not erase existing property.

### P02 — The First Morning (if past)
INT. RUTH'S STUDIO — 1928. Morning light. Newly lettered storefront lists both partners with player-approved name.
RUTH: The paper wants a portrait of a cook who owns her pier. Sounds unlikely, doesn't it?
P: Sounds like business.
RUTH: Take the camera. And bring the plate home.
**Gameplay:** era-safe portrait, newspaper delivery, waterfront kitchen, simple period walking. Offer photo album and a clearly labeled modern pre-departure snapshot from menu. No modern aircraft, concert stadium, digital phone or incompatible shops in 1928.

### P03 — Two Cups (bridge)
INT. FAIRHAVEN — DAWN. June and Ruth face each other at the table; no lengthy explanatory dialogue.
JUNE: You're late.
RUTH: I know.
JUNE: I kept the kettle.
RUTH: I know.
**Handoff:** quiet cup close-up; player can visit controlled platform during approved time. Public records remain fixed and historical visits isolated from modern mutable economy.

### P04 — The City Tomorrow (present)
EXT. GREEN — MORNING. Nia and local contractor inspect a repaired lot.
NIA: We fixed the roof. Somebody's already arguing over the paint.
P: That's a city.
NIA: That's democracy with a hardware store.
**Gameplay:** first governance-specific assignment (public market, rent audit, mayor budget, freight scrutiny, inquiry). Open postgame occupation and 10 optional arcs in [destination reuse](DESTINATION_REUSE.md) after appropriate feature verification.
- Public Trust: open market stalls and inspect grant spending.
- Vale: tenant rent guarantee check, inspect occupied units, public report.
- Mayor: use existing budget/city works UI, manage safe road and service requests.
- Shadow: fulfill ordinary freight contracts while dealing with scrutiny/obligations; option end alliance through independent review.
- Trustee: continue evidence review and call a new public decision only after adequate proof.
**Board:** repaired facade, hands checking plain repair receipt, residents entering, gameplay camera behind P.

### New Game Plus
Keep unlocked clothes/cosmetic presets, photo album and optional museum/arcade best records flagged as prior-run. Reset core/side story flags, active route contracts, governance, temporal state, plot-critical inventory and economy to a clean new Story slot; do not carry forward story money or exploit parameters. Original save remains available. Add explicit skip opening / replay full, route summary and chapter-select only for replay snapshots (not live branching save). All branches accessible in a fresh run.

## 6. Godot architecture

Use existing `world.city.story` as canonical; scenes never serialize. Add new versioned data nested below story (illustrative schema, no implementation yet).

```json
{
  "narrative_version": 2,
  "mission_id": "M01",
  "phase_id": "intro_complete",
  "route": {"R1": "independent"},
  "evidence_v2": {},
  "witness_consent": {},
  "alliance": {"holt": 0, "mercer": 0, "public": 0},
  "conduct": {},
  "governance_intent": "",
  "governance_commit": "",
  "temporal_stable": false,
  "passengers_safe": 0,
  "meridian_off": false,
  "personal_commit": "",
  "committed_events": [],
  "postgame": {}
}
```

Save anchors from v1: existing chapter number, original stable lead_id, world state and original choices/future/belong fields remain compatible. Never blindly replace a save or reset existing completion. Preserve existing chapter checkpoint semantics and opening photo idempotency. Maintain `Cases.restore_index` behavior until v2 migration test complete. Do not clock-skip across critical event inadvertently.

Proposed modular files (paths to create only after review; target 300–500 lines per runtime module):
- `scripts/story_v2/mission_catalog.gd`: registry of authored mission phases and stable IDs; chapter-local definitions split in 8 modules or data resources.
- `route_state.gd`: route choices, alliance/consent; deterministic gates.
- `evidence_ledger.gd`: proof IDs, provenance, independent verification, journal; read-only bridge to existing case/Dead Letters progress.
- `mission_runner.gd`: finite states and objective dispatch; no UI or scene serialization.
- `story_locations.gd`: resolve Book.MAP, real building UIDs, expedition sites, quad gate IDs; validate distance, accessibility and asset presence. Prefer existing IDs over duplicated raw coordinates.
- `cinematic_runner.gd`: shot/scene data, timed dialogue, actor staging, camera ownership, skip and cleanup. Reuse existing opening/edit and stage helpers.
- `venue_adapter.gd`: request interaction/job/outing/vehicle session from existing subsystem and restore previous state on exit; callbacks with event ID.
- `ending_policy.gd`: pure eligibility and consequence calculations.
- `world_effects.gd`: transaction for changes, idempotent rewards/lot operations, migration; not arbitrary map reload.
- `postgame.gd`: activities/arc flags, snapshot and NG+ management.
- `narrative_migration.gd`: explicit version migration, no irreversible write until validation.
- `data/story_v2/`: original narrative text/shot definitions with localization keys; human recording file paths, no included user-local recording or private media.

### Existing systems to call, not rewrite

- `avalon_book.gd`, `avalon_story.gd`, `avalon_cases.gd`, `cases_west/east.gd`: story anchor, progression, choices and original cases.
- `avalon_opening.gd`, `start_over_edit.gd`, opening titles/audio/shaders: original audio timing and intro transition. Do not alter recorded line windows without new recording pass.
- `story_view.gd`, `story_apps.gd`, phone/journal/map/Current/Election and `story_controller.gd`: user-facing objectives, evidence choices, navigation and controller.
- `scripts/expedition/`: Dead Letters, cave world, dive, secrets; hook existing completion event and log rather than create duplicate salvage items.
- `scripts/quad/`, `scripts/leisure/`: venue activities, wildlife, rentals, aviation and sports; callbacks and opt-out routes at mission start.
- Citizen/jobs/trade/life, contractors, world save, railway, soundscape/music/radio, route GPS. Preserve Story and Citizen access and independent map edits.

### Legacy core anchor mapping (never auto-skip new narrative facts without a migration recap)

| Chapter | Existing original lead IDs → v2 mission families |
|---|---|
| 1 | keys, grocer, row → M01; yard, cab → M03; job, stub → M02; firstprint, ferry, firstpier → M04; supper → M05 |
| 2 | stock, partner, service → M06; bank → M07; stranger → M09; seal, plat, case, lock, verify, lens, wake → M10 (and M08 crosslink if prior salvage) |
| 3 | aerial, radio, relay → M11; passenger, taxi, missing, ledger → M13; witness → M14; transcript, bells, signal, meet → M15 |
| 4 | descent, wire, pump, fuse, sealed, clock → M16; parts, tool, track, switch, train → M19; inquiry → M20 |
| 5 | motel, budget → M21; file → M22; tenants, lease, protest → M23; survey, lumber, build → M24; father, deal, departure → M25 |
| 6 | arrival, dispatch, telegraph → M26; paper → M27; market, bouquet, cook, sign → M28; hotel, plate, exposure, letter → M29; return → M30 |
| 7 | print → M31 recap; name, home, memory, visit → M34; test, rescue, engineer, now, interview, trust, forum → M35 plus M36 setup |
| 8 | canvass, vote1, vote2, vote3, poll, future → M37; farewell, lastmeal, lastcab → M39; lastbell, belong → M40 |

Legacy case_NN IDs remain in old cases and map to their own stable steps, not assumed complete on entering a family. There are 95 original core anchors across the 8 chapters. The 24 case stories and existing optional content are preserved. For legacy saves midchapter, present recap of newly integrated facts only when supported by completed original leads, grant nothing unearned; default missing evidence to revisit, not to false. Preserve completed legacy saves as completed v1 world, with optional postgame v2 adapter, not new ending rewrite. Keep pre-upgrade backup, offer new campaign separately; no destructive migration.

## 7. Cinematic and actor production checklist

- Principal cast: user customization for P, June, Frankie, Lena, Ruth, Vale, Ward, Nia, Iris, Holt, Mercer, Eddie, Sol, Nell, Sal, Cal, Ida, Otis, Anwar, Pearl, Bea/Mira and existing support. Record original human voices; use clean 48kHz mono WAV per line, separate takes, no synthesized replacements. Player name tokens in subtitles, actor uses neutral phrasing.
- Scene naming: e.g. `M13_S02_L004_ruth`; branch keys `law`, `street`, `independent`; keep recording manifest line text, actor, emotional direction, scene, expected duration, version and optional take. Existing opening cue file names stay. Add bark variants for retry, weather, driver, clue, contact and dynamic broadcasts; no repeating key plot lines incessantly.
- Tone notes: June deadpan warmth; Frankie dry and tired; Lena precise until personal stakes; Ruth composed with restrained vulnerability; Vale guarded and earnest; Ward polished, never snarling caricature; Mercer charming with implied pressure; Nia impatient with slogans; Holt measured; Iris cautious; Cal scientifically observant.
- Low-poly visual strategy: strong posing, silhouette, lighting and depth over excessive facial detail. Create actor blocking and lip sync only on important lines if assets permit. All shots respect player customization and model scale; use authored camera-safe positions and collision, no clipping into walls.
- Every principal scene includes entry/exit transition, dialogue subtitles, skip callback, checkpoint, safe actor reset, music duck, reduced motion/flicker, controller prompts and accessibility. Allow pausing, replay, transcript, independent voice/music bus.
- Create storyboard panels from actual in-engine screenshots of each shot after blocking; this package supplies the shot list and visual direction, not false screenshots of current gameplay. Target a 6-shot animatic for each M01–M40 and X01–X16; M38/M40 have additional finale shots. Capture route variants separately with actual assets.
- No unsupported animation claim: verify seated, driving, walk/gesture, handoff, instrument, crowd, swimming, climbing, rescue, contractor and sport animation banks. Reuse existing animations, request missing after actual audit.

## 8. Build order and acceptance test plan

**P0: Asset reconciliation.** Import local packs from Doc's existing machine; enumerate all asset reference IDs, unresolved paths, scenes, animation clips, enterable interiors, navigation gates, venue sessions. Verify 14 landmarks are actually usable and generated location bundles. Run map/layout validation. Deliver local audit before requesting new art.

**P1: Vertical slice, M01–M10.** New save v2; replay original opening both cuts; preserve photo grant on skip; cab job, marina/wharf, legal vs street freight, one safe dive/alternative, hotel/FX, UV, controller; deliver two complete branches. Measure time and tune authored pacing.

**P2: M11–M20.** Audio logs, Bell Hotel wait/rebook, casebook, cave graph, four independent proof sources, train controls, reveal. Test dead letters precompleted/partial/fresh; no duplicate rewards; cold load mid-mission.

**P3: M21–M30.** Housing, construction, audit, governance intent, historical phase; verify 1928 art and restricted navigation. Export film/voice cue tables. No era leakage in ordinary modern assets.

**P4: M31–M40.** Authored storm sequence, all route variants, rescue of sixty, evidence hearing, all eligible governance/personal combinations, world transaction, postgame and snapshot/NG+. Advanced weather, full football and aquarium expansion remain separate feature gates.

**Throughout P1–P4:** insert and implement X01–X16 in the exact order in the [campaign catalog](../missions/CAMPAIGN.json); measure pacing and expand only as the narrative needs.

**P5: Optional/postgame and polish.** Fit all existing destinations into job, community or recreation loops; add validated new venue functionality; ensure Story and Citizen coexist.

### Required tests
- Existing repository tests including `tools/check_story.py`, `tools/avalon_layout.py`, expedition, story activities, quad, districts, calls and controller tests; use isolated Godot profiles. Do not claim passes before running.
- Mission graph: every M01–M40 and X01–X16 reachable on clean LAW, STREET and mixed paths; route-switch at each gate; no blocker due to money, score, absent rare asset, missing photo or skipped video.
- Every legacy original anchor maps once, cases unchanged; old save during activity survives with correct recap; existing completed save unchanged; backups retained, migration rollback tested.
- Every completed v2 milestone, reward, lot mutation and rescue applies once across reload, chapter restart and repeated dialogue. Never double-credit Dead Letters or casebook.
- Proof privacy: anonymous vs public consent, witness unavailable, 0–4 review evidence; fallback ending available.
- Rescue: player can choose accessible controller/keyboard routes, failure respawns/rebooks; no passenger loss required. M40 never commits before MERIDIAN_OFF and 60 safe.
- Temporal: correct 07:00–07:45 overlap, waiting, directed travel, memory cards, bridge conditions, protected corridor for every compatible civic choice.
- Endings: evidence and route eligibility; all allowed governance/residence pairs; preview and confirm; default present postgame respects actual world. Legacy `past` visual limitations handled honestly.
- Camera: third/first person settings restore on skip, quit, reload; subtitles/readability, audio volumes, no locked movement or disabled input after cinematic; both opening cut durations.
- Destination coverage: per inventory, mark each asset reference resolved or missing; each 29 district and 12 runtime gate reachable or property clearly disabled; no extra asset duplication. Only after local verification publish the checklist.
- Performance: frame pacing and memory on Doc's desktop and lower-spec laptop, streaming load gates, crowd budgets, disaster staging, water/cave transitions. Exact performance targets set after baseline; no unsupported FPS guarantee.
