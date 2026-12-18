# Held props

Models townsfolk hold during clips (data/animation/clip_props.json): crate, parcel, basket, tray, bin_bag, scrap, rifle, pistol, sword, shield, spear, staff.
Each object is named like its clip_props.json key and built at the size of the shape it replaced, so the at/rot offsets there still fit.

## Rebuild

    blender --background --factory-startup --python build_held_props.py

Writes HeldProps.blend here and data/props/held_props.glb (run a Godot --import afterwards).
