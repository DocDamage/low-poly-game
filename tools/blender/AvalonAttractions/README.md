# New Avalon Attractions — Expanded playable edition
Three original modular attractions: Timberhaven, Chronos Tower and Eden Nexus.
This is a standalone replacement pack with updated, textured environment GLBs,
wildlife, ranger and quest models and a playable Godot demo. No repo writes.

## Start now
1. Open godot/project.godot in Godot. In a Git checkout, run the rebuild commands below to generate and stage the local GLBs first; generated binaries are excluded by repository policy. The standalone ZIP has them already staged.
2. Run the demo scene. Keys:
   WASD and mouse (click to capture); Space jump, vault, mantle or climb;
   Shift sprint / airborne wallrun; Ctrl crouch; E mechanism; C climate console;
   F investigate the current story object; 1/2/3 destinations; R respawn;
   Esc releases mouse.
3. Follow the illuminated objective indicator and on-screen distance.
4. Open generated/all/Attractions.blend to edit attractions. Open
   generated/fauna/Wildlife.blend to edit 18 individual wildlife, NPC and quest
   props; choose Wildlife Catalog or Quest Prop Catalog for arranged inspection.

## Rebuild
In the pack root, Blender 4.3.2 tested, use:
```bash
blender -b --factory-startup --python-exit-code 1 --python build_all.py
blender -b --factory-startup --python-exit-code 1 --python build_fauna.py
python validate.py
python validate_extended.py
python stage_demo.py
godot --headless --path godot --editor --import
godot --headless --path godot --script res://smoke_test.gd
godot --headless --path godot --script res://extended_test.gd
godot --path godot
```
Rebuild a single environment via build_all.py -- timberhaven, chronos or eden.
Pilot-tested source uses Blender 4.3.2 and Godot 4.8 stable; 4.7.x / Blender
5.x are not separately tested. Environment GLBs retain 30 Godot physics
mechanisms, editable authored preview actions in Blender, collisions, UVs and
two alternate detail levels. Assets are original generated geometry.
See docs/QA.md, docs/INTEGRATION.md, docs/EXTENDED_SYSTEMS.md and test logs.
