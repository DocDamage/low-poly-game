# Meridian implementation — chapters 2 and 3

> **Superseded runtime instructions:** New Avalon now starts the revised investigation automatically through ordinary Story mode. See [MAIN_STORY_INTEGRATION.md](MAIN_STORY_INTEGRATION.md). This document describes an older test snapshot.
2026-12-16 · Continues the opt-in phase-one branch, preserving the original eight-chapter game and its save index.

## What's implemented
New authored objectives: 42 (14 mission families), for 63 objectives / 21 mission families total. Chapter 2 builds the procurement, witness and deed investigation from the existing waterfront into the city. Chapter 3 follows signals, entertainment records, the lost passenger and housing records to the existing underground Concourse. Duration labels in the design data are estimates, not a cap.

- **M06 / M07 / X04:** real crane challenge, verified fisheries freight and paid Delivery shifts. R2 can be legitimate audit, street freight, or independent public-record review. R1 stays in the history. R2 determines eligible City Pulse contact contracts.
- **X03:** Billa Billa and Tern Point location meetings, certified shore readings, and existing Field trips for optional wildlife activities. Does not count invented kayak markers or claim a live bird sighting.
- **M08:** real Dead Letters postbag and verified completed Lake Wintergreen dive record; distinguish accessible shore survey and archive copy. Missing expedition sites permit an explicit archive review at Green, without setting native expedition flags. Original Dead Letters gameplay remains intact.
- **M09 / M10:** authorized source-contact check-in and certified deed/UV transcription review at the existing hotel exterior, Neon Mile, Eddie's, Quad and Stacks. Existing cast members relay new characters' authorized records. These are physical-location dialogue scenes, not a reproduced room 309 interior, live blackout escort, or interactive UV tool.
- **M11 / X05 / M12:** genuine existing seven-AM overlap when active, alternative archived recording, printed entertainment cues, soundcheck or real paid Delivery route. R3 preserves earlier R1/R2 choices; affiliation controls subsequent city contacts. Wait advances the existing world clock and needs, with usual rent and daily systems.
- **M13 / X06 / M14:** existing Mrs Bell taxi shift (booking at rank, actual destination and pay), Bell Street meeting, witnessed memories and housing review. A normal taxi shift cannot substitute. The later historical hotel visit remains a separate scene.
- **M15:** native switchboard success and real Union underground transition, with chapter-boundary save. Press Q or use Return to Union street entrance in Meridian to leave the existing Concourse after chapter completion. Chapter 4 is not yet integrated.

## Persistent records and city behavior
Separate, additive save state (version 2) in `world.city.story.meridian`: stable ordered objective IDs, route history, choices, contact relationship values, consent choices and explicit evidence provenance. Chapter One version-1 saves migrate in place (cursor 21 continues to M06); previous choices, money, inventory and legacy story index remain unchanged. Record types distinguish native successes and location-bound authored reviews. Existing save/checkpoint mechanism persists the dictionaries.

The City Pulse page has four municipal docket types: duplicate repair invoices, crew compensation recommendations, deed review, and occupied housing review. A filed submission becomes acknowledged on the next city day. Only permitted disclosures produce **generic** public event records; confidential evidence stays in the private player docket. Dockets do not create payments, convictions, evictions, geometry edits, or invented emergency operations. Existing wages, activity purses and native jobs remain the authority; no duplicate rewards.

Activities now take priority for their own interaction and navigation when the opt-in campaign is active. Camera challenges, switchboard and crane retain existing rules and payouts. Story actors use the original cast, location anchors, existing dialogue/portrait interface and Union model. No placeholder assets or substitute licensed materials were added.

## Test & playtest
Run `python tools/meridian/run_tests.py --godot godot` from repository root. Isolated production GDScript tests on Godot 4.8 stable: **473 core + 357 adapter = 830 checks, zero failures**. The target project is Godot 4.7.2; full visual playtest still requires complete local assets. Test doubles supply only mock service responses in test harnesses.

Checks include ordered callbacks and JSON roundtrips, old version-1 migration, three chapter boundaries, actual activity-success gates, stale ranks, route choice and history, no unearned dive, no fake expedition state, actual overlap gate, taxi booking versus successful fare, Concourse handoff and exit, city review acknowledgments, confidential versus generic public event visibility, and previous football/economy/emergency checks.

Local acceptance:
- Back up save. Start Meridian in present day after the opening, or resume a previous Chapter One pilot save. Verify continuation, markers, actual actor dialogue and keyboard/controller interactions.
- In M06, fail and succeed at the crane, or complete real fish freight. In M07 exercise all three branches; verify switching available before commitment. Try cancelled, failed and wrong jobs.
- Visit Billa Billa, Tern Point and Wintergreen; open the native Expeditions postbag and recover the brass postmark. Verify separate shore/archived provenance. Verify real map access with supplied assets.
- Try native overlap and archive alternatives; review elapsed needs and day changes after waiting. Test M13 fare at the actual Bell Street marker rather than a normal Taxi job, cancel/rebook, and check actual pay.
- Solve switchboard, enter Concourse, save/load, return to the street, and pause to the original Story. Verify City Pulse docket after one in-game day and both consent paths.
- Complete human voice recording, bespoke cinematic blocking, actual room 309/blackout escort and live concert sequence using verified original assets; then build Chapters 4–8 and the full physical venue/sports simulation. Do not replace the complete screenplay/storyboard with these simplified runtime review interactions.

Full project import remains blocked in the source-only checkout by existing missing generated/local resources (see IMPLEMENTATION_PILOT.md). No fabricated replacements were made.
