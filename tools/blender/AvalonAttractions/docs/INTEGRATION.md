# Integrating the playable extension with DocDamage/low-poly-game
1. Keep this as a standalone import initially. Copy the updated base GLB files
   of the desired environment (TH_, CT_, EN_) and WI_/QP_ reusable props to
   the host's dedicated data directory. All base environment chunks share a
   local origin per attraction. Move the whole destination parent, not the
   independent chunks. Do not copy source .blend or LODs into the normal
   asset scan unless deliberately configured.
2. Default demo expects GLBs at res://data/; if placed elsewhere change the
   path constants in wildlife_actor.gd, npc_navigation.gd and story.gd.
   Godot imports -colonly meshes as physical static bodies, as before.
3. Attach mechanisms.gd to a Node3D; call install(destination_root) once.
   Player platform movement uses the body's transferred collision shapes.
   Provide time-of-day integration to use the city's game clock.
4. Add Climate, Wildlife and Navigation scripts as children of the destination
   root, then invoke the respective install methods (see demo.gd). Forward
   climate fault_changed into fan control; the demo shows sync_fan().
   Wire the existing interaction action to climate.toggle_near, mechanism
   toggle_nearest and story.interact. Avoid overwriting host InputMap.
5. Parkour.setup(player, capsule_collision_shape), update(delta,direction,
   forward,jump,sprint,duck) before host move_and_slide. If it returns true,
   preserve the velocity it assigned. Otherwise use host locomotion. Map
   sprint/crouch to host input. Layer 1 is the tested environment collision
   mask; adjust query mask and NPC mask to host convention.
6. NPC A* graph is local, authored and limited to selected corridors. For
   city-wide coverage, bake the host navmesh from imported collision,
   connect levels/lifts manually, and let its navigation agents use the graph
   as district goal routing. Do not assume the A* graph covers every room.
7. Story.install(prefix, destination_root, climate, saved_progress) and connect
   objective_completed(area,index) / completed(area) to mission manager.
   Save progress_by_area and evidence or derive evidence from progress;
   restore Genesis operational state when progress is 4 (see demo.gd).
   Host screenplay, voiceover, rewards and cutscenes remain authoritative.
8. NPC/wildlife updates are deliberately lightweight; use visibility/distance
   suspension and chunk streaming in production. LODs are alternate files,
   not auto-swapping scenes: preserve collider/actor/marker subtrees while
   replacing visual static meshes. Profile complete city before shipping.
9. Original 128px tileable maps are under textures; Blender source has packed
   images and GLBs contain embedded PBR maps. Keep the equivalent PBR
   materials for Godot; do not double-tint vertex colors.
10. Open generated/all/Attractions.blend (3 scenes) or
    generated/fauna/Wildlife.blend (individual assets plus catalog scenes).
    Blender preview actions are illustrative, GLBs are exported at rest so
    Godot physics and actor scripts are the single runtime animation authority.

No main-repository file was edited. Audit of the prior base pack is retained.

The public source checkout contains generators, source manifests (under docs/), demo controllers, and the validation reports. Rebuild the ignored generated asset folders locally; the ZIP distribution is separate.
