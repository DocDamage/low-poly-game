# Implementation checklist

Findings from inspecting `F:\dev\lowpoly world` (the asset root) on 2026-12-14:

- 76 model files: 74 `.blend`, 2 `.glb` (`War_pack_001.glb`, `weapon001_detailed.glb`); the scanner
  treats them as 75 sources.
- 10 byte-identical duplicates (8 `LowpolyVehicleMegaPack/*(1).blend` copies, the second
  `racetrack_0_detailed.blend`, `Zone_ (1)(1).blend`); they are aliased to the kept copy.
- `War_pack_001.blend` and `War_pack_001.glb` are the same pack in two formats.
- Most `.blend` files are saved by Blender 5.3; the race tracks by 5.2. All are zstd-compressed,
  so Blender 5.3 is needed (4.5 cannot read the 5.x headers).
- Every texture is packed into its `.blend`; no external image files.
- Grouping patterns found:
  - Vehicle packs: a body mesh parented to wheel meshes (`Car_001` + `Car_001_Wheel_1L` ...).
  - City packs: flat named items (`Building_001`, `Prop_001`), a `Scene_Diorama` collection
    (a complete demo city), and `Showcase_Panels` helpers.
  - Zone ("Vung") files: flat `VungN_Item_NNN` items on a showcase grid.
  - Farm / Medieval / race-track props: empty "container" objects (`Buildings`, `Fences`, `Barriers`).
  - Race tracks 0-4: complete environments with `-col` / `-colonly` collision naming.
  - Sketchfab-derived food packs: nondescript names (`Material2.017`), offsets baked into vertices,
    or deep wrapper hierarchies (bread pack: 9,000+ objects).
  - Wild West Hex: 28 hexagon diorama tiles (`Platform_*`) with items standing on them.
  - `Asset pack.blend`: one merged 3.3M-vertex mesh (a full scene).

## Checklist

1. [x] Inspect assets, Godot (4.7.2 on the desktop), Blender (5.3 + 4.5), GPUs (RTX 3060 + UHD 770).
2. [x] Blender batch converter: `.blend` -> `.glb` + manifest (names, collections, visibility), applied modifiers.
3. [x] Scanner: recursive discovery, content hashing, duplicate detection, `.blend`/`.glb` pairing.
4. [x] Grouping: hierarchy, containers, spatial clustering, hex/platform dioramas, prefab collections,
       showcase/camera/light/helper exclusion, `-col`/`-colonly`/`-noimp` rules, user overrides,
       island splitting for meshes merged by material (food packs).
5. [x] Extraction: per-asset scenes with showcase offsets removed, shared textures (PNG, deduplicated),
       merged prefabs; stable IDs; catalog metadata (dimensions, anchor, footprint, category, tags).
       Rebuilt scenes go to a new generation folder (`assets/<file>/g<gen>/`) so a running app never
       reloads a path that was rewritten under it.
6. [x] Thumbnails: offscreen rendering (3 slots), PNG cache, incremental, only for visible drawer cells.
7. [x] UI: dark theme, toolbar, virtualized asset drawer (search, filters, favorites, recents,
       thumbnail size, large preview), properties panel, status bar, help panel, dialogs kept on screen.
8. [x] Grid: shader grid with major lines, snap spacing presets, height, world size/expand.
9. [x] Placement: drag-and-drop with translucent preview, footprint, validity, rotation,
       ground/surface modes (with top-surface fallback when the ray hits a wall), overlap rules,
       stamp tool, Escape cancel.
10. [x] Editing: select/move/rotate/height/scale/duplicate/delete, outline, undo/redo, shortcuts.
11. [x] Camera: isometric default, pan/zoom/orbit, focus, reset, top-down, perspective.
12. [x] Persistence: JSON worlds, save/save as/load/new, recovery backups, dirty flag,
        missing-asset placeholders, asset-folder relink.
13. [x] Quality presets (integrated GPU), renderer fallback (Compatibility).
14. [x] Verification with real assets + export build + docs. See README sections 8-10.

## Verification log (2026-12-14)

- Full index of `F:\dev\lowpoly world`: 75 sources, 56 converted, 65 extracted, 10 duplicates,
  8,431 assets, 0 errors (first run about 18 min; Blender output is reused afterwards).
- `tests/test_grid_math.gd`: 25/25.
- In-app acceptance (`--wb-selftest`): 136/136 in the 4.7.2 project, in the exported exe, on the
  Intel UHD 770, and on the OpenGL Compatibility renderer.
- Import pipeline (`--wb-mode pipeline`): 35/35 in the project and in the exported exe.
- Export: 4.7.2 Windows templates installed (official release, SHA-512 checked);
  `build/LowpolyWorldBuilder.exe` exported with 4.7.2 passes 136/136 and 35/35.
- Full rebuild of the library (extractor v8, Blender output reused): 953 s, the same 8,431 IDs.
- Bugs found and fixed by these runs:
  - synthesized drags needed a real cursor position;
  - a drawer resize on selection shifted the view;
  - surface mode failed when the ray hit a wall;
  - dialog title bars overlapped the toolbar;
  - the thumbnail pending count ignored renders in progress;
  - a rebuild could leave placed objects as placeholders (stale in-process loads of rewritten
    files).
