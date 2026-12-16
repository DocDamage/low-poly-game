# low-poly-game
a low poly gta type game

## New Avalon Expeditions

Use **P → Expeditions** in Story or Citizen to explore 14 new districts, the connected cave network and four dive sites. Visit the bandstand on New Haven Green to begin **Dead Letters**. Look for pink tags to discover **B-Sides**. [Field guide and controls](docs/EXPEDITIONS.md)

## Source checkout

This repository contains the Godot 4.7.2 project code, editor, story, tests, build scripts and six example map layouts. The playable game also depends on local resources. The example maps store references to models along with placements and terrain data.

Before opening the project on another machine, restore the following from your own licensed local installation. Keep the same paths relative to `project.godot`.

- Restore the resource folders under `scenes/` alongside `main.tscn`. Godot loads some meshes and textures when compiling scripts.
- Restore `CityAudio/`, `CityAudio_B/`, `CityAudio_C/`, `CityRadioPack/` (including its helper script) and `Music/`. Merge the local bulletins into `data/story/` without replacing `opening/`. Windows can generate the in-world bulletins with `tools/story_radio.ps1` and ffmpeg. The [opening](docs/OPENING.md) includes a short instrumental cut and separate slots for recorded actors. Import the optional local song to unlock the full 105-shot film.
- For the cinema and reading room, restore `build/Movies/` and `build/Collections/`. Preview images linked in the local guide are also kept offline.
- Keep the source asset packs outside the repository. Set the asset folder in World Builder and run **Index / Rescan** to rebuild the local library. The paths in the original guide below are examples from the development machine.

With the resources in place, open `project.godot` in Godot to import them. On Windows, set `GODOT_EXE` to the Godot executable and run **Launch Story.cmd**. See the [New Avalon guide](docs/NEW_AVALON.md) for controls and tests.

Without local packs, run `python tools/avalon_layout.py` with Python 3.10 or later for street layout checks. Run `python tools/check_story.py` with Godot 4.7.2 installed for story, opening, activity, street and snow checks.

# Lowpoly World Builder

**[New Avalon](Launch%20New%20Avalon.cmd)** · [Story mode](Launch%20Story.cmd) · [Citizen guide](docs/NEW_AVALON.md)

