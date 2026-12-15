# World Exhibition

**Launch World Exhibition.cmd** opens a 4.4 km square Creative showcase at the outdoor Eiffel Tower. Twelve avenues connect 78 sites. The four northern avenues serve energy, tech and healthcare. Open **Town → Places**, search for a building and choose **Map** to frame its exterior or click its name to enter. This showcase starts without a resident population. Build housing and jobs or add landmarks to an existing city for the visitor simulation.

## Mirage Mile and the Neon Pearl

Open **Town → Places** and enter **Mirage Mile**. Walk up to a counter, press **1–3** to select an item, then **E** to buy it. Your wallet and inventory carry over between buildings in this world. The six concessions keep separate sales records and source their own stock. Step away from the counter to use **1–3** for landmark views again.

Press **T** near a person with a name tag. Talk again to hear their request. If you have the item, press **T** at the gift prompt to hand it over for $30. Each person pays once per location.

The Neon Pearl, Mirage Mile and the planetarium projection share a silent channel. It alternates short clips from the Movies folder with city notices and advertisements for products on the Mile.

## The world boundary

The buildable rectangle keeps its dimensions and saved coordinates. Beyond the boundary, the coast follows the terrain and extends into cedar groves, offshore islands and distant ridges. The scenery is visual only. Walking and driving ease to a stop perpendicular to the limit while allowing movement along it. The editor grid still shows where construction ends. The editable scenery is in `tools/blender/StreetSource/Coast.blend`.

## Building in a city

Open **Landmarks** on the bottom bar. Pick **Wonders**, **City landmarks**, **Power**, **Data & Tech** or **Medical** from the dropdown. Hover over a preview for its footprint and event. Click to arm placement, R to rotate, Esc to finish. Point the front edge toward a connected street within 35 metres. Large sites need clear land. The Taj Mahal grounds occupy approximately 306 × 576 metres. Use the editor's world settings for more room.

Creative placement is free. Managed cities unlock buildings at 40 to 750 residents and charge $18,000 to $245,000 in the construction budget. Connected landmarks offer employment. The medical centre adds hospital coverage, the terminal adds transit coverage and a bus stop, and educational venues add school coverage. The conservatory, stadium, concert hall and aquarium add park coverage. The terminal's train shed is architectural. Use City life stations to run trains.

## A visit

Press **X** in any attraction to play its activity. See the [activity directory, controls and image credits](ACTIVITIES.md).

Each site opens into its own playable architecture. Walk with **WASD**, run with **Shift**, look with the mouse and switch cameras with **V**. Use **Esc** to leave. Explore freely or follow the numbered stops.

- **Stairs** are behind your starting position at all 69 multilevel sites. Turn around, walk through the entry to the spiral and follow the handrail. As you approach from the room, go left to ascend or right to descend. Keep turning with the mouse. Walk out at a signed landing. You can stop, reverse direction and look around during the climb. Some destinations are ordered by tour sequence, so the physical landing order can differ from the shortcut list.
- **Page Up / Page Down** or **R / F** moves between floors or areas. Hold Shift to move ten at a time. **Home / End** jumps to the first or last area. Your walking position is remembered on each floor during the visit.
- **G** takes you to the floor of the next tour stop. Follow the distance and direction guide on foot. Some sites have extra areas outside the tour.
- Try the Eiffel Tower’s esplanade, brasserie, restaurant and summit, the Pantheon’s open dome, or the stalls at Old Exchange Market. The Great Wall route runs between two watchtowers. Stonehenge is an outdoor walk.

There are 619 floor and area meshes. Tall buildings have individually generated floor plans with shared furniture kits. A continuous spiral connects the levels, and the game loads the nearest floor as you climb. For clearance, closely spaced levels are separated by at least 2.56 game metres. The floor shortcuts are optional.

The architecture combines documented features with original game layouts. The common stairs, room connections, furnishings and some elevations are adaptations. Large complexes cover selected sections. This is an exploration game, so access differs from real visitor routes.

