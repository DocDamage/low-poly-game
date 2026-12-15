# Playing the city

Start with [Street life](STREET_LIFE.md) for modes, paid purchases, business accounts and public transport.

See [City life and the railway](CITY_OPERATIONS.md) for train controls, freight and emergency dispatch.

## A day in Pier District

Open **Launch Pier District.cmd** and press **Play**. The town starts at 06:30 with a school, bus stop, park, farm, fishing boat, warehouses and a waterfront sushi restaurant. Use **Save As** to keep a personal copy.

**Town → Places** lists 112 destinations in the starting district. Click a name to go inside, or use **Map** to find the building. You can also click the building itself, or approach it on foot and press E. Esc returns you to the street if you walked in. Shift-click to select a building for editing. Open spaces and bus shelters have no room.

Search for **High Street** to see its 48 storefronts, or search by name or business type. Try **Barnes & Fables** for books, **The Gnome Depot** for plants, **Siriusly FM** for the radio studio and **Great Snips** for a haircut. Press E in the salon to change hairstyles. Service visits are billed at the displayed price.

To open a shop, choose a category and a name at the top of **Town → Places**. Click **Build** and place the building. If the name is taken, the shop gets another name from its category. The city uses 444 parody names across 54 categories, including suppliers and utilities. Repeat branches get numbers when their category runs out of names.

Try **Trader Moe's** for produce, **The Gasp** for clothing, **Spin Depot** for laundry, **Dunkin' Dodos** for pastries and **FedUp** for warehouse inventory. Shop names follow the business into job descriptions, the trade log, signs and saved worlds. Homes have four furnishing variants including bunk beds, a nursery and an artist’s studio. Shops of the same kind share fixtures. Per-building inventory and sales are separate.

1. Open **Town → News** to see who caught the fish. Open **Trade** and select the van carrying fish to **Rolls Royce Sushi**. V switches between chase and overhead views. Esc returns to the map.
2. In **Trade**, check the waterfront restaurant's inventory. A van removes stock from its supplier when it leaves and adds stock to the destination when it arrives. Farms send produce through warehouses. Warehouses without a local farm import 12 portions for $60 when supplies run low.
3. In **People**, select a neighbor to see family, friends, needs and current activity. After 17:00, look for someone on the waterfront bus. Follow them until they sit down, then press E to enter. You can also use **Places → Rolls Royce Sushi**. A town with transit saves the last four fish portions for dinner passengers.
4. A sale consumes a portion, earns revenue and generates tax. Every five sales creates another job, up to six. Summer tourists spend an extra $4 per purchase. Storms slow traffic and interrupt fishing. The Traffic overlay marks incident locations in orange.
5. Use **Life** to name your character, preview eight hairstyles and six outfits, toggle glasses and a beard, choose colors, move in and purchase a parked vehicle. V changes walking view. E changes your floor at home, orders at a restaurant or checks in at school or the hospital.

**News** lists awards. Reach 50 residents to unlock the warehouse, then 100 with school coverage for the greenhouse. A district with 20 beds, five jobs and one service earns village status once the town reaches 50 people. For Harbor landmark, serve 20 waterfront fish meals with transit coverage and at least 80% happiness.

**Growth** appears in Budget. Click a service warning to focus the building and open its coverage map. Market Square's two waste facilities serve 480 people at 100% funding. Set **Waste budget** to **105%** for 504 places at normal service funding. Existing roads are included in the opening inventory.

## Build with the local collections

Open **City pack** and select **Isometric Interiors** or a **HanX** collection from the menu above the thumbnails. The F2 editor also lets you search by name. The local library includes 238 Fab interior meshes and 335 individual HanX models from the City, Park, School, Traffic, Shop, GasStation and Construction packs. Vehicles and outdoor props can be placed directly in the world. Enterable rooms use preset layouts.

The models, texture atlas, thumbnails and index live in the sibling `_WorldBuilderLibrary/neighborhood` folder. Keep this folder with the library. The original Unreal and IsoCity projects are not required at runtime.

Open **Launch Ultima City.cmd** to inspect all 30 converted models together. Open **Launch Harbor.cmd** or **Launch Market Square.cmd** to play a connected town. These Windows launchers use the sibling asset library. Keep the project, library and model folders together.

**Play** starts the clock. Pick 1×, 2× or 4×. Press Esc to leave a camera or stop stamping. Press F2 to switch between gameplay and the full editor. The advanced toolbar also has a Game button. Use **Save As** in the editor to keep a separate copy of an example.

## Build a waterfront restaurant

1. Choose **Harbor challenge** from the upper left. The challenge opens a fresh Harbor with $100,000. The editor asks about unsaved changes first.
2. In **Build**, place Power, Water and Waste by accessible streets. Press R to turn a building and Esc to finish. A street connection matters as much as capacity. Check **Budget** for coverage and individual funding. Assigning services in the City inspector replaces a selected building with the civic model.
3. Place **Fishing** on water within 65 m of a road. The fishing operation needs workers and utilities. Its catch supplies local retailers. Place **Restaurant** on land beside a connected road, within 32 m of water. Leave room in front for patio seats.
4. Press Play. Reach 100 residents and serve five waterfront meals with utilities and fishing active to earn $50,000. Lunch trips start around 11:24 and continue until 14:00. A distant customer can arrive later. The first visitors already at tables when the scene opens do not count toward the challenge.
5. Click a person to see their name, household, job and current trip. Click a moving bus or boat to ride. V switches between passenger and chase views. Click a parked vehicle to drive or a building to go inside. WASD moves and Esc returns. Parked vehicles return to their original space.

## Running a town

Creative allows unlimited construction. Its street activity estimates occupancy from connected homes. Mayor starts a new economy with $250,000 and bills construction monthly. The two challenges add objectives and a one-time reward. Market Square needs 500 residents, 80% happiness and a positive monthly balance. Check waste capacity before adding housing.

While playing, a budget month lasts 15 seconds at 1×. Every building upgrade costs $4,000 in managed modes and adds 50% of base capacity, up to level 3. Select a building and use **Budget** to upgrade. Use the editor for buildings with click-to-enter interactions. **Traffic** highlights stopped vehicles and their trip origins. The citywide traffic estimate also accounts for commuting pressure and transit coverage.

The town saves resident profiles and simulates up to 120 residents on the street at once, plus service vehicles and tourists. Road edits and reloading rebuild routes. Undelivered stock returns to its supplier for redispatch. Seasonal markets appear near a park or restaurant. Audio is synthesized locally.

## Ultima City

The **City pack** palette uses the lightweight GLBs in the sibling **Ultima City** folder. The preview sheet shows their names. The separate **Ultima Full Detail** directory contains the 4K source-quality GLBs and a .wbignore marker to prevent duplicate indexing. Both versions have embedded base color, normal and metallic-roughness textures, Godot's Y-up orientation, centered ground pivots and estimated dimensions in meters. Drop either version into another Godot project to use it independently.

The supplied Unreal overview map is represented by a new editable World Builder gallery. The original 30 static meshes were exported from a working copy of the Fab pack. No Unreal runtime is required for play. Decorative road pieces are independent meshes. Use **Streets** or a road kit for connected traffic routes.