Launch Story to start or resume the eight chapters of *Somewhere Between Here and Tomorrow*. Meet 28 characters and investigate 24 linked cases. Press **Q** at a gold marker, **T** to join a street encounter, **Y** for evidence and **P** for your phone. [Story and activities](docs/NEW_AVALON.md#somewhere-between-here-and-tomorrow) · [Opening and actor recording](docs/OPENING.md) · [Street encounters](docs/STREET_LIFE.md#meeting-neighbors-in-new-avalon)

Open **P → Activities** in Story to fly the gate course, skydive, ride a jet ski, bungee jump, run the rooftops, climb East Ridge or play one of eight cabinets at Afterglow Arcade. [Sports controls and arcade guide](docs/NEW_AVALON.md#sports)

**[Launch World Exhibition](Launch%20World%20Exhibition.cmd)** · [All 72 buildings](build/Examples/Landmarks.png) · [Outdoor tower](build/Examples/ExhibitionTower.png) · [Visitor guide](docs/LANDMARKS.md) · [Activities and museum collection](docs/ACTIVITIES.md)

**[Choose a role](Launch%20World%20Builder.cmd)** · [Street life, shops, careers and rail routes](docs/STREET_LIFE.md) · [Blender sources](tools/blender/StreetSource/)

**[Launch Railway](Launch%20Railway.cmd)** opens West Quay. [Train controls and city services](docs/CITY_OPERATIONS.md) · [Blender source](RailSource/Pier_Railway.blend)

**[Launch Pier District](Launch%20Pier%20District.cmd)** starts at 06:30 with 120 residents. Press **Play** and open **Town → Trade** to follow the fish van to Rolls Royce Sushi. Explore 115 destinations through **Town → Places**. [Controller, River Trail and shops](docs/STREET_LIFE.md#controller) · [Neighborhood controls and milestones](docs/CITY_PLAY.md) · [Audio settings, credits and testing](docs/AUDIO.md)

[Waterfront](build/Examples/PierDistrict.png) · [Directory](build/Examples/PierDirectory.png) · [Restaurant](build/Examples/PierDining.png) · [Classroom](build/Examples/PierClassroom.png) · [Market](build/Examples/PierMarket.png)

[Play guide](docs/CITY_PLAY.md) · [Open the Ultima City gallery](Launch%20Ultima%20City.cmd) · [Converted models](../Ultima%20City/Preview.png)

Use **Build** or **City pack** in the game view. Press **F2** for all editing tools.

**[Launch Market Square](Launch%20Market%20Square.cmd)** opens a generated town with two camera bookmarks. Press Play to see commuters, buses and deliveries. To build your own town, use **File → New world**, then **District → Generate city**. See the [city guide](docs/CITY_ROADMAP.md) for lot editing, street upgrades and service overlays.


**Try the city builder** by double-clicking [Launch Harbor.cmd](Launch%20Harbor.cmd).
Use **Play** to start traffic, **Camera** to explore, and **F1** for controls.
The [city guide](docs/CITY_ROADMAP.md) covers the new tools and Windows build.

A Windows desktop 3D world/city builder made with **Godot 4.7.2** (standard build, GDScript).
You open the asset drawer, find a model, drag it into the 3D view, see a translucent preview
of the real model with its grid footprint, rotate it, and drop it. It snaps to the grid.

It works with the packs in `F:\dev\lowpoly world` (sr90 packs: city, vehicles, farming,
wild west, war, weapons, food, race tracks, low-poly asset pack) and with any other folder
of `.blend` / `.glb` / `.gltf` files.

**Your downloaded files are never modified.** Converted models, thumbnails and metadata go to
a separate *library* folder, which by default is `<asset folder>\_WorldBuilderLibrary`.

---

## 1. Requirements

| What | Version used and tested | Needed for |
|---|---|---|
| Windows | Windows 11 Pro | everything |
| Godot | **4.7.2-stable, standard (non-.NET)**: `Godot_v4.7.2-stable_win64.exe` | running from source, exporting |
| Blender | **5.3.0** (`C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`) | converting `.blend` files. Your `.blend` files were saved by Blender 5.2/5.3, so older Blender versions cannot read them. `.glb`/`.gltf` sources need no Blender. |
| GPU | Vulkan (Mobile renderer, default) or OpenGL 3.3 (Compatibility renderer) | tested on RTX 3060 and Intel UHD 770 |

## 2. Setup and launch (Windows)

1. Keep the project folder where it is: `F:\dev\lowpoly world\WorldBuilder`.
2. Double-click **`Launch World Builder.cmd`**. It looks for
   `Godot_v4.7.2-stable_win64.exe` on your desktop. If Godot is somewhere else, set
   `GODOT_EXE` first:
   ```powershell
   setx GODOT_EXE "C:\path\to\Godot_v4.7.2-stable_win64.exe"
   ```
   Or start it directly:
   ```powershell
   & "$env:USERPROFILE\OneDrive\Desktop\Godot_v4.7.2-stable_win64.exe" --path "F:\dev\lowpoly world\WorldBuilder"
   ```
   (Opening `project.godot` in the Godot editor and pressing F5 also works.)
3. **First run:** the *Assets: folder, Blender, indexing* dialog opens.
   - **Asset folder:** it suggests a folder that contains model files. Check it (here:
     `F:/dev/lowpoly world`) or click *Browse…*.
   - **Library folder:** keep *Automatic*, or choose another folder for converted files.
   - **Blender:** it is detected automatically; *Detect* / *Browse…* change it. The line
     below it says whether that Blender version can read your files.
   - Click **Index / Rescan**. Progress and a log are shown, and the drawer fills while it
     works. For your full asset folder the first index took **about 18 minutes**:
     56 `.blend` conversions in Blender, then 65 files extracted into 8,431 assets.
     Later rescans only process changed files and take seconds.
4. Close the dialog and start building.

Settings are stored in `%APPDATA%\Godot\app_userdata\Lowpoly World Builder\settings.json`.
Recovery backups are stored in the `recovery` folder next to it.

## 3. Building a world: the main workflow

1. **Find an asset** in the bottom drawer. Use the search box (name and tags), the category
   list (All / Favorites / Recent / Buildings / Roads / Terrain / Nature / Animals / Vehicles /
   Furniture / Props / Food / Weapons / Military / Characters / Prefabs / Uncategorized), and the pack
   filter. Hover a thumbnail for name, category and pack. Click it to see a large rotating
   preview and details (size, source file, parts, why it was grouped this way).
   The drawer opens on **City starter**: buildings, roads, nature and vehicles from the city
   packs, and the fish and sea animals (set under `starter` in `data/import_rules.json`). It
   remembers the list you last chose.
2. **Drag it into the 3D view.** A translucent copy of the real model follows the cursor.
   Its footprint on the grid is shown green (valid) or red (blocked or outside the world).
   - Press **R** / **Shift+R** while dragging to rotate (90° by default; the toolbar sets
     45/15/5°).
   - **Release** to place exactly one copy where the preview was.
   - Releasing over the drawer or a panel, or pressing **Esc**, cancels.
3. **Many copies:** double-click an asset (or press B) to use the **Stamp** tool. Each click
   places one copy, Ctrl+wheel rotates, and right-click or Esc stops.
   - **Buildings face the street:** a building dropped or stamped next to a road turns its
     front to the road and lines its side up with the road's edge. R turns it from there.
     The checkbox in the row under the toolbar turns this off.
4. **Roads:** press **N** (or the toolbar *Road* button) and drag across the ground.
   - The road follows the path you drag, with as many bends as you trace. Dragging back over
     it shortens it again, and a fast mouse move is filled in. Each tile becomes the
     straight, corner, T-junction, crossing or dead-end piece its neighbours need. Tiles
     already there are re-pieced to join up, and a straight next to a junction gets a crosswalk.
   - **Shift+drag** fills a rectangle (parking lots), **Ctrl+drag** erases, a click lays one tile.
   - The row under the toolbar picks the kit: *Street 12 m*, *Parking lot 12 m*, *Dirt road 6 m*
     or *Highway 24 m*, all from the Low Poly Roads pack. Each kit has its own tile size.
   - **Bends** picks how a bend in the drag is built: a tight corner tile, or one of the kit's
     wide curves (street: 24 m or 48 m; dirt road: 12 m; highway: 192 m). A wide curve needs
     a straight run as long as the curve on both sides of the bend. A shorter bend gets a tight
     corner, or is left out in a kit without one (the highway). Erasing part of a curve takes
     it out; roads inside a curve's bend, or branching off it, are refused.
   - **Decorate street** puts the kit's street furniture on new straight tiles (street: lamps
     on both sidewalks every second tile, a bench every fourth). It goes when the tile does.
   - New road clears the trees, bushes and plants standing on it (on a curve, only those on
     the arc). The preview hides them while you drag, and undo brings them back.
   - One drag is one undo step. Blocked cells are skipped and the status bar says why.
     Right-click or Esc ends the tool.
5. **Scatter brush:** pick one or more assets in the drawer (Ctrl+click picks several), press
   **P** (or *Scatter*) and drag. Each dab drops copies at random spots in the circle, a random
   one of the picked assets with a random turn and size, kept *Spacing* apart from each other
   and from the trees and props already there. Roads, buildings and vehicles are left clear.
   **Ctrl+drag** erases copies of the picked assets, **Ctrl+wheel** sizes the brush, and the
   row under the toolbar sets radius, spacing (*Fit* suits it to the assets), size range and
   random turn. One stroke is one undo step; Esc during a stroke takes it back.
6. **Line tool:** pick a fence, wall or hedge (and, if you like, a small post with it), press
   **L** (or *Line*) and drag a path. Long thin pieces are laid end to end, turned along each
   straight leg, and the post goes at both ends and at every bend. *Fit* decides how a leg
   that is not a whole number of pieces long is filled: **Stretch to fit** (default) uses the
   nearest whole number of pieces, stretched or squeezed a little along their length so they
   meet exactly (the status bar shows by how much); **Whole pieces** snaps the line instead,
   so every piece keeps its true size and each corner moves up to half a piece.
   Anything else (lamps, trees, bollards) is placed every *Spacing* metres (0 = automatic).
   **Shift** draws a straight line in 15° steps, R turns the pieces, and one drag is one undo
   step.
7. **Edit:**
   - Click an object to select it (the whole asset is selected, with an outline and a box).
   - Drag a selected object to move it. It snaps, and one drag is one undo step.
   - R rotates, PgUp/PgDn raises or lowers, Ctrl+D duplicates, Del deletes, and Ctrl+Z /
     Ctrl+Y undo and redo.
   - The **Properties** panel (right) edits exact position, rotation, scale (scale only
     changes when you set it), placement layer, *Snap to grid*, *Drop to ground*, and
     per-asset corrections (anchor or height offset, footprint override, category).
8. **Textures (Fab materials):** texture sets in your *texture folders* can cover the ground
   and be laid over objects. The Epic Games launcher's Fab folder
   (`%LOCALAPPDATA%\com.epicgames.eglv2\FabLibrary`) is searched from the start, so materials
   you added from Fab there show up by name ("Stucco Wall", "Wall Paint (blue)"), at their
   real scanned size. *Assets ▸ Texture folders…* adds other folders: Fab texture-set zips (1K
   or 2K, no need to unzip), Poly Haven or AmbientCG downloads, or plain pictures.
   - **Ground:** with nothing selected, the Properties panel has the ground's colour, a
     texture, *Strength* (how much texture over the colour) and *Tile size* (metres per copy).
     It is saved with the world.
   - **Objects:** select one or more and choose a *Surface texture*. **Grain** keeps the
     model's colours and adds the texture's light and dark detail; **Paint** shows the
     texture's own colours. *Strength* and *Tile size* as above. The texture is projected
     in metres and moves and turns with the object.
   - Every change is one undo step (a slider drag too). A texture that is no longer in your
     folders is kept in the world and reported in the panel; it shows again once found.
9. **Ground (Sculpt):** press **U** (or *Sculpt*) and hold the mouse button to shape the
   ground: drag raises it, Ctrl+drag lowers it, Shift+drag smooths it. The row below the
   toolbar also has *Flatten* (levels to the height where the stroke starts), *Brush radius*
   (1–200 m, or Ctrl+wheel) and *Strength*. Each stroke is one undo step.
   - Objects standing on the ground move with it while you hold the button, and the stroke
     is still one undo step. Trees, plants, props, vehicles and furniture stand on the ground
     at their middle. Buildings and other large pieces stand on their lowest corner, so no
     corner floats. Raised or stacked objects stay where they are. New objects, moves, the
     Scatter brush and the Line tool follow the ground too.
   - **Roads follow the ground.** A road tile standing on the ground bends over it, so a
     road you sculpt a hill under (or dig a lake beside) runs up and over the hill. Its tiles
     meet with no gaps or steps, and its lamps and benches ride along on the pavement. The
     tiles bend whenever the ground under them changes, and back again on undo. A tile
     raised with PgUp, or tilted by hand, stays rigid.
   - A new road is laid level at the height of the ground where the drag starts. The ground
     under it is levelled to the road, with a short slope at its sides, in the same undo step.
     Objects next to the road move with that ground.
   - The ground is a height map of 512 × 512 points across the world's longer side (about
     2 m apart in a 1000 m world), up to 400 m up or down. It is saved with the world. A flat
     world is still drawn as one plane; a sculpted one is drawn in pieces that get coarser
     with distance, and hills cast shadows.
10. **Water:** press **K** (or *Water*) and drag to paint water; Ctrl+drag dries it up again
   and Ctrl+wheel sizes the brush. *Kind*, in the row below the toolbar, chooses:
   - **Lake: flat.** One level surface at the height of the ground where the stroke starts,
     or at the level of the water it starts in. Lakes on hills and in valleys each keep their
     own level. On a slope the ground is dug out on the high side and banked up on the low
     side to hold the water, in the same undo step.
   - **River: follows the ground.** The surface follows the ground under the brush, so the
     river runs downhill. It shows white streaks over rapids, falls over a cliff as a white
     sheet and churns in the pool below. Sculpt the valley first.

   The bed is dug out under the water: it slopes in from the shore and is deeper in the
   middle of a big lake than in a pond or a narrow river. One stroke is one undo step.
   - **What is in the water:** rocks, plants and props placed or moved into water sink to the
     bed; boats and ships float at the water line and ride the waves (only the picture moves;
     the saved height stays). When water is painted, dried up or made deeper, what rested on
     the bed or floated moves with it, in the same undo step. Buildings, roads and land
     vehicles are never moved by water. The Scatter brush leaves trees and the like out of
     the water, but paints rocks and reeds into it.
   - **Fish and sea animals** (category *Animals*: the 40 fish of *Low Poly Fish Pack 40* and
     the 16 animals of *Ocean Animals*) swim. Put in water, each goes to its own depth:
     flatfish and deep-sea fish low, flying fish, tuna, marlin and the like near the
     surface, the rest in between, always wholly under the water and clear of the bed. It
     swims slow loops around where it was placed, head first and with a little sway; only
     the picture moves, its saved place stays, and what you click moves with it. Fish of
     one kind close together (within the same 12 m square) swim the same loop as a school.
     A selected fish holds still at its saved place, so it is easy to move. Lobsters, crabs,
     urchins and starfish stay on the bed. A fish put on land just lies there, and water
     too shallow for it puts it on the bed. The Scatter brush paints fish only into water
     deep enough for them, which is the quickest way to paint a school. Fish are animated
     within 260 m of the middle of the view (or the view's width, if larger).
   - **On water** (Properties panel, under the asset's corrections) sets what an asset does in
     water: *Automatic*, *Floats*, *Swims*, *Sinks to the bed* or *Stays at ground height*.
     The choice covers every copy of the asset and moves the copies already in water, as one
     undo step. *Automatic* floats assets named or tagged as boats (boat, ship, yacht, canoe,
     kayak, ferry, dinghy, barge, catamaran, gondola, raft…), makes animals tagged or named
     as fish or sea life (shark, squid, turtle, ray, eel…) swim, and leaves those that live
     on the bottom (lobster, crab, urchin, starfish, coral…) on the bed.
   - **How it looks:** Gerstner waves (bigger with wind, calmer in ponds, rivers and the
     shallows). On shores open to wider water, waves steepen, break into a white line and
     wash up the beach. There is light absorbed with depth from sandy shallows to the *Deep*
     colour, refraction of the bed (with caustics), a reflection of the sky and of the placed
     objects (not of those wholly under the water), foam on the shore, around anything standing in the water and on crests in
     strong wind, and sun glints. Ripples and foam on a river drift downstream. Dropping an
     object in splashes and sends out rings; moving one through the water leaves a wake.
     Rain draws falling streaks and a ring and a little splash where each drop lands, and
     dims the sun.
   - **Water panel** (select nothing): *Style* presets (Clear lake, Tropical sea, Deep ocean,
     Mountain lake, Muddy river, Pond), *Shallow* and *Deep* colours, *Clarity*, *Wind*,
     *Rain*, *Wind from*, *Depth* (in the middle of a big lake) and *Bank* (how far the water
     line is below the ground). Each change is one undo step; water is saved with the world.
11. **Save:** Ctrl+S, or File ▸ Save / Save as. The title shows `●` and "unsaved changes"
   until you save. Worlds are `*.world.json` files (versioned, readable JSON that stores
   asset *references*, not model data).

### Grid and placement rules
- Square grid on the XZ plane, Y up. Spacing can be 0.1 / 0.25 / 0.5 / **1** / 2 / 5 / 10 m
  (toolbar, or `[` and `]`), with major lines every 10 cells. Grid lines can be shown or
  hidden (H) and snapping turned on or off (G).
- **Changing the spacing never moves objects that are already placed.**
- Snapping is footprint-aware. An odd number of cells centres the object on a cell, and an
  even number aligns it to grid lines. So a 1×1 prop sits in a cell, a 2×2 tile covers
  exactly 4 cells, and road or terrain tiles meet edge to edge. The preview and the final
  drop use the same function, so the preview always matches the result. Negative
  coordinates and rotated footprints are handled.
- Objects keep their real relative sizes and sit on their bottom (bottom-centre anchor).
  The placement **Height** box raises the ground plane.
- **Ground** mode places on the grid plane. **Surface** mode (T) places on top of whatever
  is under the cursor, such as a roof, table or platform.
- **Overlap rules** (World settings): by default objects on the same layer may not overlap.
  The layers are terrain, road, structure, vehicle, furniture and prefab. Vehicles may stand
  on roads and props may stand on terrain. The rule can be turned off, or made strict.
- **World size** defaults to 1000 × 1000 m (1 km a side). Worlds saved before keep their own
  size. World settings can change or expand it, and can
  fit it to the objects.

## 4. Controls

| Action | Mouse / key |
|---|---|
| Place asset | drag from drawer → release in view |
| Rotate preview / selection | R (right), Shift+R (left); toolbar ⟲ ⟳ |
| Cancel placement | Esc, or release over a panel |
| Stamp tool / Select tool | B / V (or toolbar *Stamp* / *Select*) |
| Road tool | N (or toolbar *Road*): drag = road along the path (drag back = shorten), Shift+drag = area, Ctrl+drag = erase; kit, bends and decoration in the row below the toolbar |
| Scatter brush | P (or toolbar *Scatter*): drag = paint the drawer selection, Ctrl+drag = erase, Ctrl+wheel = brush size |
| Line tool | L (or toolbar *Line*): drag = fence / wall / row along the path, Shift = straight, R = turn pieces |
| Sculpt tool | U (or toolbar *Sculpt*): drag = raise, Ctrl+drag = lower, Shift+drag = smooth, Ctrl+wheel = brush size; *Flatten* and *Strength* in the row below the toolbar |
| Water tool | K (or toolbar *Water*): drag = paint water, Ctrl+drag = dry up, Ctrl+wheel = brush size; *Kind* (lake or river) in the row below the toolbar |
| Pick several assets | Ctrl+click or Shift+click in the drawer (for Scatter and Line) |
| Select / add to selection | click / Ctrl or Shift+click |
| Box select | drag on empty ground |
| Select all | Ctrl+A |
| Move selection | drag it (snapped); arrow keys nudge one cell |
| Raise / lower selection | PgUp / PgDn (Shift = 5 cm) |
| Placement height | Ctrl+PgUp / Ctrl+PgDn, or the *Height* box |
| Duplicate / Delete | Ctrl+D / Delete (or Backspace) |
| Undo / Redo | Ctrl+Z / Ctrl+Y or Ctrl+Shift+Z |
| Orbit camera | right-drag (touchpad: Alt+left-drag); Q / E turn 45° |
| Pan camera | middle-drag or Shift+right-drag; W A S D; arrows (nothing selected) |
| Zoom | mouse wheel (zooms toward the cursor) |
| Focus selection | F |
| Reset camera | Home |
| Isometric / top-down / perspective | 1 / 2 / 3 (toolbar *Iso* / *Top* / *Persp*) |
| Snap on/off, grid lines on/off | G / H |
| Grid spacing smaller / larger | `[` / `]` |
| Ground / surface placement | T |
| Show / hide drawer | Tab (or the ▾ *Assets* button) |
| Search assets | Ctrl+F |
| New / Open / Save / Save as | Ctrl+N / Ctrl+O / Ctrl+S / Ctrl+Shift+S |
| Help panel | F1 or `?` |

Shortcuts are disabled while you type in a text field. The drawer is resized by dragging its
top edge. Its height, collapsed state and thumbnail size (the *Size* slider) are remembered.
Right-click an asset for *Stamp*, *Favorite*, *Set category*, *Rename*, *Review grouping*, and
*Re-render thumbnail*.

## 5. Adding assets, rescanning, fixing groupings

- **Add packs:** copy them anywhere inside the asset folder (sub-folders are fine), then use
  **Assets ▸ Rescan (incremental)** or *Import / Rescan… ▸ Index / Rescan*. Only new or
  changed files are converted and extracted. Byte-identical duplicate files are detected and
  hidden (*Assets ▸ Show identical duplicate files*).
- **Rebuild everything** re-extracts every file. Blender output is reused when the source
  file and converter are unchanged.
- **Asset IDs are stable** (`<file path without extension>::<object or group key>`). Rescans
  and rebuilds keep them, and saved worlds refer to these IDs, never to drawer order.
- **One file, many assets:** each source file is split into logical assets:
  - vehicles keep their wheels;
  - assemblies stay together;
  - showcase offsets are removed while relative transforms, scale and orientation are kept;
  - cameras, lights, showcase panels and helpers are excluded;
  - `-col` objects stay visible, and `-colonly` objects are hidden;
  - complete scenes are offered as labelled **Prefabs**: the city demo dioramas, the 5 race
    tracks, the 26 Wild-West hex dioramas and the ultimate-pack overview.
- **Wrong grouping?** Select an asset and click *Grouping…* (or Assets ▸ Review file grouping).
  The tree shows every group, its objects and the excluded objects with the reason for each.
  You can:
  - merge or split groups;
  - exclude or include objects;
  - mark a group as prefab or as a single asset;
  - change the grouping mode (automatic / hierarchy / spatial / platforms / whole file);
  - split meshes that were merged by material into separate pieces.

  Then click **Apply and re-index this file**. Corrections are saved in
  `<library>\overrides.json` and reused on every rescan. Category, name, anchor and
  footprint fixes made in the drawer or Properties panel are stored there too.
- **Rules:** default grouping and categorisation rules are in `data/import_rules.json`. A copy
  at `<library>\import_rules.json` overrides it. A rescan re-extracts a file only when the
  file, its review corrections or the rules that apply to it change. Editing the drawer's
  starter set, or another pack's rule, leaves the rest of the library alone.
- **Pack rules:** a source rule (`sources` in `data/import_rules.json`, matched by path) can
  also set, for every file it matches: `"mode": "asset_file"` (the whole file is one asset,
  named after the file; *Whole file is one asset* in *Grouping…*), `category` (wins over the
  keyword rules), `tags` (added), `rename` (pairs of a regular expression and its
  replacement, applied to the names), `scale` (the fish are modelled at about three times
  life size and the ocean animals at about ten, so their rules scale them by 0.3 and 0.15)
  and `forward` (the way the model faces, `+x`, `-x`, `+z` or `-z`, which swimming uses).
- **Leaving files out:** a source rule with `"mode": "ignore"` skips matching files. The roads
  pack's `SOURCE/*.blend` originals are skipped this way because they duplicate its glb
  pieces. A folder containing a `.wbignore` file is skipped too.
- **Names, categories and tags** for assets whose file names say nothing (`Prop_087`,
  `Sign45`) come from `<library>\labels.json`. A vision model wrote them from the thumbnails,
  6,548 assets in all. They sit between the catalog and your own corrections: a rescan keeps
  them, and anything you set in the drawer or Properties panel (`overrides.json`) still wins.
  Search matches both the label and the original name.
- **Road kits** are in `data/road_kits.json` (format 2); a copy at `<library>\road_kits.json`
  replaces it. A kit names one asset per piece and the sides each piece opens to when
  unrotated; the Road tool works out the rotations. Only *straight* is required: a missing
  *end* uses the straight, and a missing corner, T or crossing is refused with a reason.
  A piece may be several `parts` (the highway's straight is four shoulder strips). `curves`
  lists wide bends by their size in tiles, `default_bend` picks the one a kit starts with,
  and `decor` lists street furniture with its spacing, side and offset. Tiles from another
  pack, or of another size, make another kit.
- **Moved the asset folder?** Choose the new location in the Import dialog and click
  *Index / Rescan*. Asset IDs are relative to the asset folder, so saved worlds resolve again.
  When a world refers to assets that are not available, they appear as **red placeholder
  boxes** and their records are kept unchanged on save. *Assets ▸ Missing assets in this
  world…* lists them and offers to relink or rescan.

### Converting `.blend` files by hand (optional)
The app runs the converter itself. To run it manually:
```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup "F:\dev\lowpoly world\Casual Town Pack.blend" --python "F:\dev\lowpoly world\WorldBuilder\tools\blender\wb_convert.py" -- --out "C:\temp\CasualTown.glb" --manifest "C:\temp\CasualTown.manifest.json"
```
The source `.blend` is opened read-only and never saved.

## 6. Exporting a standalone app

The preset **Windows Desktop** is in `export_presets.cfg`. It produces one `.exe` with the
data embedded, and includes the Blender script and the rule files.

1. The Windows x86_64 export templates for **4.7.2** are installed on this PC, in
   `%APPDATA%\Godot\export_templates\4.7.2.stable`. They came from the official
   4.7.2-stable release and match its SHA-512 checksum. On another PC, install them in the
   Godot editor with *Editor ▸ Manage Export Templates ▸ Download and Install*.
2. Export:
   ```powershell
   & "$env:USERPROFILE\OneDrive\Desktop\Godot_v4.7.2-stable_win64_console.exe" --headless --path "F:\dev\lowpoly world\WorldBuilder" --export-release "Windows Desktop" build/LowpolyWorldBuilder.exe
   ```
   (or *Project ▸ Export… ▸ Windows Desktop ▸ Export Project* in the editor).
3. Ship `build\LowpolyWorldBuilder.exe`. The export also writes
   `LowpolyWorldBuilder.console.exe`, an optional wrapper that shows the log in a console
   window. On another PC the app asks for the asset folder and
   Blender on first run, exactly like the project version. You can also copy the
   `_WorldBuilderLibrary` folder along with the packs so no conversion is needed.

The exported app reads the asset folder and library chosen at runtime. Nothing about your
assets is baked into the exe.

## 7. Command-line options (after `--`)

| Option | Meaning |
|---|---|
| `--open <file.world.json>` | open a world at start |
| `--asset-root <dir>` / `--library <dir>` / `--blender <exe>` | override the saved settings for this run |
| `--settings <file.json>` | use another settings file |
| `--wb-selftest [--wb-mode smoke\|pipeline] [--wb-out <dir>]` | run the built-in end-to-end test (see below) |

## 8. Tests

```powershell
$G = "$env:USERPROFILE\OneDrive\Desktop\Godot_v4.7.2-stable_win64_console.exe"
```
- Grid math unit tests (25 checks):
  ```powershell
  & $G --headless --path . -s tests/test_grid_math.gd
  ```
- Road autotiling unit tests (120 checks: rotations, every neighbour pattern, crosswalks,
  traced paths, kit validation, multi-part pieces, wide-curve fitting and planning,
  decoration):
  ```powershell
  & $G --headless --path . -s tests/test_road_kits.gd
  ```
- Scatter and line geometry unit tests (50 checks: spacing, blocked areas, path simplifying,
  fence legs, stretch and whole-piece fitting, posts, spaced items, angles):
  ```powershell
  & $G --headless --path . -s tests/test_layout_math.gd
  ```
- Texture library unit tests (87 checks: map names from Megascans, Poly Haven, AmbientCG
  and game engines, grouping into sets, glTF materials, choosing 1K/2K/4K, real zip and
  folder scans and loads, Megascans names and sizes from their JSON, model packs' own
  textures left out):
  ```powershell
  & $G --headless --path . -s tests/test_textures.gd
  ```
- Water unit tests (69 checks: painting and drying, the world's edge, the bed's depth from
  shore to middle, ponds against big lakes, undo of a stroke, waves within their size and
  calm on land, saving and reopening, a world resized or saved at another size, what floats,
  what sinks and what swims, sea life told by name and tag, which way an animal faces, each
  fish's depth, water too shallow to swim in, pack rules setting the category and the name):
  ```powershell
  & $G --headless --path . -s tests/test_water.gd
  ```
- Terrain unit tests (50 checks: sculpting up, down, smooth and flatten, the strength
  limit, rays onto hills, undo regions, levelling a strip (as under a road), saving and resizing,
  digging and banking a lake on a slope, lakes at their own levels, a river running
  downhill, water levels in undo and in saved worlds, older saves without levels, objects
  resting on slopes):
  ```powershell
  & $G --headless --path . -s tests/test_terrain.gd
  ```
- Road bending unit tests (30 checks: the ground's slope, the height lattice over a tile,
  cutting a model along it with its UVs, area and winding kept, two tiles side by side
  (one turned) bent over a hill meeting with no gap or step, normals and tangents
  following the slope, upright sides staying upright, on level ground only the base
  moving, 10 cm into the ground):
  ```powershell
  & $G --headless --path . -s tests/test_bend.gd
  ```
- The in-app road test needs the indexed Street 12 m kit. It checks live sculpting,
  picking, undo and redo, extending the street and reopening the saved world.
  It measures the distance from each sampled asphalt seam vertex to the neighbouring
  mesh edges in both directions. The limit is 5 mm. Run from WorldBuilder on Windows.
  The temporary folder holds the test settings, four screenshots and the saved world.
  ```powershell
  $out = Join-Path $env:TEMP ("road-sculpt-" + [guid]::NewGuid())
  $previous = $env:APPDATA
  try {
      $env:APPDATA = (New-Item -ItemType Directory -Force "$out\user").FullName
      & $G --fixed-fps 60 --path . --script tests/test_road_sculpt.gd -- --out $out --asset-root (Resolve-Path ..).Path
  } finally {
      $env:APPDATA = $previous
  }
  ```
- Headless indexing (summary per source and category; it converts with Blender and
  rewrites the library, so give it `--lib`):
  ```powershell
  & $G --headless --path . tests/test_index.tscn -- --lib <library dir> [--only "Cars,War_pack_001"] [--force]
  ```
- **In-app acceptance test.** This drives the real UI with synthesized mouse and keyboard
  input (a real drag-and-drop from the drawer) and writes `selftest_report.txt` plus
  screenshots to `--wb-out`:
  ```powershell
  & $G --path . -- --wb-selftest --wb-out C:\temp\st --settings C:\temp\st\settings.json --asset-root "F:/dev/lowpoly world"
  ```
- **Import pipeline test.** Uses an empty library and a folder you choose (copy a few pack
  files into it). It drives the Import dialog: index (Blender + glTF), thumbnails, drag,
  save, rescan, rebuild, move the folder, relink and reload:
  ```powershell
  & $G --path . -- --wb-selftest --wb-mode pipeline --wb-assets C:\temp\packs --library C:\temp\lib --settings C:\temp\s.json --wb-out C:\temp\stp
  ```

## 9. What was verified (2026-12-14)

All of the following ran against **your real asset files**.

**Indexing** of the whole `F:\dev\lowpoly world` folder:
- 76 model files (74 `.blend`, 2 `.glb`) became 75 sources, of which 10 are byte-identical
  duplicates;
- 56 Blender conversions, 65 extracted files, **8,431 assets**, 0 errors;
- the first run took about 18 minutes. A full rebuild that reused the Blender output took
  16 minutes and produced **exactly the same 8,431 asset IDs**;
- categories: Props 5,711 · Weapons 862 · Vehicles 622 · Food 344 · Nature 261 ·
  Buildings 215 · Military 163 · Terrain 117 · Characters 90 · Prefabs 38 · Roads 7 ·
  Uncategorized 1.

**Acceptance test: 136 checks, 0 failures.** The suite ran under four configurations:
- the Godot 4.7.2 project;
- the exported exe (`build\LowpolyWorldBuilder.exe`, exported with 4.7.2);
- the Intel UHD 770 (`--gpu-index 1`);
- the OpenGL Compatibility renderer.

It drags a real asset of each kind:
- building: Casual Town *Building 001*;
- vehicle: *Car 001*, a body with 4 wheels;
- road: Farm *Path Curve A*;
- tree: Casual Town *Tree 001*;
- small prop: *Axe 001*;
- an item extracted from a merged multi-model file: Food pack 3 *23-248-thickbox*.

For each kind it checks that:
- the preview follows the cursor;
- R rotates it before placing;
- release places exactly one instance at the previewed transform;
- the footprint snaps (odd and even sizes, negative coordinates);
- the object sits on the placement height.

It also checks:
- **Cancelling:** dropping over the properties panel cancels, Esc cancels, and a drop
  outside the world is refused.
- **Editing:**
  - click selects the whole object;
  - a move drag snaps and is one undo step;
  - rotate, Ctrl+D, Delete, Ctrl+Z, Ctrl+Y and Ctrl+Shift+Z work;
  - Delete while typing in search does nothing;
  - the stamp tool places one copy per click;
  - surface mode puts a prop on a roof.
- **Assets:**
  - the vehicle keeps all 5 parts with textures bound;
  - showcase offsets are removed (building, vehicle, extracted item);
  - the preview leaves shared materials untouched.
- **Save and reload:**
  - save writes the file and clears the unsaved mark;
  - New, then reload, restores all objects with identical id, asset, position, rotation
    and scale, plus the camera;
  - an unknown asset is kept as a placeholder and its record survives re-saving.
- **Camera:** isometric start, orbit, pan, zoom, top, perspective, focus and reset.
- **Grid:** changing spacing never moves objects.
- **Recovery and references:**
  - a recovery backup is written and loadable;
  - references from a moved folder or a duplicate file resolve.
- **Every toolbar and menu control:** Snap, Grid, spacing, rotation step, height,
  ground/surface, Stamp/Select, all Edit commands, drawer/properties/help toggles, quality,
  duplicates toggle, and the world-settings, renderer, import, review and missing-assets
  dialogs.

It also clicks every drawer control:
- thumbnail details, Favorite and the Favorites list;
- the category list, pack filter, tag search and the search clear button;
- the Size slider and Set category / Automatic;
- the Stamp, Grouping… and Import / Rescan… buttons, and collapse / expand.

**Pipeline test: 35 checks, 0 failures, in the project and in the exported exe.** It used a copy of
`Zone_ (27).blend` and `War_pack_001.glb` in an empty folder and checked:
- the folder is chosen in the dialog and Blender is auto-detected;
- the `.blend` is converted;
- 155 assets are found with scenes and cached thumbnails;
- each asset can be dragged into the world;
- a rescan re-extracts nothing and keeps the IDs;
- a rebuild keeps the IDs and the placed objects;
- in the Review dialog, Merge, Exclude, Include, Mark prefab, Split, Apply and re-index, and
  Reset all work, and the reset restores every original ID;
- after moving the folder and relinking it, the world reloads with real models.

**First launch** with no settings finds `F:\dev\lowpoly world` and its library by itself, so
the drawer shows all 8,431 assets with real thumbnails.

**Your original files** (all 76) have unchanged size and modification time after all runs.

**Roads and labels (later the same day):**
- the Low Poly Roads folder was indexed as 436 sources (440 assets) in 144 s. Its 13 Blender
  originals were left out, and the other 65 files were not re-extracted;
- a rescan after editing the drawer's starter set extracted nothing (0.3 s);
- `tests/test_road_kits.gd`: 80 checks, 0 failures; grid math: 25 checks, 0 failures;
- an in-app road test (mouse drags through the 3D view) passed 40 checks: a straight road
  with two ends; a crossing with crosswalks on all four arms; undo and redo; an erase that
  turns the crossing into a T; a corner; a blocked cell skipped; a 3×2 parking-lot area; one
  drag with three bends (13 tiles, one undo step); a drag that comes back on itself; save,
  New and reopen with identical tiles; and Esc;
- the full acceptance test (136 checks) was not rerun after these changes.

**Builder tools (later the same day):**
- unit tests: road kits 120 checks, layout math 50, grid math 25, all 0 failures;
- the in-app road test (40 checks) passed again after the road tool was rewritten;
- an in-app tools test (mouse drags through the 3D view) passed 95 checks:
  - a new world is 1 km a side;
  - street 24 m and 48 m curves, with undo and redo; a bend too short for 48 m getting a
    tight corner; nothing laid inside a curve; erasing a curve cell re-pieces the rest;
  - decoration: 6 lamps and 2 benches on a 9-tile street, on the sidewalks, in one undo step,
    and going with an erased tile;
  - the dirt kit's 12 m curve and a T-junction; the highway's 192 m curve with four-strip
    straights; a short highway bend and a highway crossing refused with their reasons;
  - the scatter brush: 76 trees in a stroke, 3 m apart, three kinds, random turns and sizes,
    one undo step, few added when painting over, Ctrl-erase and its undo, a road left clear,
    Esc mid-stroke;
  - a street laid over painted trees clears them (undo restores both); a 24 m curve clears
    the 30 trees on its arc and keeps the ones beside it;
  - the line tool: an L-shaped fence with posts at the ends and corner, pieces stretched
    under 5 % and meeting end to end, one undo step; the same with *Whole pieces* (true
    size, end to end); a Shift-straight fence; a row of trees at 5 m;
  - buildings turning to face a street on each side, flush with the curb, R turning from
    there, no turn away from roads or with the option off;
  - save and reopen with every curve recognised;
- the full acceptance test (136 checks) was not rerun after these changes.

**Fab textures (later the same day):**
- unit tests: textures 87 checks, road kits 120, layout math 50, grid math 25, all 0
  failures;
- your FabLibrary folder: 59 texture sets found in about 0.3 s (2K and 4K copies counted
  once; the mannequin textures of an animation pack left out); one set loads in about
  0.3 s;
- an in-app texture test passed 70 checks: the picker (every set, filter, thumbnails, names
  broken between words); Grain and Paint on a building, Strength previewed while dragging
  and committed on release, Tile size, undo and redo of each step and of removing it; the
  texture following a moved object; the selection outline drawn over a texture; two
  buildings at once; a duplicate keeping its texture; None; the ground's texture, strength
  (a whole drag is one undo step), undo back to plain ground and redo; save, New and
  reopen; a missing texture reported and its note cleared by undo; the Texture folders
  dialog and menu entry;
- the full acceptance test (136 checks) was not rerun after these changes.

**Water (the same evening):**
- unit tests: water 46 checks, textures 87, road kits 120, layout math 50, grid math 25,
  all 0 failures;
- an in-app water test passed 51 checks: the Water tool and its options row, painting a
  lake and a river as one undo step each, the bed dug out (the river shallower than the
  lake), a rock placed in the water resting on the bed with a splash, a boat afloat and
  bobbing without its saved height changing, a wake when it moves, placed objects in the
  reflection, drying water under the rock (the rock back on the ground) and undo, a deeper
  bed taking the rock down and undo, the Water panel (wind slider as an undo step, rain
  falling and the sun dimming, undo), a style preset, save, New and reopen (the water and
  the floating boat back), Quality Low without the reflection, a resized world keeping
  the lake in place; screenshots in perspective and isometric views, windy, raining and
  tropical;
- the library: an indexer run by mistake that afternoon had moved 23 packs' converted
  models to new folders without updating `catalog.json`; the 2,867 paths were pointed at
  the new folders (the old catalog is kept as `catalog.json.bak-before-path-fix`), and the
  deleted thumbnails of those packs are redrawn as the drawer shows them;
- the full acceptance test (136 checks) was not rerun after these changes.

**Terrain and water levels (later that evening):**
- unit tests: terrain 50 checks, water 46, textures 87, road kits 120, layout math 50,
  grid math 25, all 0 failures;
- an in-app terrain test passed 56 checks. It covered the Sculpt tool (U, its toolbar
  button, options row and brush ring) and a hill raised as one undo step. The tree and the
  house on the hill rose with it, the house on its lowest corner, and a far tree stayed
  put. The ground was then drawn in pieces and back as one plane after undo. It also
  covered undo and redo, Ctrl lowering and Shift smoothing, and placing and moving
  objects on the slope. A road over the hill was laid level and the ground under it
  levelled, with undo. A lake painted on a hillside kept a flat surface, with the ground
  dug and banked, as one undo step. A river ran down a hill and a river fell over a 10 m
  cliff. A boat floated on the river. Save, New and reopen brought back the hills and the
  water levels. Screenshots covered the hill, the road cut, the lake on the slope, rapids,
  the waterfall from the front and the side, and Quality Low;
- the in-app water test passed again (51 checks), and new screenshots show the waves
  breaking on the shore;
- the full acceptance test (136 checks) was not rerun after these changes.

**Fish and sea animals (later that night):**
- the two packs were unpacked from their zips in `F:\dev\3d anime character creator` (the
  fish pack's Faceted models; its Smooth copies and bundle file left out) and indexed on
  their own with `--only`: 56 assets, 0 errors, the rest of the library untouched (8,927
  assets now);
- unit tests: water 69 checks, terrain 50, textures 87, road kits 120, layout math 50,
  grid math 25, all 0 failures;
- an in-app fish test passed 44 checks. The 56 animals are under *Animals*, after
  *Nature*, and in *City starter*, and search finds them. Each pack says which way its
  animals face, and a lineup of all 56 on land was checked by eye for textures and
  facing. In a lake, a trout placed through the real drag preview went to its swim depth,
  a shark sat wholly under the water, a flounder lower than the trout, a lobster on the
  bed, and neither the lobster, the urchin nor a fish on land swam. The trout swam over
  1 m in 2 s, always under the water and above the bed and head first, while its saved
  place stayed put and its click shape moved with it. Selected, it held still, then swam
  again. *On water: Sinks* sent it to the bed, and undo brought it back. A Scatter stroke
  across the lake and the shore painted 172 sardines, all in the water at their depth,
  those close together sharing one loop. Save, New and reopen brought the fish back
  swimming. Screenshots were taken from above, close up and in the Tropical sea style;
- those screenshots showed fish on the water's surface: the reflection mirrored them.
  Objects wholly under the water are now left out of the reflection (2 of the 44 checks);
- the in-app water test passed again (51 checks);
- the full acceptance test (136 checks) was not rerun after these changes.

**Roads following the ground (the same night):**
- unit tests: bend 30 checks, terrain 50, water 69, textures 87, road kits 120, layout
  math 50, grid math 25, all 0 failures;
- the in-app road test (`tests/test_road_sculpt.gd`) passed 32 checks. A street and a side
  street were laid with lamps and benches, and a hill about 8 m high was sculpted under the
  junction. The tiles rose and bent while the button was held, and the stroke was one undo
  step. All 11 tiles stood on the ground at their middle, every vertex within 1.8 cm of its
  own height above the ground, and the joints met within 0.2 mm. The lamps stayed on the
  pavement, and a click on a bent tile landed on its asphalt. It also covered undo (flat
  again) and redo, a tile raised with PgUp staying rigid and bending again on undo, and a
  smoothing stroke. Extending the bent street left its joints within 1.0 mm. Save and
  reopen brought back the same 10 bent tiles. Screenshots show the road over the hill,
  the junction close up, the iso view and the reopened world;
- while sculpting, frames took about 4 ms longer on average with roads bending (each frame
  gives bending at most 6 ms). A hitch of 70–85 ms every 16–20 frames shows up with
  bending turned off too;
- the in-app water test passed again (51 checks). An older in-app terrain test failed 2 of
  its 56 checks, both expecting a building to rest on its lowest corner: buildings now rest
  on their highest corner, on foundations;
- the full acceptance test (136 checks) was not rerun after these changes.

## 10. Known limitations

- **Labels are a vision model's reading of the thumbnails** (`labels.json`). Most are right,
  but some tiny or ambiguous items got generic names (*Marker Pad*, *Unknown Object*) or a
  guessed category. A pack added later is categorised from its object names until it is
  labelled too. Right-click ▸ *Set category* or *Rename* fixes one or many at once, and the
  fix survives rescans.
- **Modular Road tool (N)** uses kits from the Low Poly Roads pack. The city packs' road surfaces are
  merged into their demo scenes, so they have no kit. The pack's 45° bends (16 m and
  20×28 m), the highway's outer curve (228 m, off the grid), its junctions and the race track
  pieces are not used by the tool and are placed by hand. The highway kit has no tight corners
  or junctions, so its bends need 192 m of straight road on each side (a world of at least
  about 500 m). Use Avenue (C) to connect different kits. A new road clears nature
  (trees, bushes, plants) but leaves props such as benches or signs where they are.
- **Buildings face the street** assumes a building's front is its model's +Z side, which is
  true of the city packs' buildings. One modelled the other way round faces away; R fixes it.
- **Line tool:** with *Stretch to fit* a short leg can stretch its pieces a lot (a leg of
  1.4 pieces gets one piece 40 % longer); *Whole pieces* avoids that by moving the corner.
  Curvy freehand drags become short straight legs.
- **Textures** are laid over a whole object: the builder cannot tell walls from windows, so
  *Paint* at full strength covers windows and doors too. *Grain*, or a lower *Strength*,
  keeps the model's own detail. Objects use a set's colour and roughness maps; the ground
  also uses its normal map; ambient occlusion, height and displacement maps are not used.
  Textures load at up to 1024 px. Only image files are read: Unreal materials (`.uasset`,
  such as the *Water Materials* pack) and Unity packages and shader graphs (such as *Free
  Pack - Water Shader URP*) cannot be used.
- **Water:** water does not flow by itself. A river's surface follows the ground under the
  brush, so a river painted uphill climbs the hill. A lake keeps the level where its first
  stroke starts. Reflections show the sky and placed objects, not the ground, hills or other
  water; *Quality: Low* turns them off. Ripples from splashes and wakes are simulated in
  about 128 m around the middle of the view. *Automatic* on water guesses boats and sea life
  from names and tags; *On water* in the Properties panel corrects any asset.
- **Fish** swim loops around where they were placed: they do not avoid each other, rocks or
  boats, and do not flee. Neither pack has animations (the ocean animals are rigged but come
  with no motion), so they glide without moving their fins or tails. The *Ocean Animals*
  folder came with no licence file, so check its terms before you ship a game with it; the
  fish pack's `LICENSE.txt` allows use in games but not reselling the models or using them
  to train AI.
- **Ground:** the height map has a point about every 2 m (in a 1000 m world), so a cliff is
  at least that wide and there are no overhangs or caves. Road tiles bend over the ground in
  1 m steps, so on a steep, sharply curved hill a road can sit up to about 2 cm off the
  ground between those steps. Its base reaches 10 cm into the ground and its asphalt is
  20 cm thick, so neither a gap under it nor the ground through it shows. Only roads bend:
  buildings and terrain pieces stay rigid. Foundations support buildings on slopes. A road tile from another
  pack that is not one model of triangles stays rigid too.
- **Source scale differs between packs.** For example, the Food pack 3 counters are about
  15 m long, much larger than the city packs. The builder keeps true source sizes. Use the
  Scale field deliberately if you want them to match.
- **Very heavy assets:** the Food pack 3 deli counter has 1.2M triangles, and `Asset pack.blend`
  is one 3.3M-vertex merged scene (offered as a single prefab). They work, but are slow on
  integrated GPUs. Use *View ▸ Quality: Low* there.
- **Thumbnails** are rendered when a drawer cell first becomes visible and are then cached
  on disk. The first scroll through a new library shows grey placeholders for a moment.
- **Blender is required for `.blend` sources.** Your files need Blender 5.2 or newer.
  `.glb`/`.gltf` sources work without Blender.
- **Undo history** is per session and is not saved with the world.
- **Testing:** the end-to-end tests drive the real UI with synthesized input (real drag
  detection, drop targets and cursor warping), not a human hand.

## 11. Project layout

```
WorldBuilder/
  Launch World Builder.cmd   launcher
  project.godot, export_presets.cfg
  scenes/main.tscn           the app
  scripts/core/              settings, utilities
  scripts/catalog/           scanner, Blender bridge, scene model, grouper, island splitter,
                             extractor, mesh merger, catalog, indexer, asset cache, thumbnailer,
                             texture library
  scripts/world/             grid math, grid view, camera rig, placed object, world, placement,
                             selection, history (undo), world I/O, road kits, road tool,
                             scatter brush, line tool, layout math, surface finish (textures),
                             water map, water view, water shaders, water tool,
                             terrain map (heights), sculpt tool, mesh bender and
                             bend keeper (road tiles bent over the ground)
  scripts/app/               main window, world editor
  scripts/ui/                theme, toolbar, tool options row, drawer, asset grid/preview,
                             properties, texture picker, status bar,
                             help, import / review / misc dialogs
  tools/blender/wb_convert.py   Blender batch converter
  data/import_rules.json     grouping and category rules, drawer starter set
  data/road_kits.json        Road tool kits
  tests/                     unit, indexing and in-app end-to-end tests
  docs/IMPLEMENTATION_CHECKLIST.md
<asset folder>/_WorldBuilderLibrary/   (generated, safe to delete; it is rebuilt)
  catalog.json, overrides.json, labels.json, hashes.json
  converted/   .blend -> .glb conversions + manifests + logs
  assets/<file>/g<generation>/*.scn, assets/<file>/tex/*.png, review.json
  thumbs/<file>/*.png
```