- The Eiffel Tower uses the [operator’s published stair counts](https://www.toureiffel.paris/en/news/visit/take-stairs-and-discover-eiffel-tower-new-way) of 327 and 347 to the first two decks. The [operator describes 1,665 steps in total](https://www.toureiffel.paris/en/faq/spot/how-can-you-walk-eiffel-tower-foot). The game lets you keep climbing to the summit.
- Pisa uses the [site operator’s count of 251 steps](https://www.opapisa.it/wp-content/uploads/2024/06/Support-and-welcoming-services-available-for-visitors-with-reduced-mobility-1.pdf#page=2).
- The Pantheon dome has [five bands with 28 coffers per band](https://link.springer.com/article/10.1007/s00004-025-00843-x). The Taj Mahal uses an [octagon, paired cenotaphs and two tiers of radial niches](https://www.tajmahal.gov.in/the-taj-interiors.aspx).
- The Parthenon includes the [four-column western chamber](https://parthenonalive.culture.gov.gr/exhibit/parthenon). In the pyramid, walk the sloping Grand Gallery to the King’s Chamber. The in-game passage uses rounded dimensions and widened sections for movement.

- Use **1** for an approach view, **2** for an aerial view and **3** for the panorama. Move the mouse to rotate and press **E** to resume walking.
- Visit the three numbered stops in sequence and press **E** at each. The third stamps your passport in **Town → Life**. Managed admission costs $4 at the first stop, or $8 during events.
- Choose **Host** beside a landmark in **Town → Places** to run its event for the current simulation month. Events bring additional visitor demand, visitors inside the site and lighting. Residents consider visits between 15:00 and 19:00. Nearby shops receive a preference boost. Event names describe the program. The activities share the tour mechanics.

## Utility and campus directory

The table uses the game's resident capacity units with full funding and normal utility efficiency. A connected generator adds to supply. Data and technology buildings draw from the citywide total. Medical sites add hospital capacity. Select a card for construction details and see **Town → Places** for each rating. Residential service still needs a connected route within range. Renewable production is averaged. Hydro and tidal sites include modeled water and work without a terrain water connection.

| Power | Supply | Data & Tech | Draw |
| --- | ---: | --- | ---: |
| Watt a Steal • Steam | 1,280 | Cache Me Outside | 300 |
| Gas You Later • Combined cycle | 960 | Byte Me | 520 |
| Nucleus of Attention • Atomic | 3,200 | Cold Storage | 210 |
| Deep Heat • Geothermal | 800 | Pear Park | 80 |
| Ray of Pay • Solar farm | 640 | Gaggleplex | 110 |
| Park & Spark • Solar carports | 240 | MacroHard | 95 |
| Fan Club • Wind farm | 720 | Mehta | 105 |
| Twist & Shout • Vertical wind | 400 | Amazing | 150 |
| Dam Good • Hydroelectric | 1,760 | EnvyDia | 280 |
| Current Affairs • Tidal | 880 | Test La | 125 |

The Heart & Sole cardiac institute adds 1,200 hospital capacity, Small Wonders children’s hospital adds 1,000, Brain Trust neuroscience campus adds 1,400, and Joint Venture rehab gardens adds 900.

## Collection

| Wonders | City landmarks |
| --- | --- |
| Eiffel Tower | Grand City Hall |
| Great Pyramid of Giza | Lyric Concert Hall |
| Colosseum | Central Terminal |
| Taj Mahal | Founders University |
| Palace of Westminster | Harbour Medical Centre |
| Leaning Tower of Pisa | Civic Library |
| Arc de Triomphe | Orbital Research Institute |
| Parthenon | Metropolitan Stadium |
| Temple of Kukulcán | Regent Grand Hotel |
| Stonehenge | Beacon Observation Tower |
| Burj Khalifa | Royal Conservatory |
| Sydney Opera House | Blue Lagoon Aquarium |
| Pantheon of Rome | Meridian Planetarium |
| Petra Treasury | Azure Thermal Baths |
| Hagia Sophia | Old Exchange Market |
| Florence Cathedral | National Railway Museum |
| Hall of Prayer for Good Harvests | Forma Modern Art Centre |
| Himeji Castle | Riverside Maker Foundry |
| Great Wall • Mountain Pass | Helix Residences |
| Taipei 101 | Sunflower Palace |
| Empire State Building | High Court of Justice |
| Louvre Courtyard | Glacier Ice Arena |
| Brandenburg Gate | Pioneer Aviation Hall |
| Five Storey Pagoda | Hanging Gardens Hotel |

The models use approximate architectural proportions and simplified details. Reference points include [Eiffel Tower dimensions](https://www.toureiffel.paris/en/the-monument/key-figures), [Colosseum arcades](https://colosseo-roma.it/en/explore/coliseum/architecture/), [the Taj Mahal grounds](https://tajmahal.gov.in/outlying-building.aspx/) and [Westminster towers](https://www.parliament.uk/about/living-heritage/building/palace/architecture/palacestructure/towers-of-parliament/).

## Blender source

Open [Landmarks.blend](../tools/blender/StreetSource/Landmarks.blend) for the editable collection. The adjacent landmarks.py reads atlas.py and industry.py and regenerates the exterior designs and overwrites that file. To preserve manual changes, export the named objects with their origins at zero as Landmarks.glb instead. Run Godot with `-s tools/import_landmarks.gd`, then `-s tools/landmark_previews.gd` using a graphics renderer. Import the PNGs before exporting the game.

[Interiors.blend](../tools/blender/StreetSource/Interiors.blend) contains the floor models. Run inside.py in Blender after landmarks.py to regenerate Interiors.blend, Interiors.glb and plans.json. Run Godot with `-s tools/import_floors.gd` to write the floor meshes and navigation metadata. The interior generator also loads monuments.py and campus_floors.py. Floor navigation and stair geometry live in scripts/world/site_walk.gd and scripts/world/site_stairs.gd.

## After hours

In World Exhibition, open **Town → Places** and search for the following sites. Choose **Map** to see the exterior or click the name to go inside. The five new venues stand along the east extension of the central avenue. Look for them under **City landmarks** when building your own district.

- **Mirage Mile** has a light canopy and side displays. Approach from the street to see two dancers and a juggler. Press X inside for a musical activity.
- **The Neon Pearl** has a spherical exterior display. Visit the second level to walk under the projection ceiling.
- **Paradice Palace** has a free reel timing game. Press X and use Space when each reel matches its target. There are no wagers or payouts.
- **Royal Flush Club** has a card suit matching game. **Lucky Succulent** has a revue budgeting challenge. The roulette tables are furnishings.
- At the **planetarium**, go to the second level, Star theatre, and look up. The rotating sky show is artistic. The separate X activity has the telescope and deep field viewer.

## Film programme

Visit a cinema in Pier District or enter your home. Use **comma** and **period** to browse, then **M** to play, pause or resume. Browsing stops playback. Leaving the room unloads the video. Features include horror and historical shorts include period stereotypes. Playback starts only by choice.

The optional Movies folder goes beside the executable. The player scans local .ogv files when entering the room. To save space, move any titles you do not want out of Movies. See Movies/Sources.txt for source links. The small-screen editions use Theora video up to 320 × 240 at 18 frames per second and mono Vorbis sound where present. Playback starts at the beginning on each visit.

The reading room opens with **L**. Press End on the shelves to jump to the new collection. Some archival editions use optical character recognition and may contain transcription errors. The original 1930 Elson pre-primer is absent.
