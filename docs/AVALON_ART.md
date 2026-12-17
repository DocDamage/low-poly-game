# New Avalon artwork

The local Blender projects are under `tools/blender`. One unit is one metre. Blender +Y points north and becomes Godot −Z. The game uses the matching GLBs in `data`. Keep the working files and paid asset packs local.

| Blender project | Content | Blender build script |
| --- | --- | --- |
| Locations/Wildlife.blend | Wildlife rigs, bird stations, habitat collections and Blender motion curves | wildlife.py with wild_habitats.py |
| Locations/Kickturn.blend and KickturnBoard.blend | Skatepark, custom board, surface samples, rails and 16 flip clips | kickturn.py with deck_actions.py |
| Locations/Dizzy.blend | Midway, rides, paths, shops, stage and mascot heads | dizzy.py with midway.py |
| Locations/Billa.blend | Southern resort, overwater suites, wellness and kayak course | billa.py |
| Locations/Quad.blend | University, court, golf course and street approaches | quad.py |
| Motors/AvalonMotors.blend | 66 road bodies, five wheel meshes and bicycle cranks | avalon_motors.py |
| Locations/AvalonLocations.blend | Six northern sites, heritage buildings, interior kits, river meadow, vintage vehicles, props, sports, exhibits and 36 playable aircraft and watercraft | avalon_locations.py |
| Locations/FilmSets.blend | Hotel, street, coupe, causeway and moving shot pieces | cinema_sets.py |
| Locations/Survey.blend | Cave rooms and passages | cinema_sets.py with `-- --survey` |
| Locations/Avenues.blend | Stock New Avalon roads, sidewalks and markings | avenue_art.py |

Run Blender from the project directory with `blender --background --factory-startup --python-exit-code 1 --python tools/blender/avalon_locations.py` or substitute a script from the table. Then run Godot with `--headless --import`. Regenerating replaces the working file and exported GLB. Save manual edits separately first. The vehicle and location scripts export at each model's local origin before arranging the Blender preview. Preserve the pivots and mesh names when exporting manual edits. The motor builder also writes wheel positions, top speeds, paint and vehicle types to `scripts/world/fleet_specs.gd`.

The cast builder uses cast_studio.py and avalon_tailor.py for modular parts. The location builder uses collapse_parts.py for concrete, exposed beams and rubble. The motor builder loads heron_land.py through `fleet_studio.py` and `additional_motors.py`. The location builder loads `flight_marina.py` and heron_station.py for the additional rental models. Keep the rental mesh names aligned with `scripts/leisure/rental_fleet.gd`. Run `tests/test_motors.gd` with a graphical Godot build to render the fleet sheets into `build`.

The film and cave sources preserve the original shot and survey coordinates as compressed face data. Blender welds shared vertices, assigns corner paint and separates animated parts. The cave route, labels and blocking points are in `cave_chart.gd` and `cave_anchors.gd`. Keep those coordinates aligned with any changes to the cave meshes.

## Level edits

Story and Citizen share the road model. The stock road check covers the control points, junction tiles, world span, water level and water mask. Custom terrain or changed roads use the editor's live mesh so the route graph, ground contact, map and minimap follow the edit. The city remains editable. Terrain and water surfaces, editor previews, screen effects, traffic movement, gameplay markers and some interior and street layouts still use runtime systems.

To refresh the fixed roads for a new flat stock layout, run Godot with a clean test user directory and `--script tools/blender/avenue_source.gd -- --survey-roads`. This loads the Citizen world and writes the road survey to `build`. Check the route count and source level before running `avenue_art.py`. The script updates the GLB and its signature. Preserve the import settings that disable position compression and automatic mesh simplification across the kilometre-scale network.

Run `tests/test_avalon_roads.gd` to check the imported geometry and connectivity. Run `tests/test_atlas.gd -- --story-test` with isolated user data to check map edits and reloads. The vehicle, controller and activity tests are listed in [New Avalon](NEW_AVALON.md).

## Wildlife assets

Run `blender -b --factory-startup --python-exit-code 1 -P tools/blender/wildlife.py` and then `godot --headless --import`. Back up hand edits first. `Wildlife.glb` contains a mesh library with articulated animal hierarchies. `Wildlife.json` carries fixed Blender placements, exhibit bounds and sampled channels for 11 motion profiles. The runtime applies those channels to species-specific joints and uses instancing for repeated scenery. The local `Locations/Wildlife.blend` also contains linked habitat layouts for inspection. Edit the build scripts to make reproducible placement changes.

## Additional Themed Asset Packs

Forty-one standalone themed low-poly packs live in categorized subfolders under `tools/blender/` (including packs built with `avalon_world_kit.py`, `avalon_interior_kit.py`, `avalon1928_kit.py`, and `park_kit.py`), covering sports, police & crime, marina, music industry, disasters, city life, Boston Aquarium, The Meadows Music Theatre, Gillette Stadium, NASA Space Center w/ working animated SLS rocket, Area 51 w/ working `-18m` bunker elevator, Maximum-Security Island Prison, Secret Arctic Research Station, Desert Ghost Town, Floating Shantytown, Monster Truck Arena, Robot Battle Arena, Underground Shopping District (`UndergroundShoppingDistrict/`), Renaissance Castle Hotel (`RenaissanceCastleHotel/`), Horizon Observatory (`HorizonObservatory/`), Colossus Quarry (`ColossusQuarry/`), Offshore Oil Platform (`OilPlatform/`), Aircraft Graveyard (`AircraftGraveyard/`), The Lost Mall (`LostMall/`), The Forgotten Underground (`ForgottenUnderground/`), The Reclamation District (`ReclamationDistrict/`), Emberfall Island (`EmberfallIsland/`), 1928 New Avalon kit, Football League kits/mascots, Police Force tactical fleet, The Wanderer Spaceship demo, Alien Isolation Tanks demo, Mega Waterpark demo (`water.gdshader` aligned to `WaterShaders.WATER`), Unhinged Candy Factory demo (`goo.gdshader` & `belt.gdshader`), and the Luxury Private Island, Interactive Science Museum, International Exposition, Medieval Kingdom, Indoor Snow Mountain, Avalon Television Studios and Museum of Impossible Things, which share `story_kit.py`, `story_props.py` and the `StoryAttractions` demo. See the complete script, export, shader, animation, and prop reference in [WorldBuilder Themed Blender Asset Packs](BLENDER_PACKS.md).
