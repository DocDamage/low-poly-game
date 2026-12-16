# New Avalon Expeditions

Start in **Story** or **Citizen** on the expanded New Avalon map. Open **P → Expeditions** or use D-pad Up in Story and View in Citizen. You can enter a cave directly or swim from shore at any time in outdoor Walk. The original Ironworks Roof Run and East Ridge Ascent still have their own controls.

## Your first trip

1. Choose **Travel to New Haven Green**. Look for the wet postbag outside the bandstand. Press **E** or **D-pad right** to open it.
2. Open **Expeditions** again. Follow **Dead Letters** to keep its waypoints or use its travel button to reach the next shore or entrance. Keeping the mission pinned leaves your current campaign lead intact.
3. At Lake Wintergreen, swim to the buoy. Hold **C**, **RB / R1** in Story or **L3** in Citizen to follow the cable down. The amber ring marks a salvage target. Use **E** or **D-pad right** within 3.6 metres of it, then rise with **Space**, **A / Cross** in Story or **X / Square** in Citizen. Refill your oxygen at the surface.
4. Travel to West Rock. Walk into the mouth of the cave and interact. Use **G** or **LB** to face the next leg toward Bell Pit. In a chamber, approach its central survey mark or evidence prop to investigate.
5. Any time you lose the trail, reopen **Expeditions**. The field record keeps what you found. The Cave survey can point you to a specific chamber or the nearest exit.

### Controls in the field

