# Neon Mile — existing Vegas-inspired artwork and story integration

Verified against New Avalon's revision-4 starter map at upstream commit
`e10142d9d078b17f715bcb2767c11503e66d548e`. The five existing native landmarks
are described in `docs/LANDMARKS.md`, with source in
`tools/blender/StreetSource/strip.py`, Landmarks.blend and Interiors.blend. The
Vegas district is part of the original game, not a separate mode or map.

| Native landmark | Original world placement (x,z) | Chapter Three scene | Real attraction |
|---|---|---|---|
| The Neon Pearl | 1366, -612 | X05_O01 — compare projection cues | Conduct the light show |
| Mirage Mile | Missing from the starter map; new lot 1374, -343, yaw 90° | X05_O02 — corroborate the held pulse | Join the street performers |
| Royal Flush Club | 1550, -334 | X05_O03 — permitted staff record | Pair the suits |
| Lucky Succulent | 1656, -334 | M12_O02 — revue cost and repeating phrase | Plan the desert revue |
| Paradice Palace | 1762, -334 | M12_O03 — technical log and privacy decision | Stop the reels |

**Placement:** On loading or upgrading a stock revision-4 city,
`world_io.gd` invokes `nightlife_layout.gd`. It uses the original Mile asset
only if its imported exterior resource exists. The 134 × 52 m oriented
footprint occupies the open lot between the 1278/1470 north–south and
-402/-284 east–west streets. The original four venues stay put. Reuse existing
Mile copies without adding duplicates. Leave sculpted terrain, new road
conflicts, overlapping objects, water, moved landmarks and deliberately
deleted post-migration placements untouched. The stock JSON is not replaced.
The migrated site becomes a normal world object saved by the native editor.

**Mission implementation:** Each of the five existing Chapter Three objective
IDs now resolves the actual placed, visible, non-missing venue UID, routes to
its entrance, checks the player's room UID and requires a fresh receipt from
the corresponding native attraction. The receipt is scoped to the actual
venue UID and activity key, not just the player activity tally. Complete the
activity using its existing controls (X where prompted); investigate via Story
afterward. The previous proof IDs and route choices remain intact; saves that
already completed these objectives do not replay them. Older/custom worlds
without a required imported venue use a clearly labeled authorized archive
review at the Neon Mile district anchor, never fabricated activity completion.
Existing legitimate/independent/criminal route selection remains available.
No wagers, payouts or mandatory gambling.

**Opening:** The full Start Over edit dedicates 01:42.50–01:59.50 to the five
actual placed venues, then returns to Lyric; the song duration and story beats
are unchanged. Missing venues use the district establishing view, never a
false site label.

**Validation:** The isolated Godot suites exercise cue durations, venue
identity, saved baselines, wrong-asset and wrong-UID rejection, safe placement,
no duplication and deliberate deletion. The production placement algorithm
was also tested against the upstream district's actual geometry, all road
paths and water mask; the entire upstream object's bounds were checked for
overlap. Final visual verification requires the user's original imported
landmark and floor resources. Use the existing Blender/import pipeline
documented in docs/LANDMARKS.md; do not regenerate manually edited models.
No new meshes or placeholder art were made.
