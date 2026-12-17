# New Avalon

A low-poly city game and world editor built with Godot 4.7.2 and Blender. Play the eight-chapter investigation in **[Story](Launch%20Story.cmd)** or explore freely in **[Citizen](Launch%20New%20Avalon.cmd)**. Both modes use the same city layout and activities. A fresh checkout requires local assets. See [Source checkout](#source-checkout).

[Player guide](docs/NEW_AVALON.md) · [Controller layout](docs/NEW_AVALON.md#story-controller) · [World Builder manual](docs/WORLD_BUILDER.md) · [Blender artwork](docs/AVALON_ART.md) · [Themed Blender packs](docs/BLENDER_PACKS.md)

## Find a venue

Open the map with **Tab** or **View / Touchpad**. Choose **Leisure**, select the place name and follow GPS to its entrance. Use **E** or your controller’s interact button on foot. Entries marked **Quick travel** and **Phone → Field trips** skip the journey. All destinations use the city clock.

| Destination | What to do |
| --- | --- |
| [Dizzy World](docs/NEW_AVALON.md#dizzy-world) | Ride all 16 attractions, collect passport stamps, meet mascots and watch street shows. Use R / Y for the park guide. |
| [Kickturn Skatepark](docs/NEW_AVALON.md#kickturn-skatepark) | Drop into the cashew pool, ride the halfpipe or build a custom board at Deck Lab. |
| Four Surcharges at Billa Billa | Follow the southern shore to the resort for kayaking, spa sessions and overnight stays. |
| Fail University | Visit lectures, labs and the library. The original Quad entrance also offers a campus shortcut. |
| Harbor Park | Play 1v1, 2v2, 3v3 or HORSE. |
| Nine Bells | Start at the clubhouse and first tee. Nine- and eighteen-hole rounds load one hole at a time. |

## Wildlife and birdwatching

Open **Phone → Field trips** on foot or use **Map → Leisure**. Each wildlife shortcut drops you on a city path in Story or Citizen.

| Destination | What to look for |
| --- | --- |
| Emerald Basin Jungle | Explore 980 × 600 metres of rainforest, riverbanks and trails. Look for howler monkeys, jaguars, tapirs, caimans, macaws and toucans. |
| Canopy City Zoo | Search GPS for a species, approach its green sign and use **Interact** to start a keeper feeding. Visit all 30 exhibits. |
| Stillwater Sanctuary | Watch elephants, tigers, red pandas and okapis roam in a protected area. Keep your distance and log sightings. |
| Juniper Bird Garden | Refill the seed tray. Follow birds between the power lines, ground, feeder and nest. |
| Tern Point Seabird Watch | Watch gulls, pelicans, terns, puffins and cormorants fly, fish and roost on the southern coast. |

Wild birds move throughout New Avalon. Look for flocks between trees and rooftops, canopy birds in the forest and fishing flights offshore. The map pins mark good observation sites. Birds can be away when you arrive.

The wildlife library includes 28 land and semiaquatic animal designs and 16 bird types. **Field notes** on the Field trips page records the latest observed activity, place and time per species. See the [wildlife guide](docs/NEW_AVALON.md#wildlife-and-birdwatching) for controls and tests.

## Skate from anywhere on foot

On dry ground outdoors, press **.** (period) or choose **Phone → Skate from here**. Steer and push with WASD or the left stick. Hold and release **Space / A / Cross** to ollie. Open the trick book with **C / R3** or the park drop points with **Tab / View**. **Esc / Menu** puts the board away where you stop.

Double-tap **E / X / Square** in the air while holding a direction for these advanced flips.

| Up | Up-left | Up-right | Down-left | Down-right |
| --- | --- | --- | --- | --- |
| Double impossible | 360 hardflip | 360 inward heel | Tre flip | Laser flip |

Grind lines and coping are authored at Kickturn. Street skating uses the city’s roads, terrain and obstacle collisions. The minimap follows your board.

## Project layout

- `scripts/quad/sites.gd` defines venue locations, gates and surfaces. `districts.gd` streams the exteriors. `outing.gd` handles activity controls and the shared clock.
- `scripts/quad/` groups gameplay under `campus/`, `community/`, `parks/`, `skating/`, `sports/` and `wildlife/`. Map and GPS code lives in `scripts/navigation/`.
- `tools/blender/` contains the Blender build scripts (including 42 themed packs and standalone demos documented in [Blender packs](docs/BLENDER_PACKS.md)). Exported scenery and animation data live in `data/locations/`.
- `tests/test_districts.gd` covers the city entrances, GPS pins, live rides and street skating. Run `godot --path . --script tests/test_districts.gd` with the local game assets. Append `-- --story-test` to exercise Story mode. Use a separate Godot user profile for integration tests.

## New Avalon Expeditions

Use **P → Expeditions** in Story or Citizen to explore 14 new districts, the connected cave network and four dive sites. Visit the bandstand on New Haven Green to begin **Dead Letters**. Look for pink tags to discover **B-Sides**. [Field guide and controls](docs/EXPEDITIONS.md)

## Source checkout

This repository contains the Godot 4.7.2 project code, editor, story, tests, build scripts and six example map layouts. It also contains the resources the game loads, so a fresh clone opens and compiles in Godot without any extra files:

- `scenes/`: meshes, textures and sign artwork imported from `tools/blender/StreetSource`, plus public-domain collection images.
- `data/`: the exported scenery, vehicles, cast and story audio for New Avalon and its venues.
- `CityAudio/`, `CityAudio_B/` and `CityAudio_C/`: CC0 and public-domain sound effects. Credits are in each folder's `Sources.txt`.
- `Music/`: *Morning to Midnight*, made with CC BY 3.0 piano samples. Credits are in `Music/Music_Credits.txt`.
- `CityRadioPack/`: the original City Radio stations, catalogs and helper script.

Every tracked file is under 50 MB, so the repository needs no Git LFS. A few things still stay local:

- The Blender working files and the `.glb` bundles under `tools/blender/`. The Python scripts next to them rebuild both. Some are larger than GitHub allows.
- The cinema and reading room resources in `build/Movies/` and `build/Collections/`, and the preview images linked in the local guide.
- The optional full-length opening song, which unlocks the full 105-shot film. Windows can regenerate the in-world bulletins with `tools/story_radio.ps1` and ffmpeg. The [opening](docs/OPENING.md) includes a short instrumental cut and separate slots for recorded actors.
- The third-party asset packs World Builder indexes. Keep them outside the repository, set the asset folder in World Builder and run **Index / Rescan** to rebuild the local library. The paths in the World Builder manual are examples from the development machine.

Open `project.godot` in Godot and let it import the resources. On Windows, set `GODOT_EXE` to the Godot executable and run **Launch Story.cmd**. See the [New Avalon guide](docs/NEW_AVALON.md) for controls and tests.

Without local packs, run `python tools/avalon_layout.py` with Python 3.10 or later for street layout checks. Run `python tools/check_story.py` with Godot 4.7.2 installed for story, opening, activity, street and snow checks.