For Story, see the [Story controller layout](NEW_AVALON.md#story-controller). The following controller column covers Citizen.

| Action | Keyboard and mouse | Xbox layout |
| --- | --- | --- |
| Travel app | P | View |
| Move and look | WASD and mouse | Left and right sticks |
| Run or fast swim | Shift | A |
| Climb or vault outdoors | Hold Space toward obstacle | Hold X toward obstacle |
| Inspect, enter, attach to line | E | D-pad right |
| Dive | Hold C | Hold left stick click |
| Rise to the surface | Hold Space | Hold X |
| Face the next underground passage | G | LB |
| Grip rock | Hold Space and move forward | Hold X and steer forward |
| Move on a rope | W or S | Stick forward or back |
| Leave the cave for the original entrance | Esc | Start or B |

At the foot or head of a fixed line, face the anchor and interact once. Moving forward carries you away from the side where you started. Pull back to reverse. Release movement to brake. On natural rock, keep the grip button held to move, release to hang and use sideways input to traverse. Reaching a gate and interacting at its compass takes you to that gate’s surface location.

The cave network contains 19 chambers, 23 passages, eight fixed lines, five climbing faces and three bridges. There are 8,322 metres of measured passage, excluding the rooms. Chalk Falls is 109 metres below the West Rock entrance. The underground network is a separate first-person environment shared by West Rock, East Rock and Old Quarry.

### Diving

Open water follows the map’s water mask, shore depth, bridges and docks. Wade into the shallows to start swimming. Switch view with V or R3. The underwater display gives current depth, available depth and oxygen. Hard swimming uses more air. At low air the controller pulses and the HUD warns you. Empty air triggers automatic ascent and a short surface recovery. This is a game mechanic.

| Dive | Site | What to look for |
| --- | --- | --- |
| The Brass Postmark | Lake Wintergreen | Follow the line to the survey mark below the buoy. |
| Three Red Floats | West River | Read the flow at three successive depths. |
| The Torn Coupling | East Shore | Inspect both ends of the submerged 1928 rail mail car. |
| A Negative in Silver | Lake Sterling | Look for a sealed photograph near the bottom. |

The sites have approximately 26–38 metres of water. Offshore areas can exceed 50 metres. Salvage jobs also work before you open the postbag. Finished jobs pay once and count toward the case. Use **Dive log** to check progress. End a shift, train run or tracked sport before using expedition quick travel.

## Neighborhoods

The city spans 5.68 × 5.68 km, about 32.26 km². There are 1,304 structures, 29 district centers and 379 avenue routes. The original building IDs and positions are retained. New housing includes 509 homes and apartment buildings. Another 160 sites serve commercial and industrial uses.

The new districts take inspiration from New Haven. The street locations, economic values, characters, flooding and traversable cave systems are fictional. Property values and rents start at different levels and the existing monthly economy changes them over time.

| Area | Places to explore |
| --- | --- |
| Green and market blocks | New Haven Green’s nine-square street pattern, cherry trees at Wooster Square, coal-fired apizza and the clock plinths |
| Estate neighborhoods | Prospect Hill and East Rock Heights, with large setbacks and higher rents |
| Residential streets | Beaver Hills, Whitneyville and Dwight |
| Arts and shopping | Westville studios, Dixwell record stores and Grand Avenue |
| Working waterfront | Long Wharf, Mill River, The Hill and Quinnipiac Meadows |

Choose **Neighborhoods** for a quick trip, or explore on foot, by parkour or by car. The new map includes the West, Mill and Quinnipiac river corridors, ponds, Lake Wintergreen and additional reservoir water. The original harbor and Lake Sterling remain.

## B-Sides

Follow the pink tags. The B-Sides phone page lists active clues, directions and discovered souvenirs. Thirteen secret missions include a hot apizza run, a cable television puzzle, an analog portrait, a neighborhood mural project, a dial-up challenge and a stunt that has to land inside the camera frame. Find twelve more individual jokes and keepsakes. Completing all twenty-five opens one last event on New Haven Green. Some clues depend on the time of day or require a trip underground or underwater.

## Story and saves

Dead Letters follows a railway postbag, a missing mail car and sixty promises of shelter. It connects the four salvage jobs with Bell Pit, the Pump Room, Deep Station and the Echo Vault. At Wooster Square, decide whether to release the evidence publicly or deliver it to the families. The choice affects an ally, the civic campaign or the waterfront kitchen, and changes later dialogue. The new investigation is optional and does not change the original order of the eight chapters.

Story saves preserve the cave passage, distance, rope state or dive depth and oxygen. The field log and B-Sides rewards live in the world save. In Citizen, use a manual world save to keep progress. Existing chapter restarts can roll back subsequent discoveries.

The upgrade recognizes an unaltered 4 × 4 km revision 3 layout, including Story-built lots. It preserves the player, vehicle positions and story data. Edited layouts are left alone. For an edited world, back up the existing save and open the new example separately. The previous edition cannot safely load an upgraded map. Keep backups of both Story saves before installing or reverting.

## Development checks

- Run `python tools/check_story.py` with Godot 4.7.2 on PATH or set GODOT_EXE. This uses a temporary project with the actual water field, expedition assets, traversal controllers and case scripts. The checks include both endings, all routes in both directions, the secret collection and old activities.
- Run `python tools/avalon_layout.py` for lot overlaps. Run `python tools/new_avalon.py` with Pillow to regenerate the example and run the extended shoreline and connectivity checks. Regeneration replaces the example map.
- Run `python tools/expedition_atlas.py` with Pillow to regenerate the standalone atlas. An alternate map and output filename may be passed as arguments.
- Run `blender -b --factory-startup --python-exit-code 1 --python tools/blender/expedition/build.py` from the source project to rebuild all seven original GLBs. Add `-- --studio OUTPUT_DIRECTORY` for editable Blender scenes and a proof render. These models use flat material colors.
- The map is packaged under `build/Examples`. A Windows export uses the corresponding Examples folder beside the EXE. Re-export after making source changes.

### New Haven references

[Neighborhoods and community, Yale Office of New Haven Affairs](https://onha.yale.edu/vibrant-downtown/living-in-new-haven/neighborhoods-community) · [New Haven historic districts](https://www.newhavenct.gov/government/boards-commissions/boards-commissions-listed/historic-district-commission) · [West Rock Ridge State Park](https://ctparks.com/parks/west-rock-ridge-state-park) · [National Park Service record of the nine squares](https://npgallery.nps.gov/GetAsset/c57355da-8cf0-41bb-8625-5f28dd70af6b)
