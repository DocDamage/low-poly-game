# Advanced foundation: implementation record

Plan: `New_Avalon_Repository_Audited_Implementation_Plan.md` (in the folder above the repo).
Branch: `feature/avalon-advanced-foundation`, cut from `3a37a74` (the commit the plan audited, so nothing to reconcile).
Engine: results were first recorded on Godot 4.7.1-stable, then **re-run on the target 4.7.2-stable** (`4.7.2.stable.official.ed1daf0bf`, owner's standard build) with identical outcomes. See the 4.7.2 section below.

**What this branch is:** the code foundation, the tests that check it, lab verification of every optional addon, and the adopted CCGS tooling. Nothing here is a live venue yet. The native addons were verified in disposable lab projects; only Voxel Tools has since moved into the game's `addons/` (see `docs/THIRD_PARTY.md`).

## Status by milestone

| Milestone | Done on this branch | Not done (and why) |
|---|---|---|
| A0 baseline | Branch made. Baseline recorded below. | Hardware benchmarks (RTX 3060 / Iris Xe, frame and physics ms, VRAM) were not measured. They need an interactive run on real hardware. |
| A1 CCGS | Cloned at `abc0de79` (the plan's ref) into `..\AvalonStudioUpstream`, MIT. Review: the allow rules are narrow, the deny list is kept whole, and the only network use is its own update check. Copied `.claude/` (the repo had none), `docs/CCGS-LICENSE.txt`, `docs/COLLABORATIVE-DESIGN-PRINCIPLE.md` and the Godot engine reference (now pinned to the installed 4.7.1). Wrote root `project.yaml` (`engine.code_root: scripts`, `engine.test_root: tests`, rigor standard, automation collaborative) and an adapted `CLAUDE.md` with the New Avalon constraints. Rules retargeted from `src/...` to the real `scripts/...` folders. Local files gitignored. Added `tools/run_headless_tests.py` and the `.claude/skills/avalon-tests` skill, because the engine table's gdUnit4 command does not fit this repo. | `/adopt`, `/project-stage-detect` and `/next-step` are interactive slash commands that the owner runs in a new `claude` session at the repo root. They were not run here. |
| A2 Jolt | `3d/physics_engine="Jolt Physics"` set explicitly, 30 Hz kept. Added `scripts/world/advanced/physics_zone.gd`: bounded floor of at most 64 cells, a cap of 64 bodies, and layers WORLD=1 and DYNAMIC=4 that never touch the pick layer (value 2). | No zone is mounted in a venue yet. That needs an approved site mapping and an adapter in `parkour_space`. No vehicle impulse bridge yet. The 30 Hz vs 60 Hz comparison and the high-speed/snow/boat/crane tests need interactive play. |
| A3 Material Maker | `material_pbr.gd`: opaque UV PBR with a shared material per ID. `test_material_names.gd` shows the export naming groups correctly in `TextureLibrary` for all 12 first materials. Material Maker 1.8 installed, hash checked. | **Blocker:** its headless export (`--export-material --target Godot`) crashes with an access violation on this machine. It did so on 1.8 and 1.7, with the default and OpenGL drivers, before writing any file. The 12 graphs have to be authored and exported in the GUI by a person. `data/advanced/materials/` stays empty on purpose: no dummy assets. |
| A4 meshoptimizer | gltfpack v1.3 installed offline after owner approval (hash recorded in `docs/THIRD_PARTY.md`). `optimize_static.py` now fails anything that loses more than 35% of its triangles. `roundtrip.gd` loads the original and staged GLB through GLTFDocument and compares surfaces, mesh nodes and bounds. Real runs below. | Nothing promoted. At ratio 1.0 the gain was only 1–3% in file size with the same triangle count, which is not a measurable win yet. Screenshot comparison and promotion through the indexer are still manual. 25 of the 45 tracked GLBs are multi-part or carry metadata, so the script refuses them by design. |
| A5 Terrain3D | v1.1.0-stable verified in a lab. The Harbor map (the example maps with real heights are Harbor and PierDistrict; NewAvalon's terrain is flat) was mirrored into region (−256, −256), 256 × 256 at 1 m: **every vertex matches**, with p95 0.0000012 m. The asymmetric-gradient test at a negative origin comes out exact. The lab found that `verify()` was checking off-vertex points against a vertex tolerance. Fixed: it now checks on the sample grid, and `off_grid_error()` measures between vertices. | Between vertices Terrain3D's `get_height` is off by **0.59 m p95 / 0.76 m max** on Harbor slopes, so it does not interpolate like `TerrainMap`. Gameplay must never read heights from it, and a production patch has to clear the plan's 0.05 m road/gate gate on the rendered and collision surface, not on `get_height`. No production patch: that needs an approved West Rock / Emerald Basin rectangle plus texture and control maps. |
| A6 Voxel Tools | `voxel_edit.gd`: optional, with a pure `permits()` bounds check covering the pit edge, protected boxes and radius, plus save-tracker polling. v1.7x GDExtension (stock engine, no custom module) verified in a lab with VoxelLodTerrain, Transvoxel, a flat SDF generator, VoxelStreamSQLite and a VoxelViewer, all 13 checks passing. A scoop really removes rock (SDF −0.99 → +1.50). The protected box, the pit edge and the cooldown are refused. Of 100 rapid attempts, 10 were accepted (the throttle works). The save completes in 6 frames, and the hole persists after unloading and re-entering. | No volume measurement, so **no payment hook**, as the plan requires. Not mounted at a quarry, and not portalled from the main game. The allocation-growth check was not run. |
| A7 Effekseer | `fx_router.gd`, and `collapse.gd` hooked through `advanced_fx` (null by default). The native dust is unchanged when there is no router or no effect, and a test checks that. 1.80.5.1 verified in a lab: every class, property and method the router uses exists, and with the plugin present and no effect the router still defers to native. | **Blocker (art):** no `.efkefc` effects exist. They are authored in the Effekseer desktop editor, and the release ships no samples. The 14 effect IDs in the plan wait on that. |
| A8 integration | — | Depends on all of the above plus owner-supplied assets. |

Feature flags: `scripts/world/advanced/flags.gd`. These are Settings keys `advanced_*`. They default to false and tests do not save them.

## Files

New: `tools/asset_pipeline/roundtrip.gd`, `scripts/world/advanced/{physics_zone,material_pbr,terrain_bridge,voxel_edit,fx_router,flags}.gd`, `tests/advanced/test_advanced_foundation.gd`, `tests/advanced/test_material_names.gd`, `tools/asset_pipeline/{optimize_static,test_optimize_static}.py`, `data/advanced/dependencies.json`, `docs/THIRD_PARTY.md`, this file.
Also new: `tools/run_headless_tests.py`, `.claude/` (reviewed CCGS 1.3.0 plus the `avalon-tests` skill), `CLAUDE.md`, `project.yaml`, `docs/CCGS-LICENSE.txt`, `docs/COLLABORATIVE-DESIGN-PRINCIPLE.md`, `docs/engine-reference/godot/`.
Changed: `project.godot` (one line: explicit Jolt), `scripts/world/collapse.gd` (+3 lines: optional `advanced_fx` hook in `puff`), `.gitignore` (allow entries for the new tracked paths; CCGS local files stay ignored).
Labs (outside the repo, in the session scratch folder): Terrain3D, Voxel Tools and Effekseer lab projects, and a scratch copy of the IndustrialSites demo.

## Rollback

- Physics: delete the `3d/physics_engine` line in `project.godot`. That goes back to `DEFAULT`, which is Godot Physics on this project.
- FX: leave `collapse.advanced_fx` null, or revert the 3 lines.
- CCGS: delete `.claude/`, `CLAUDE.md`, `project.yaml` and the CCGS block in `.gitignore`.
- Everything else is new files that nothing loads at startup. Deleting them removes the work.

## Test receipts (Godot 4.7.1, headless, Windows 11)

Python checks: set `PYTHONUTF8=1`, and give `tools/meridian/run_tests.py` the path with `--godot <exe>`. Without them both fail before any test runs, because of cp1252 decoding and a bare `godot` on PATH.

| Check | DEFAULT backend | Explicit Jolt |
|---|---|---|
| `tools/avalon_layout.py` | pass | — |
| `tools/meridian/run_tests.py` | pass (Nightlife 60/0) | — |
| `tools/narrative/validate.py` | pass | — |
| `tests/advanced/test_advanced_foundation.gd` (26 checks) | pass | pass |
| `tests/advanced/test_material_names.gd` (36 checks) | pass | pass |
| `tools/asset_pipeline/test_optimize_static.py` (14 checks) | pass | — |
| gltfpack stage + round trip: `wreck.glb` 1.0 | 10,528 tris kept, 615,892 → 595,380 bytes, 21/21 surfaces, bounds identical: pass | — |
| gltfpack stage + round trip: `cherry.glb` 1.0 | 7,088 tris kept, 522,672 → 517,332 bytes, 6/6 surfaces: pass | — |
| gltfpack stage: `Platform.glb` 0.8 | 2,868 → 1,620 tris (−44%), surfaces 7 → 6: **rejected and quarantined** (correct) | — |
| `test_road_handling`, `test_parkour`, `test_swimming`, `test_terrain`, `test_textures` | pass | pass |
| `test_road_sculpt` (sandboxed APPDATA) | **fails before this work too** ("[bend] stopped early after 18 checks") | same |
| `test_avalon_collapse`, `test_motors` | do not finish headless (they wait on `frame_post_draw`) | same |
| `test_motor_world` | stops on a runtime error in `quad/wildlife/animal.gd:36` before this work too | — |
| `tools/run_headless_tests.py --advanced` + 5 regression tests | — | 7/7 pass |
| `tools/check_story.py` | — | opening passes (18 shots, 0 failures), then `test_story_activities.gd` hits the script's fixed 90 s timeout. Not caused by this branch: none of the files it copies into its temp project differ from `3a37a74`, and it writes its own `project.godot`. |
| Section 12 standalone smoke (scratch project, Jolt, 30 Hz) | — | `ADVANCED_PLAN_SMOKE_PASS` |
| IndustrialSites demo `-- quarry --check` / `-- dam --check` (scratch copy, already Jolt at 60 Hz) | — | quarry: 54 passed, 1 failed (the "Two overdue below" mission sticks at "Find the surveyor"; the demo is tracked and unchanged, so this failure was already there). dam: 27 passed, 0 failed, exit 0 |

### Re-run on Godot 4.7.2-stable (RTX 3060, Vulkan Mobile)

| Check | Result |
|---|---|
| `--import` | exit 0 |
| `run_headless_tests.py --advanced` + road_handling, parkour, swimming, terrain, textures | 7/7 pass |
| `test_road_sculpt` (sandboxed) | same pre-existing failure ([bend] stops after 18 checks) |
| `test_motor_world` | same pre-existing hang |
| avalon_layout, narrative validate, meridian (Nightlife 60/0), optimize_static tests | pass |
| `test_avalon_collapse` **windowed** | exit 0, 136 sections / 136 impacts / 202 pieces; native dust visible in the frames (`production/qa/evidence/phase*.png`, kept locally) |
| `test_motors` **windowed** | pass |
| Windows x64 export (`Windows Desktop` preset, release) | exit 0, 34 s, single 1,099 MB exe (written to scratch, not `build/`) |
| Exported game, 900 frames, sandboxed APPDATA | exit 0, 0 script errors, wrote only to the sandbox |

The owner's 4.7.2 release export template had been truncated by an interrupted download in this session. It was restored byte-for-byte from the official `Godot_v4.7.2-stable_export_templates.tpz` (sha256 `f298490b…48011`, matching the GitHub digest). The debug template was already identical to the official one.

Not assessed: the editor place/pick/undo flow across all six maps, Story and Citizen session preservation, and frame-time benchmarks of the plan's drive scenarios.

## Owner-chosen sites (2026-12-17)

- **Landscape.** `tools/terrain/coastal_landscape.py` writes an original procedural height map (seed 1928) into `build/Examples/NewAvalon.world.json`: a low ridge along the north (up to 37 m), pine hills on the outer west and east, and dunes behind the beaches. Every placed object, street path, site, district centre and position written in the scripts is protected (0 m, blending up over 170 m), water stays at 0 m, and slopes are limited to 18 %. It refuses to overwrite a world whose terrain is not flat. New games get it. Existing Story saves keep their own flat terrain, because saves are not rewritten. Test: `tests/advanced/test_coastal_landscape.gd` (7/7). Screenshot: `production/qa/evidence/landscape_north_ridge.png`. `tools/avalon_layout.py` still passes. So do the expedition, parkour, secrets, swimming and terrain tests.
- **Physics zone.** The Ironridge quarry demo already runs Jolt boulders on layer 3 with mask 1+3, the same layers as `physics_zone.gd`. Live boulders are now capped at 64 (`pitwork.gd LOOSE_LIMIT`, oldest freed first, continuous collision on), and `events.gd` guards boulders already freed. `check_quarry.gd` adds "loose boulders stay capped at 64".
- **Voxel wing.** `data/advanced/voxel_wing.json`: a 50 × 30 × 50 m box south of the Pump Room, at least 6 m clear of every chamber and passage, with its gate on the Pump Room wall. Test: `tests/advanced/test_voxel_wing.gd` (27/27).
- **Pump Room diggings (playable).** `scripts/expedition/dig_wing.gd`: a `VoxelTerrain` (Transvoxel SDF, SQLite store `user://avalon/pump_room_wing.sqlite`), a CharacterBody3D walker on the voxel collision (layer 6, used by nothing else), a headlamp and a pick (E / D-pad right: 1.2 m scoop, 3.6 m reach, from `voxel_wing.json`). In the cave, a "DIGGINGS" sign and an E prompt sit on the Pump Room's south wall; E at the ladder climbs back out. Leaving writes the dug rock before the wing is freed. A Story save made inside the wing reloads there. Without the add-on the sign reads "(sealed)" and nothing can be dug. `VoxelLodTerrain` was dropped: with any material set, its blocks never load (probed on 4.7.2). Tests: `tests/advanced/test_dig_wing.gd` 17/17 (real rock removed, wall refused, hole survives a rebuild from the store) and the new round trip in `tests/test_expedition.gd` (112 checks, 0 failures). Screenshot: `production/qa/evidence/pump_room_diggings.png`. The Windows release export ships `libvoxel.windows.template_release.x86_64.dll` and runs 900 frames with 0 script errors. Digging pays nothing and counts no tonnes.
- **Southern islands and keys.** `tools/terrain/southern_keys.py` reads `data/advanced/southern_keys.json` and, in `build/Examples/NewAvalon.world.json`, dries the water mask, raises the TerrainMap, shoals the charted seabed into a shelf (0.1 m at the shore, 8% grade) and plants 256 palms and pines copied from tree assets the world already uses (uids `southern_keys_*`). Nine islands, about 1 km² of new land: Saltgrass Island (east, pine hills to 25 m), Gull Key and Lantern Key south of it, and a chain from Little Pelican Key past Big Pelican Key to Heron Key in the south-west. Names are working names. Each beach keeps a flat 18 m strip at 0 m, like the mainland beaches. The islands keep clear of Overdue Island's streamed ground, the Billa Billa resort, the mainland (180 m channel) and the world edge; the script refuses otherwise, and refuses to run twice. Shapes are seeded noise around hand-placed ellipses, not traced from any map. Existing Story saves keep their own water and ground and do not get the islands; new games do. Tests: `tests/advanced/test_southern_keys.gd` 41/41, and `tests/test_swimming.gd` now swims out to every island and walks up its beach (106 checks, 0 failures; 9 failures on the world without islands). Screenshots: `production/qa/evidence/southern_keys_saltgrass.png`, `southern_keys_pelican_chain.png`. Faint sawtooth marks remain at some waterlines, where the 11 m terrain grid meets the 5.5 m water mask.

## What is left, and who it waits on

1. **Art (a person, in desktop tools):** author the 12 Material Maker graphs and export them in the GUI (headless export crashes here), and author the Effekseer effects.
2. **Owner choices (decided 2026-12-17):** physics zone = IndustrialSites quarry (Ironridge demo); landscape = an original coastal island across New Avalon's empty land; voxel pit = a side wing south of the cave's Pump Room. What was built for each is under "Owner-chosen sites" below. Still to do: the in-city quarry venue and the Terrain3D display patch over the new hills. The wing is playable (below).
4. **Interactive:** run `/adopt`, `/project-stage-detect` and `/next-step` in a `claude` session at the repo root. Take the frame-time benchmarks (the downtown, snow, harbor and similar drives need a player at the wheel; this machine is the plan's RTX 3060 target). Play through the editor and the Story and Citizen sessions.
5. **Pre-existing failures to fix separately:** `check_story.py` timing out on `test_story_activities` (90 s limit), `test_road_sculpt` ([bend] stops after 18 checks), `test_motor_world` (`animal.gd:36`), the IndustrialSites quarry mission "Two overdue below".
