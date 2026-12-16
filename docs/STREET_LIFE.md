# Street life

Run **Launch World Builder.cmd** for the role menu. Use **Modes** to return to that screen. The example launchers open their maps directly. Save a copy of an example before editing it.

- **Creative** suspends city billing and unlocks construction.
- **Mayor** opens the budget. Review local rent and safety after a month, then adjust taxes and service funding.
- **Citizen** starts in a rented apartment in [New Avalon](NEW_AVALON.md) on an empty map. **Story** adds an opening movie and clues on the phone. Mayor opens Pier District on an empty map. You can also open your own world and switch roles.
- **Campaign** starts Harbor. After the Harbor reward, choose Modes → Campaign for Market Square. The top bar lists outstanding objectives.

## Controller

Press **Start** in the world to walk. Use the left stick to move and the right stick to look around. Click the right stick or press View to switch between first and third person. Open **Camera → Controller** to adjust sensitivity, stick dead zone, vertical inversion and vibration. Use the mouse for construction and editor menus.

| Action | Xbox layout |
| --- | --- |
| Sprint, jump, crouch | Hold A, tap X, click the left stick |
| [Climb or vault](NEW_AVALON.md#free-parkour) in Walk | Hold X and steer into the obstacle. Center the stick to hang, tilt sideways to shimmy, pull away to kick off or release X to drop. |
| Focus the camera | Hold LT |
| Interact or buy, talk, select an item | D-pad right, left, up/down |
| Change floors or browse movies | LB / RB |
| Play or pause a movie, use an activity | Y |
| Go back | B |
| Enter a nearby car or park and get out when stopped | Y |
| Accelerate, brake or reverse, handbrake | RT, LT, RB |
| Change station, skip track while driving | D-pad left/right, up |

Parking moves the vehicle in the current world. Save the world to keep that change.

## Meeting neighbors in New Avalon

In **Citizen** and **Story**, look for three green dots above a speaker or a **Stuck!** call beside the road. Walk closer to hear both sides. Within about three metres, press **T** or **D-pad left** to take the action shown. If you’re driving, park and get out first. You can also stay to listen or keep walking. The neighbors finish their conversation either way.

You might find people arguing about a missing parcel or noisy furniture, planning a picnic, or looking for help with a garden. Wet weather makes a stranded flower cart or delivery van more likely. The van needs a clear shoulder and only appears in the present day. When you help, the wheels come free and the encounter goes into the local newspaper.

You can also say hello to passing adults when a prompt appears. They’ll pause, respond and continue their trip. Some commuters stop to talk to one another. Their personalities, friendships and earlier meetings affect how they respond. When everyone has a route, visitors can fill in for roadside scenes.

A greeting or a helping hand can improve your Social and Mood needs. Each person can gain trust from you once per day across street interactions and **Phone → Neighbors**. These encounters are optional and leave your current Story lead unchanged.

## River Trail

Launch Pier District and enter Walk outdoors. The trail starts north of the city by a spring-fed lake. Use **H** or **D-pad up** to travel there and again to return. The camera is selected when you arrive.

| Action | Keyboard and mouse | Controller |
| --- | --- | --- |
| Select Camera, Comet rifle or Nova shotgun | 1, 2, 3 | LB / RB |
| Take a photo or use a fantasy item | Left click or P | D-pad down |
| Open or close Field Notes | J | D-pad left / B |
| Browse photos | Left / right arrows | LB / RB |

The display identifies the animal in focus and shows its current activity. You can also photograph the landscape. Field Notes keeps the photos as JPEGs and the captions in `river_album.json` in the game's local user folder. The album is shared across local Pier District saves. Hunt totals belong to the current world and are kept when you save it.

The Comet and Nova create blue and coral magic pulses. They affect wildlife on the trail only. Animals return after a delay. The trail and neighboring pasture have 27 animals, including deer, wolves and squirrels. They seek water, rest, move between patches of cover and respond to nearby animals and visitors. Their routines run while you are exploring the trail on foot.

## Meadow Farm dogs

In Walk mode outdoors, use **U** or **LB** before equipping trail gear to visit the pasture. Press **K** or **Y** to call the next dog. The sixth press sends the last dog home. Once the dog comes close, press **I** or **B** to cycle through sitting, play bow, shaking, barking, jumping, lying down, sniffing and trotting.

The Miniature Pinscher, British Bulldog, Malamute, German Shepherd and Labrador share 21 animations. Editable rigs and animation tracks are in `tools/blender/StreetSource/Pack*.blend`. The game calls Gallop **Run**.

## High Street dispensaries

Open the Pier District example and find **Fern & Fog** in **Town → Places**. Inside the dispensary, browse Harbor Haze, Violet Tide and Fog Tea. Approach the staffed counter to see the price and buy your selection. Check **Life** for your purchases. For existing worlds, place a Dispensary from the build catalog.

Across the street, **Luna Leaf** carries Moon Mint, Night Bloom and Star Balm. **Mesa Botanics** stocks Canyon Gold, Peach Sun and Sage Tonic. Adult shoppers compare stock, price, distance and brand preferences. Each store keeps its own sales and inventory.

## Farming and fishing

Use **Town → Places** in Pier District. Both activities use **E** or **D-pad right**. Work earns cash and adds stock to the building for delivery vans. Check stock by interacting near the entrance.

**John Deerly** has three raised beds on the left. Walk alongside an empty bed and select carrots, tomatoes or corn with **1–3** or **D-pad up/down**. Interact to plant, then again to water. Each bed grows independently while you are inside. The countdown resumes when you return. Interact once the label says Ready to harvest. The three crops take 8, 12 and 16 seconds and yield 3, 5 and 7 produce respectively. You earn $2 per unit.

**Outdoor fishing** works on painted water. Face the water from within 9 metres of shore, or select a boat in the running simulation and use **V** or **R3** for the onboard view. Press **R** or **D-pad right** to cast. Wait for **REEL!** and press the same button repeatedly. Moving more than 2.75 metres on foot withdraws the line. On a moving vessel the float travels with you. Catches go into your inventory and harvest log.

**Bass Pro Docks** has a fishing pool at the back. Stand near the rod, cast and wait for the float to dip. Press the interaction button repeatedly when **REEL!** appears. Perch, trout and koi take two, three or four presses within 2.7 seconds. You earn $4 per unit of fish. Acting before a bite cancels the cast.

## Inside a building

Use **T** to talk to a tagged local. Some will pay you to bring them an item from another shop. Choose an item with **1–3**. The sidewalk board and purchase prompt show live prices. Press **E** to buy the selected item.

In a cinema or at a home television, **M** plays or pauses a movie. **Comma** and **period** browse films. The soundtrack pauses during playback and resumes when you pause, browse, finish or leave.

### Storefront artwork

Shop signs use finished artwork in `scenes/signs/`. Each named texture resource points to its own rectangle on the illustrated sheets. Branches share the brand illustration. A brand without a dedicated illustration uses its shop category’s artwork. Add a named texture resource for new brands and a separate `Brand Menu.tres` for a dedicated back-counter menu. Keep changing prices separate from the printed artwork.

## Your first day

Start as Citizen. Buy a home for $850 and a vehicle for $450 from your $1,800 wallet. Open Phone → Jobs to apply and complete work for pay. Choose a paint color for your car and use Drive. Delivery and city bus shifts supply work vehicles. Slow to a stop within nine metres of each marked destination. Esc cancels an unfinished route.

Visit a food business in Town → Places. The street and interior boards list three choices. Use **1**, **2** or **3** to choose, then **E** to pay. Low stock adds $3 and summer visitors add $4. The last four waterfront fish portions can be reserved for dinner passengers. Purchases appear in Life. Furniture from a shop can be installed there, or buy furnishings directly for $40 each. Walk with WASD, switch view with V and leave with Esc.

In Town → People, choose a name to follow a traveler. Talk / History opens the resident's record, family links, ambitions, shopping visits and conversation choices. Invite someone to the seasonal event, then attend from Life. Invited residents head for the park in the evening. Births use available housing and new population slots. Children start school at five and join the workforce at eighteen. Twelve management months advance one year.

## Running a business

Use **Town → Trade** to buy or reopen a shop for $500. Try Discount, Regular or Premium and compare sales with last month's profit. The owner receives half of positive profits. Shops pay for deliveries and operating costs. When reserves run out they close, lose jobs and display a vacancy notice.

For a local food chain, keep a staffed farm, two warehouses and a market connected by road. Convert one warehouse to a food processor in Trade. Vans take crops to the processor, processed food to the other warehouse and portions to retailers. Without a processor farms can supply warehouses directly. Enable exports on a warehouse with surplus produce. Cargo ships export up to 16 units per departure across participating warehouses, preserving 12 portions per warehouse. Regional prices vary by month. Port imports use the existing rail freight system.

## Routes

Use City life to place rail and metro stations. A curved extension needs a horizontal run of at least 80 metres plus twice the lateral offset. A branch starts at the penultimate stop. Switch between the main and branch terminals from the line panel. Each network serves one terminal at a time. Put rail and metro stops within 62 metres for transfers. Named riders pay $3 per leg. Station crowd counts supplement the individually simulated travelers.

## Assets and tests

Editable Blender files are in `tools/blender/StreetSource`. HighStreet contains fixtures, shopfronts and property details. Residents contains the clothing and character meshes with palette masks and animation pivots. The Blender files lay out the parts for inspection. Export with part origins at zero, or use the adjacent Blender scripts to regenerate from the source designs. Regeneration overwrites edits in the Blender files. The resident script reads cast.json generated by Godot with `-s tools/blender/StreetSource/cast_source.gd`. Import the exported GLBs with Godot `-s tools/import_street.gd`, adding `-- --cast` for residents. The game loads the resulting resources from scenes/street. Runtime code controls placement, lettering, palettes and movement.

The focused Godot tests are test_street, test_connections and test_supply. Use a separate APPDATA folder under the test output directory named user. Pass the absolute output directory with `-- --out`. The town screenshot test needs a graphical renderer.

Run `godot --headless --path . --script res://tests/test_street_encounters.gd` for a simulation of all six encounters, including automatic outcomes, daily trust and commuter cleanup. The test uses stand-in actors. With the full game resources installed, run `tests/test_avalon_encounters.gd` the same way to check district placement, captions and keyboard and controller input in the running city.
