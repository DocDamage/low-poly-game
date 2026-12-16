# New Avalon

Run **Launch New Avalon.cmd** for Citizen or **Launch Story.cmd** to start or resume the story. Both launch the Godot project. The separate Windows export does not automatically pick up project edits.

New Avalon now spans 5.68 × 5.68 km. Use **P → Expeditions** to visit [the new neighborhoods, cave network, dive sites and B-Sides](EXPEDITIONS.md). Its harbor comes from Pier District. The other districts combine the project's city kits with landmarks from World Exhibition. Use Save to keep your own copy. For a different starting appearance, use Phone → Profile & cars, then choose Story from Modes. Story and Citizen share the current world.

## First morning

You start at 07:00 with $1,800. Rent is $175 every seven days. The first payment is due on day 8. A normal day lasts 30 minutes and a year lasts 84 days. The clock runs while you browse your phone. Pause from the top bar when you need time.

- Press **P** or the controller View button to use the phone. Press Esc to close it.
- Choose **Apartment → Step outside** to start walking. Use WASD and V to switch camera. Press B near a bench to rest for half an hour.
- Open **Jobs**. Apply, accept an offer, then start work between 07:00 and 21:00. Completing three shifts raises the next shift's pay. Some jobs need you to travel to a site and reopen Jobs.
- For a delivery, stop at the marked road access point to pick up cargo. Drive to the second marker and stop to unload it. Esc cancels the route and returns undelivered cargo.
- For fishing, face the water and press R to cast. Follow the fishing prompts, then open Jobs to sell the catch. Fish sold to Eddie become actual inventory at the harbor restaurant.
- For restaurant work, visit the sushi restaurant through Jobs, then open Jobs again to start. Stay for three customer orders. Lunch and dinner are the busiest times.
- For fuel, use **Garage** to route to a gas station. Reopen Garage within 25 metres of the station to pay.
- To furnish a home, stand inside and face an open spot. **Decorate** places a piece 1.2 metres ahead. The last item can be returned.
- Use **Neighbors** to talk or help out. Trust changes once a day per person. Two positive interactions make a friend. Use Election to see your progress.
- **Businesses** lets you buy shops, set prices, hire, order fish and link two owned restaurants. Each branch keeps its own stock and balance sheet.
- **Story** shows the current lead. Choose **Replay opening** to see the [full or short film](OPENING.md) again. Esc skips it and keeps the photograph.
- On foot, press **T** or **D-pad left** when you see a [street prompt](STREET_LIFE.md#meeting-neighbors-in-new-avalon). Help a stranded driver, talk to someone passing by or listen while two residents sort out a disagreement. Walking away keeps your lead intact.
- In winter, snow builds up in wet weather and melts as the roads dry. Yellow avenue markings show through the slush. Traffic and the player leave paired tire marks near the camera. They fade over 24 seconds or disappear when you leave the area. The tire mask covers a 72 m square and checks surface height on bridges. Roads with markings baked into a single texture receive the general slush transparency.

## Somewhere Between Here and Tomorrow

Start with **Launch Story.cmd**. It continues the autosave when one exists. **Modes → Continue Story** does the same from the role menu. To start over, open the World Builder launcher in an empty session and choose **Story**. If there is a previous autosave you can keep it or replace it. A manual world save is independent of these two Story slots.

### Finding a lead

The first conversation takes place on the Fairhaven pavement. Use **Q** by the gold diamond to investigate. If you are too far away, Q opens the Story app. The tracker shows a bearing relative to your view. The map shows the driveable road approach. Walk the last few metres or stop the car. Look for an entrance if the objective is indoors.

**Y** opens the journal. The print, later evidence, choices and your typed notes live here. **P → Story** shows the active lead, route options and the chapter checkpoint. Esc backs out of a conversation without committing the answer. After leaving street view, you can use **Story → Return to street**.

- Take an offer through **Jobs** and finish a paid shift. For Eddie, either serve three customers on duty at the sushi restaurant or sell him two fresh catches. There is a table service action in Story while working inside.
- The employee’s case can surface while landing a catch near the wharf. Another route follows a fish delivery to Eddie’s. At the civic library, type your profile name in the newspaper index.
- At the cab rank, press Q to start Mrs Bell’s special trip. Drive north, then enter the vacant Old Town block and brake near the marker. If you abandon the cab, return to the rank for another attempt.
- Some mornings the city changes at 07:00. Watch for the crossing and the Bell Hotel before 07:45. If you miss the window, use **Wait here until 07:00** on a time-sensitive lead. Waiting advances bills and needs. The radio follows your sound settings.
- Walk through the tunnel with WASD. Shift runs. For the train, **W** applies power, **S** reverses and **Space** brakes. Stop within three metres of both gold lines. Esc returns to Union. Once you learn to change years, use the Story app at Union to cross between them. The tracker tells you when a lead belongs to the other year.
- Fern can survive through ownership or three tenant signatures. For restoration, choose three different occupants for the arcade. The new lots join the ordinary world and its economy.
- **Cast** lists residents by their current location. Visit someone and talk, follow their favor, then check back. Trust opens dinner, home visits and possible dates. Check **Messages** to take calls. **Mysteries** tracks four optional discoveries.
- File the city ballot in **Election** at Council. Four endorsements unlock a mayoral bid. Ratify your choice at the Green. The decision about your own future comes later. Free play keeps the resulting city and your relationships.

Story uses automatic world saves after progress and during play. **Save Story** writes immediately. **Restart chapter** returns to the start of that chapter and discards subsequent progress. Active vehicle jobs and train driving restart from the corresponding mission when reloaded. The files are in the Godot user data folder under `avalon/story.world.json` and `avalon/chapter.world.json`.

### Casebook

The eight chapters now contain 277 leads, including 24 investigations in eight three-part stories. Each has a decision at the end. The first two decisions in a character’s story change the next investigation. The last choice earns an immediate endorsement or a $150 commission. **P → Story → Casebook** lists your decisions and what happened afterward.

| Chapter | Lead | First case |
| --- | --- | --- |
| 1 | Tess, cab dispatcher | Cab Zero |
| 2 | Sal, harbor inspector | The Weight of Water |
| 3 | Dex, field recordist | An Empty House |
| 4 | Anwar, traction electrician | The Thirteenth Lamp |
| 5 | Nia, housing advocate | Room Zero |
| 6 | Pearl, typesetter | A Name in Lead |
| 7 | Cal, weather observer | The Wrong Rain |
| 8 | Bea, debate producer | Dead Air |

Press **Q** to work on a lead. Align the gold and mint impressions, tune two waveforms, match wire labels, repeat flashes or answer a question using earlier testimony. **Hint** offers a clue. You can leave a puzzle with Esc and return. The game remembers solved tasks if you leave the following conversation.

**P → Story** counts elapsed play while the simulation is running, including phone use, dialogue and optional activities before the ending. The opening, pauses and postgame are excluded. Twenty hours is a pacing target. The automated tests teleport between objectives, so they cannot measure a normal playthrough. Driving, walking and time spent on other activities will matter.

Older saves and checkpoints resume at their original lead. They skip any new cases inserted before that lead. Completed saves stay in free play. To experience every branch point, use a fresh Story slot after backing up any saves you want to keep.

### Activities

Choose **P → Activities**. Each game supplies its own destination and instructions. Your main story stays where you left it. **Quit activity** or **Story → Track main story** returns to the investigation. Replays keep your best results. The first win pays the prize and a better result on the same city day pays only the difference.

| Activity | How to play | Daily maximum |
| --- | --- | --- |
| Fairhaven Circuit | Press Q at Cab rank. Come on foot for a loaner. Pass through all four gates and finish in under 85 seconds for the bonus. Leaving the car or reloading resets the lap. | $100 |
| Ruth’s Postcards | Visit three landmarks per roll, aim on foot and keep the dot inside the ring. Press Q when focused. The contact sheet keeps your best view of nine sites. | $70 |
| Switchboard | At Signal box, rotate tiles until every lamp connects to the gold source. Match par for the bonus. | $35 |
| Wharf Crane | At Wharf, time eight releases over the stack. Allow for sideways drift. Land four loads for a prize or seven for the bonus. | $35 |

### Free parkour

In Story, Citizen or an outdoor Walk on another map, move toward a surface and hold **Space** or controller **X**. A short obstacle triggers a vault if there is room on the far side. Hold toward a wall to climb and pull yourself onto the roof. The controls also work on furniture with known heights in standard rooms.

| Move | Keyboard | Xbox layout |
| --- | --- | --- |
| Jump | Tap Space | Tap X |
| Long jump | Build speed with Shift, tap Space at the edge | Build speed with A, tap X at the edge |
| Catch a wall or vault | Hold Space and steer into it | Hold X and steer into it |
| Hang or shimmy | Keep Space held, stop moving or steer sideways | Keep X held, center the stick or tilt sideways |
| Kick away | Keep Space held and move away from the wall | Keep X held and steer away |
| Drop while hanging | Release Space | Release X |
| Roll after a hard landing | Keep running with Shift | Keep running with A |

Try the brick apartment by June in Fairhaven. Switch to third person with **V** or **R3**, face the wall and hold forward and jump. On the roof, release jump, turn west, take a running start and jump toward the next apartment. Keep jump held to catch its wall if you come up short.

A Story save during an outdoor climb, jump or vault uses the last foothold. Standing on a roof saves that location. Moving traffic, thin decorations and trees do not provide holds. Wade into open water to swim. Restricted operations areas still block movement. Landmark tours, the scripted hotel lobby and railway tunnel, and dedicated activities keep their own controls. Ironworks Roof Run remains the timed course with its existing controls and rewards.

The controller uses rotated placement bounds for walls, plus downward mesh probes for loaded building and vehicle roofs. Complex overhangs and decorative roof sections can differ from the collision bounds. Standard rooms use measured furniture heights and a ceiling check.

### Sports

From **P → Activities**, pick a sport and choose **Travel and play** to start there immediately. For the drive, choose **Follow GPS** and press **Q** at the marker. Finish your shift or train assignment first. These are dedicated courses. The game returns you to the venue after each session, with your current investigation intact.

Move with WASD, arrow keys, left stick or D-pad. **Space** maps to controller **A**, and **Shift** to **X**. Press **P** or **Start** for pause and retry controls. Esc resumes a pause or leaves an active round. Every course has a separate personal best. A win pays once per city day.

| Activity | What to do | Prize |
| --- | --- | --- |
| Runway Nine | Start airborne. A/D bank, W/S climb and dive. Hold Space for speed. Tap Shift for precision. Fly through nine gold rings. Mint shows the next gate. | $110 |
| Open Sky | Steer in freefall. Press Space around 180 m to open the canopy. Shift toggles fast descent above 55 m. Hold Space below 10 m to flare over the target. | $95 |
| Harbor Blast | W for throttle, S for brake, A/D to steer. Hold Space to boost. Follow 14 buoy gates in 95 seconds. Tap Shift off one of three ramps for a spin. | $85 |
| Quay Drop | Space to jump. Steer through the rings, flip with Shift and press Space when POSE appears near the bottom of at least two rebounds. | $65 |
| Ironworks Roof Run | Cross 12 roofs. Jump at the yellow stripes and hold Space to catch a ledge. Tap Shift to vault a rail or roll before a hard landing. | $80 |
| East Ridge Ascent | Choose a hold with left/right, reach with Space. For gold holds release in the mint zone. Chalk with Shift once per pitch. | $75 |

### Afterglow Arcade

Visit High Street in Story or use **P → Activities → Afterglow Arcade**. Press **E** in front of a machine to play that game. In the center aisle, **E** opens all eight. Choose a card with the mouse or the movement controls, then press Space or A. Esc goes back to the selection, then the room, then the street. Each machine saves its high score and pays $25 for the first clear each city day.

| Cabinet | How to play |
| --- | --- |
| Flux Patrol | Dodge diving kites. Hold Space to fire and tap Shift to reflect stars. |
| Relay Run | Carry gold cells through the maze to the hub. Jam patrols with Space. |
| Rooftop Post | Ride the teal platforms to the mail. Avoid red traffic and slow it with Space. |
| Bloom Hop | Hop to bloom the garden before frost strikes. Space spreads pollen. |
| Glowroot | Cut vines with Space. Shift bursts flowers before the vines regrow. |
| Kite Lift | Jump between moving kites with Space. Hold it to glide past gulls. |
| Prism Relay | Move both paddles together. Serve with Space and spend a charge with Shift to pierce gold cores. |
| Sunset Shift | Steer along the coast. Hold Space or up to accelerate, down to brake. Hit cyan arrows for a boost. |

### Map compatibility

Opening an earlier New Avalon save with the untouched original layout upgrades the streets, buildings and facility locations in memory. Saves with custom street or building layouts keep those edits. The map generator checks building footprints, trees, facility pads, cycle lanes and sidewalks. The joined street geometry is used by the generated flat map. Hand-editing the road network returns it to the general-purpose road renderer.

## Developer checks

Run `py -3.13 tools/new_avalon.py` from the project with Pillow installed to regenerate the example. `py -3.13 tools/avalon_layout.py` checks it without writing. Use an isolated APPDATA directory for tests so the Story slots stay separate from players’ data.

For the source checkout alone, run `py -3 tools/check_story.py` with Godot 4.7.2 on PATH or `GODOT_EXE` set. It imports the bundled score and optional local song into a temporary test project, checks both choices at each fork and every original save index, and runs the opening, activity, street, parkour, swim, cave, expedition, B-Sides and snow tests. The free parkour checks use selected New Avalon layout records and controlled obstacles at 30, 60 and 120 Hz. It leaves the installed game and player saves alone.

With local packs installed, use the Godot 4.7.2 console executable with `--path . --script` followed by one of these scripts.

| Script | What it exercises |
| --- | --- |
| `tests/test_avalon.gd` | Citizen economy, navigation, jobs and reload |
| `tests/test_avalon_roads.gd -- --shots` | Connectivity, grade, joined endpoints and rendered junctions |
| `tests/test_avalon_story.gd` | All chapters, service, fishing, ownership, mayoral construction, hidden ending and Continue |
| `tests/test_avalon_story.gd -- --alternate` | Fish sales, freight, petition, modernization and 1928 |
| `tests/test_avalon_story.gd -- --green` | The public trust and going home |
| `tests/test_avalon_story.gd -- --stay` | Staying in Avalon and keeping the apartment after a reload |
| `tests/test_avalon_continue.gd -- --avalon --story` | Cold launch and chapter restart immediately after a campaign test |
| `tests/test_avalon_movie.gd -- --full` | All shots in the installed cut, investigation and journal input, hotel and tunnel replay. Headless mode accelerates the timeline and skips screenshots. |
| `tests/test_leisure_world.gd` | GPS and quick travel, six courses, physical cabinet selection, pause, daily cash limits and saved scores |
| `tests/test_avalon_encounters.gd` | Sidewalk and shoulder placement, commuter pauses, controller and keyboard input |
| `tests/test_avalon_layout.gd -- "path/to/legacy.world.json"` | Original starter layout upgrade and custom edit protection |

The rendered checks require a graphical renderer. See [Opening and actor recording](OPENING.md) for the human dialogue workflow and score credits.

