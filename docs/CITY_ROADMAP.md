# City builder guide

Double-click [Launch Harbor.cmd](../Launch%20Harbor.cmd) to open the editable 1,217-object example. Use **File → Save As** to keep your changes in a separate world. The launcher expects the indexed model library in the parent asset folder. Keep it there when moving the project. The previous executable is in `build/Previous`.

[Daylight view](../build/Examples/Harbor.png) · [Night view](../build/Examples/Night.png)

## Market Square

[Launch Market Square](../Launch%20Market%20Square.cmd) opens a generated town. [Daylight](../build/Examples/MarketSquare.png) and [service view](../build/Examples/MarketSquare-services.png) show the two main workflows. Save As keeps the example intact. Use **Camera → Play tour** to see both bookmarks.

### Build and revise

- Open **District (J) → Generate city** in a clear area centered on the camera. Pick Metropolitan, Garden town, Coastal or Farm country. The target population controls the size of the grid. Housing capacity varies by seed and usable land. Terrain and water stay in place. A coastal theme uses beach buildings, so start by the water to get docks. One undo removes a generated city.
- **Main Street** fits Commercial and Downtown frontages together on 12 m tiles. Commercial blocks share a sidewalk and have parallel parking. Turn the option off for individual parking forecourts. On curves, gaps allow for turning and obstacles.
- In **Select**, keep **Whole lots** on to move, duplicate, rotate or delete a house with its details. Turn it off to edit individual items. Select lots, switch to **District**, choose new settings and use **Rebuild selection** to replace the lots that fit. Density controls placement on new streets. Rebuilding retains explicit city service assignments. Locked or hidden pieces prevent rebuilding that lot.
- In **Avenue (C)** set the desired options, then double-click the roadway to apply them along the path. The tool checks for buildings in the way. Ctrl-click a handle to remove a control point. On a two-point path this removes the road. Roundabouts use their own two-handle layout. Modular road tiles still use **Road (N)**.
- The drawer starts with **City starter**. Choose **All assets** and filter by pack for farming, military and racing content. Track environments are prefabs. The numbered city models have descriptive names in `data/building_names.json`. Searching the original name still works. Manual overrides take priority.

### Follow the city

**Play** sends a sample of residents between connected homes and jobs. The morning and evening peaks shorten their stops. A transit facility can send a bus to housing. Industrial buildings can send deliveries to businesses. Disconnected or empty worlds can still show ambient traffic. These trips illustrate activity. Monthly employment and production are estimates.

**City → Manage city** starts accounting. Homes need road access, power, water and waste service to sustain population. Select a structure and use **Land use → Assign to selection** to supply a missing service. In the City tab choose a service or land value from the map menu. Green indicates high coverage or value. Red with a minus indicates no coverage. The forecast excludes new construction, which is charged at month end. Connected industry supplies shops and imports cost money. Use **Advance a month** to test a policy while playback is paused. Creative mode suspends the budget.

## Try a new neighborhood

1. Choose **Avenue (C)**. Drag a route, then move its turquoise controls to reshape it. Shift-drag draws a straight branch. Ctrl-click removes a control. Drag outward from the center to size a roundabout. Start and end on tile centers to connect road kits. Use **Road (N)** for modular tiles.
2. Choose **District (J)**. Drag along the road centerline for both frontages or inside a block for inward placement. Adjust the preset, density, setback, variety and greenery, then randomize for a different layout. Occupied lots stay clear. Undo removes a whole placement in one step.
3. Use **Select (V)** to adjust individual buildings or props. Open **Hierarchy** to lock or hide groups. **M** toggles the minimap. Click it to move the camera. **Tab** toggles assets, **F11** toggles focus mode and **F1** toggles help. Rebind tools under **View → Tool shortcuts**.
4. Choose **Play** to start traffic and ambient life. **Camera** offers lighting, weather, seasons and lens effects. Save two views to play a tour. Use WASD to walk or drive and Esc to return to editing.
5. Use **File → Save 4K photo** for a clean image. **Export city as GLB** produces static geometry with terrain colors and simplified road and water surfaces. Keep the world file for editing, simulation, lighting and shader effects.

## Landscapes and assets

**Land (I)** generates an island or continent from a seed. Generation replaces the current terrain and water and supports undo. Paint ground cover, hold Ctrl to erase, or choose a forest or downhill river and click a starting point.

Open **Filters** in the asset drawer to find similar models and enable scale normalization for new placements. Styles and scale use names and tags. Floors assume 3.2 m per story. Thumbnail colors drive similarity. Check the orientation and scale of unfamiliar packs.

Use **Organize** to create collections, pin a model to a slot, vary colors, replace matching unlocked objects or save a selected group as a prefab. Alt+1 through Alt+9 recall slots. Right-click a slot to clear it. Placed prefab parts remain individually editable.

## Optional city management

Creative mode is the default. Enable **City → Manage city** to start a budget. Existing buildings form the baseline. Select buildings and use **Assign to selection** to supply jobs or services. Connect utilities to roads. Adjust taxes and funding, then **Advance a month** or let Play run for 15 seconds. Month-end bills include new construction. Debt reduces service capacity.

The model estimates population, job access, commuting and services across the city. Visible cars use road routes and signals. People and vehicles are representative activity. Walking and driving are exploration modes with simplified movement.

## Verification

Godot 4.7.2 on Windows passed 129 city integration checks, 136 packaged editor checks, 32 road and sculpt checks and 431 unit checks. The repeated-prop benchmark in `tests/test_city.gd` reduced draw calls from 1,218 to 198 for a scene containing 1,024 repeated props. Results depend on the number of shared meshes and the view. The Harbor generator in `tests/test_harbor.gd` also checks traffic, shipping and night lighting.

## Implemented features

- Neighborhoods on both street sides and within blocks, six presets (suburbs, downtown, commerce, industry, coast, rural), density, variety, setback, greenery, randomization, individually editable decorations and buildings.
- Editable spline roads, diagonal junctions, roundabouts, grade smoothing, automatic bridges, tunnels, ramps, kit transitions, configurable sidewalks, medians, bike lanes and parking.
- Play/pause, routed traffic, signals, sidewalk walkers, boat routes, birds, wind animation, illuminated windows and streetlights.
- Compact toolbar and contextual controls, resizing and collapse, minimap, hierarchy hide/lock, shortcut editor, fullscreen focus, fading grid.
- Visual similarity, dimension, floor, color and architectural style filters, automatic scale normalization, collections, hotbars, replace all, color variants, reusable selection prefabs.
- Seeded islands and continents, grass/sand/rock/dirt/snow brushes, beaches, downhill rivers, foundations, climate-sensitive forests, seasons, dynamic weather, day/night.
- Golden hour, sunset, night, overcast, ambient occlusion, soft shadows, fog, tilt shift, depth of field, walking and driving, bookmarks and camera tours, high-resolution PNG and world GLB export.
- Optional management simulation with residents, housing, employment, taxes, costs, budgets, power/water/waste, schools, hospitals, public transport, congestion, commuting and happiness.
- Spatial chunks, MultiMesh batching and distance detail levels with performance measurements.
