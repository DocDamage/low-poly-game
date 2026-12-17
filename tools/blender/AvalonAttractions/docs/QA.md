# QA scope
Read actual execution logs: GLB_VALIDATION.txt, EXTENDED_ASSET_VALIDATION.txt,
GODOT_SMOKE_TEST.txt and EXTENDED_TEST.txt. Blender source generator and Godot
controllers are self-contained. The previous base-pack safe-regeneration and
native action logs are retained; the environment build uses the same pipeline
with the texture generator added.

This is an expanded standalone playable integration kit, not a full production
merge into New Avalon. The game engine's final character controller, mission
manager, professional navigation mesh, audio, streamed chunks and save system
remain host integration work. No repository changes were pushed.
NPC navigation uses authored AStar3D walkable routes, dynamic graph closure
and physically moved bodies, not a city-wide baked navmesh. NPCs do not ride
elevators or zip-lines. Wildlife has simple route-based movement and fake
articulation, not fully rigged locomotion, collision or ecological simulation.
Pond fish swim on visual fixed-height routes; water surfaces remain visual.
Climate models temperature/humidity drift and local particles, fan operation
and wildlife activity. It is a game simulation, not fluid/thermodynamics.
Parkour has collision queries, vault/mantle, climbing, crouch, stamina and
wallrun/jump; only fixtures and basic smoke-tested scenes are verified.
No complete playthrough or frame-rate profiling with the main city was run;
the existing base attraction chunk/geometry limitations remain. Glazing panels
are visual and not full containment colliders. NPC path graphs are deliberately
restricted to authored corridors. Quest progress persists while switching
destinations during one demo session, not across restarts; host save integration
is documented. Story mission tasks are original local extensions, not existing
canonical screenplay alterations. Procedural textures are restrained low-poly
surface detail, not photoreal scanned PBR. LOD variants are not automatically
swapped in runtime; use the host's streaming/LOD system.
