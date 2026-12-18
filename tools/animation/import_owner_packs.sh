#!/usr/bin/env bash
# Re-imports the owner's licensed Mixamo/Fab animations (F:/dev/Scaleborn - Dragon Rider Game/new animations)
# into data/animation/imported_clips.json, then re-cuts the combat moves.
# Left out: "Human Animations/exported-model.fbx" (its rig's hip translation units and leg poses do not retarget correctly yet).
# Usage: tools/animation/import_owner_packs.sh <godot.exe> <scratch dir for unzipped packs>
set -e
G="$1"; X="$2"
S="F:/dev/Scaleborn - Dragon Rider Game/new animations"
rm -f data/animation/imported_clips.json
run() { "$G" --headless --path . --script tools/animation/import_fbx_clips.gd -- "$@" 2>&1 | grep "imported"; }
run --src "$S/katana animations" --src "$S/stand animations" --src "$S/Mixamo Ledge and Cover" 
run --top "$S"
for z in "Capoeira Pack:Cap_" "Creature NPC Pack:Npc_" "Farming Pack:Farm_" "Great Sword Pack:GS_" "Magic Locomotion Pack:Mag_" "Pro Longbow Pack:Bow_" "Pro Magic Locomotion Pack:PMag_" "Sword and Shield Pack:SS_"; do
  n="${z%%:*}"; mkdir -p "$X/$n"; unzip -qo "$S/$n.zip" -d "$X/$n"
  run --src "$X/$n" --prefix "${z##*:}"
done
"$G" --headless --path . --script tools/animation/cut_combat_clips.gd 2>&1 | grep "len "
