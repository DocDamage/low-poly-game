# New Avalon — Destination, Asset and Experience Integration
## How the narrative uses the city that already exists

Source check: project main branch read December 16, 2026: actual NewAvalon.world.json, README, docs/NEW_AVALON.md, EXPEDITIONS.md, ACTIVITIES.md, LANDMARKS.md, OPENING.md, STREET_LIFE.md, CITY_OPERATIONS.md, scripts/story data, quad/sites.gd, expedition scripts, and repository tree. The saved world contains 3,695 object placements / 206 distinct asset references / 29 district centers. See [map inventory](../assets/MAP_ASSET_INVENTORY.md) for the precise asset IDs, count, 29 centers, 25 named expedition anchors, 14 landmark placements and 14 named expanded businesses. This plan also considers streamed destinations and separate example worlds. A visual / import / animation audit in Doc's local Godot project is still required: source checkout explicitly excludes local licensed asset packs, many audio/video recordings and some generated assets.

**Coverage key:** M = critical-path mission family; O = handcrafted optional story; P = postgame; B = background/ambient/system reuse; X = proposed expansion or other map, requiring a verified install/placement before becoming playable in New Avalon. The critical path never requires all activities, a perfect stunt, every attraction, or entering wildlife enclosures.

## 1. All 29 districts in the actual world

The X-scenes in the [campaign catalog](../missions/CAMPAIGN.json) add explicit uses beyond the base M-missions: X01 family day at Dizzy/Harbor Park/Kickturn, X02 Regent/Motor Row, X03 Billa Billa/Tern Point, X04 Grand Avenue/Long Wharf/Mill River, X05 Neon Pearl, X06 Westville/Fairhaven, X07 East Rock caves, X08 Foundry/northern routes/farms, X09 neighborhood survey/Harbor Park, X10 Lyric/stadium or court benefit, X13 protected wildlife habitats, X14 storm repairs, and X16 celebration after rescue.

| Named district | Campaign role | Additional/replay role |
|---|---|---|
| Harbor District | M04, M06, M10, M17, M29, M39: pier, Eddie's, wharf, taxi, ferries, old deed | O: merchant disputes, marina boating and fisheries; P: pier restoration, market operations |
| Pinewood Hills | Scenic ground survey path M33 if accessible | O: hiking, forest photography, road conditions and wildlife observations; P: trail stewardship |
| Lake Sterling | M31 silver negative, M34 recording/identity | O: diving, lake fishing, nature visits |
| Northfield | M24 materials, M31 weather, M33 survey | O: Juneberry/Suncrest farm supply chain and race events; P: repair contracts |
| Westbrook | M21 motel occupancy, Nia's cases, M35 return of families | O: medical/tenant aid, shelter upgrades |
| University | M04 archives, M10 UV, M31 observations | O: campus mysteries/library/comics and lectures; P: historical research institute |
| East Ridge | M25 Vale's offer, M33 ground survey; existing ascent | O: climbing/estate dispute; P: hillside drainage and repair |
| Old Town | M13 Bell Hotel, M15 missing railway, M24 arcade, M26–30 period district | O: cafe, florist, historical facade restoration |
| Downtown | M05 civic project, M20 briefing, M37 vote | O: jobs, local news, election/civic activities; P: government oversight |
| Neon Mile | M12 nightlife and live recording alternate | O: Regent, Neon Pearl, cards/reel games (as currently non-wagering), night entertainment |
| Fairhaven | M01–05 rent, cab routes, jobs; M34, M39 farewell | O: neighbors, grocery, home projects, cab dispatch |
| Union Station | M02 and M15–20 rail, M25/M26 crossing, M35/M38/M40 final events | O: rail routes, timetable dispatch; P: commuter rail rebuilding |
| Motor Row | M19 mechanic/brake, M24 boiler conversion | O: repairs, rides, dealership, customization; P: fleet contracts |
| Silver Beach | M33 observation / backup shelter approach | O: beach, bungee, surfing/watercraft where supported; P: beach cleanup |
| Ironworks | M19 parts, M24 reclaimed stock | O: Roof Run, warehouse jobs; P: infrastructure suppliers |
| New Haven Green | M08 postbag, post-credit opening; optional Dead Letters finale marker | O: B-Sides, community celebrations, public concerts |
| Wooster Square | Dead Letters resolution and letters; M36 testimony if completed | O: apizza run, portrait, neighborhood history; P: heritage grants |
| Prospect Hill | M22 STREET meeting route | O: estate records/portrait/pixel pigeon; P: tax and building appeals |
| Whitneyville | M32 optional relief delivery path | O: commuter village, bread supply, 56K club; P: bus stop repairs |
| Beaver Hills | M08 approach to Wintergreen, M32 optional residents | O: ponds and quarter find; P: green infrastructure |
| East Rock Heights | M22 street route and M33 viewpoints | O: estate arcade score; cave gateway and survey |
| Westville | M14 art/print studios and interview | O: Afterimage and gallery screenings; P: artists' restoration commission |
| Quinnipiac Meadows | M32 marsh neighborhood evacuation | O: shoreline restoration, rare bird reports, blank sleeve keepsake |
| Dixwell | M11 sound record and M23 mutual-aid kitchen | O: Four Corners of '94 mural/performances, independent music |
| Grand Avenue | M07 warehouse/market route, M23 shops, M32 logistics | O: dress challenge/noodle house, shops; P: local supply contracts |
| Dwight | M14 tenant interview, M32 shelter residents | O: local Co-op, tapes and pager; P: repair and student housing |
| Mill River | M07 freight, M21 and M32 shift workers | O: repaired clock/worker stories; P: rail-freight and cleanup |
| The Hill | M21 tenants, M32 relief | O: Jump camera, community projects; P: housing inspections |
| Long Wharf | M06 procurement, M32 rescue | O: Found Footage, oyster/ferry jobs; P: market docks and marina |

The original Green (Story Book MAP.Green), New Haven Green (expedition site), Union Station district and Central Terminal are resolved by stable IDs or existing marker names. No duplicated buildings or merged coordinates based on similar names alone.

## 2. Fourteen placed landmark assets in THIS map

| Actual UID | Confirmed placed landmark | Designed use |
|---|---|---|
| avalon_Quad | Founders University | M10 / UV and proof; optional campus bridge to Fail University |
| avalon_Stacks | Civic Library | M04/M10/M15 archives; M34 identity |
| avalon_Capitol | Grand City Hall | M07/M20/M22/M37 civic decisions |
| avalon_Lyric | Lyric Concert Hall | M12 performance, M36 debate, postgame concerts |
| avalon_Market | Old Exchange Market | M07/M10/M23, period market analogue M28 |
| avalon_GrandTerminal | Central Terminal | Union train core narrative, railway control |
| avalon_Pearl | The Neon Pearl | O: live projection art and recorded pattern exhibit; P venue events |
| avalon_Regent | Regent Grand Hotel | O: hotel records, hospitality and staff, actor gathering; Paradise opening hotel is separate |
| avalon_Beacon | Beacon Observation Tower | M33 ground-photo option if viewpoint available, O postcards |
| avalon_Works | Riverside Maker Foundry | M19/M24 fabrication if enterable; O demo and P repair |
| avalon_Bowl | Metropolitan Stadium | O event and existing sports activity; proposed football expansion and disaster shelter only after validation |
| avalon_Flush | Royal Flush Club | O staff/entertainment interview, existing suit matching; no real-money wagering |
| avalon_Cactus | Lucky Succulent | O revue budgeting/event planning; no mandatory wager |
| avalon_Dice | Paradice Palace | O hotel/event itinerary and existing reel timing activity (no wagers) |

## 3. Runtime field-trip destinations (all 12 current site IDs)

| ID and destination | Existing experiences/assets | Narrative or optional integration |
|---|---|---|
| jungle — Emerald Basin Jungle | 980x600m habitat, trails, riverbanks, animal designs | O 'The Green Line': Cal and a field observer compare flood marks and habitat change; no animal attack sequence |
| zoo — Canopy City Zoo | 30 exhibits, keepers, species feeding | O keeper supply and animal-care logistics, family day; educational plaques, protected enclosures |
| reserve — Stillwater Sanctuary | roaming protected species | O conservation team interview and monitoring; post-storm feed deliveries outside habitat |
| gardens — Juniper Bird Garden | feeder, nesting and bird routes | M31 optional environmental observations; O 'Small Returns' journal from safe paths |
| coast — Tern Point Seabird Watch | seabird fishing/roosting | M08/M31 optional coastline evidence, species log; postgame data survey |
| campus — Fail University | 24 entrances, 56 floor interiors, library, campus shuttle | M04/M10/M22/M31, O university investigations and student jobs |
| skate — Kickturn Skatepark | bowl, halfpipe, Deck Lab, skateboard mechanics | O 'Long Way Round': local youth benefit event and camera challenge; can complete via photo without a high score |
| dizzy — Dizzy World | 16 rides, passport, mascots, street performers | O 'Missing and Found': family and lost-property challenge, no required thrill ride; P community celebration |
| hoops — Harbor Park | 1v1, 2v2, 3v3, HORSE | O local friendship/charity tournament; P league/community fixture |
| golf — Nine Bells | clubhouse, 9/18-hole rounds | M22 STREET route optional grounds meeting; O local tournament income/grounds work |
| billa — Four Surcharges at Billa Billa | resort, kayaking, spa, stay, racing | O 'Off the Clock': grief recovery and supplier story; P tourism, wellness, kayak races |
| (wild outside pins) | flocks in trees, roofs and offshore | B observed behavior in city, optional Field Notes journal; never require exact rare spawn to finish story |

Current wildlife library: 28 land/semiaquatic animal designs, 16 bird types according to repo guide. Preserve educational records/keeper feed, protected habitat restrictions and photo observations; don't convert wildlife locations into combat arenas. All animals in the local packs still need license/animation inspection.

### All 24 Fail University venue entrances

Use the actual shuttle directory and floor lists; don't rebuild the campus.

| Existing hall | Narrative use or optional campus activity |
|---|---|
| Sterling Silver Memorial Library | M04 history/catalog; reading room, comics, archive proof |
| Blank Check Rare Books | O copy authentication and rare volume catalog |
| Barkness Tower | O observation challenge, seminar |
| Connect Four Hall | O dorm tenant request and student aid |
| Phelps Yourself Gate Lodge | B arrival and shuttle, visitor directions |
| Battell of the Bands Chapel | O student music fundraiser/rehearsal |
| Durfee Late Hall | O housing/fire inspection |
| Old Campus East | O seminar, student witness |
| Old Campus West | O dorm/commuter support |
| Woolsey Mammoth | O public reading/performance |
| Trumbull Market College | O student supply and canteen contracts |
| Bran Flakes College | O study group, breakfast relief |
| Morse Code College | O sound/signal study |
| Silliman Questions | O scripted student-neighbor problems |
| The Whale Field House | O sports volunteering |
| Kline of Inquiry | M10 UV/laboratory test |
| Peabody & Mind Museum | O artifact exhibit and visual memory |
| Hillhouse Observatory | M31 timestamp comparison |
| School of Artful Excuses | O conservation/mural/gallery |
| Law & Disorder | M22 records/legal support |
| Divinely Late School | O ethics/history and paper archives |
| Bio Fees Pavilion | O wildlife/habitat data |
| Faculty Uncommons | O faculty hearings and administration |
| Degree Mill Press | O printing workshop, independent publication |

## 4. Expedition system — complete destination map

### Four existing dive missions
| Dive | Anchor | Main story linking point |
|---|---|---|
| The Brass Postmark | Lake Wintergreen Shore/Deep | M08 |
| Three Red Floats | West River Shore/Deep | M17 |
| The Torn Coupling | East Shore/Deep | M17 |
| A Negative in Silver | Lake Sterling Shore/Deep | M31 |

Use the existing dive log, oxygen, route markers and recovery. Dead Letters has an alternating dive/chamber order and its own saved milestones; the main campaign may read a previously completed milestone, call the existing salvage task if reachable, or acquire a corroborating proxy with the same story evidence key. Do NOT silently advance unrelated Dead Letters phases or overwrite the player's choice. If the optional case is completed, no duplicate object or reward. Respect public vs private ending at Wooster Square.

### All 19 existing chambers and their purposes
| Cave node ID | Location | Integration |
|---|---|---|
| west_gate | West Rock | LAW M18 entry |
| fossil_hall | Fossil Hall | M18 survey / B-Sides Jurassic Yarn |
| bell_pit | Bell Pit | M18 waterline / Dead Letters |
| lantern_bridge | Lantern Bridge | M18 existing traversal |
| black_siphon | Black Siphon | O cave survey, alternate safe route if graph permits |
| chalk_falls | Chalk Falls | O deepest measured fall, rope practice |
| moth_chamber | Moth Chamber | O fauna prints / B-Sides |
| quarry_gate | Old Quarry | STREET M18 entry |
| pump_room | Pump Room | M18 freight route / Dead Letters |
| iron_chute | Iron Chute | M18 traverse / B-Sides clock |
| signal_cairn | Signal Cairn | O archival marker and souvenir |
| deep_station | Deep Station | M18 mail proof / Dead Letters |
| echo_vault | Echo Vault | M18 core evidence / Dead Letters |
| east_gate | East Rock | alternate safe exit or O entry |
| glass_grotto | Glass Grotto | O East Rock survey / B-Sides |
| salt_steps | Salt Steps | alternate graph leg |
| mirror_pool | Mirror Pool | O photo / alternate graph leg |
| gypsum_eye | Gypsum Eye | O light/field photo / B-Sides |
| brine_lake | Brine Lake | O geology survey and graph leg |

The 23 passages, 8 fixed lines, 5 climbing faces and 3 bridges already exist. Reuse cave chart connectivity and exact anchors; do not invent direct connections. First-person cave controller remains separate from outdoor parkour. Preserve exit/return and checkpoint behavior.

## 5. Existing entertainment and activity ecosystem

### Nightlife
- The Undertow (High Street lounge): M12 alternate contact; O live DJ / performance booking; existing three floors, lift, balconies.
- Frequency (Radio studio): M11, M12, M36 fallback; postgame news and broadcast studio.
- Side B (Record shop): M05 street introduction, music and Dex/Sol evidence; P DJ nights.
- The Brass Key (Hotel): M09 source lead; O pool, darts, dance.
- Last Credit (Arcade): M11 optional anomaly, O pool/darts, score nights.
- Slice of Night (Pizzeria): O food delivery, venue supplies, dancing.
- Lyric, Neon Pearl, Royal Flush Club, Lucky Succulent, Paradice Palace, Regent Grand Hotel: reuse actual landmark placements per section 2. No requirement to consume alcohol or wager.

### Existing mini-games, vehicles and stunt destinations
| Existing activity/site | Role |
|---|---|
| Fairhaven Circuit | M02 job/driver learning and repeatable time trial |
| Ruth's Postcards | M04/M33 evidence and optional photo skill, existing nine landmarks |
| Switchboard | M15/M16/M35/M38 puzzles |
| Wharf Crane | M06 harbor work |
| Runway Nine | M33 flight survey option, no gold-ring perfection required |
| Open Sky | Opening cinematic, O safe authored skydive photography |
| Harbor Blast | O jet-ski race, optional M17 approach if safe |
| Quay Drop | O volunteer fundraiser/bungee show |
| Ironworks Roof Run | O timed traversal, M19 context |
| East Ridge Ascent | O climbing, M33 survey approach if audited |
| Breakwater stunt park | opening / optional watercraft filming |
| Northbank Oval | O driver championship and mechanics |
| Winding Pines Circuit | O wooded-course racing and route photography |
| East Fork Raceway | O high-speed timed course and spectator event |
| Juneberry Farm | O seasonal food/water supply, P business contracts |
| Suncrest Farm | O farm jobs/fishing delivery if offered, P local produce |
| Fort Heron Military Airfield | M33 context, O aircraft exhibitions; currently northern site |
| Westwatch Naval Post | existing naval fleet and offshore departures; O approved maritime assistance, no new combat requirement |
| Regional airport / Jetty / Jump tower / Roof course / Climbing wall / High Street arcade | Existing Book.MAP anchors; locators not hardcoded guessed. Use activities rather than replace them. |
| Afterglow Arcade | Eight playable original cabinets: Flux Patrol, Relay Run, Rooftop Post, Bloom Hop, Glowroot, Kite Lift, Prism Relay, Sunset Shift. Retain all scores and prizes. O arcade league / fundraiser. |
| Golf, basketball, skating, yoga, spa, kayaking, fishing, birdwatching | O and postgame replay, not compulsory for unrelated story progress |

Reuse actual street fleet: Saloon/Touring/Pip/Estate/Belmont/Shuttle/Surf/Regent; Sprint/Harrier/Solstice/Vertex/Comet/Rally/Flare/Ion; Mesa/Ridgeline/Ranch/Summit/Canyon; Patrol/Taxi/Recovery/Medic/Engine/Metro/Foundry; Courier/Parcel/Frost/Hauler/Interstate/Cascade/Granite/Atlas/Grove; Interceptor/Marshal/Ranger/Kestrel/Badge; Quake/Mayhem/Ruckus; Belle/Peak/Velour/Kicker; Vector/Nomad/Talon; Zip/Volt. Use correct existing runtime controller, not decorative parked meshes as guaranteed drivables.

Naval models Skua, Petrel, Fulmar, Gannet, Albatross, Kittiwake, Cormorant, Needle; jets Shrike, Falconet, Eclipse, Arrowhead; prop planes Puffin, Condor; helicopters Sentry, Pelican, Tempest, Kite; ground Marten, Dingo, Oryx, Bison, Beacon, Cedar, Badger, Mammoth, Torrent, Viaduct, Pioneer, SummitLink. Existing fleet/arcade shield gameplay remains optional; no claim of sophisticated military AI. Rentals already offer six boats, four jet skis, five airplanes and three helicopters. Use those first for film or supervised field work.

## 6. Existing authored side stories: preserve every one

All 24 investigations / 182 steps remain accessible via Casebook. Main campaign links can incorporate certain existing objectives through stable IDs, not replace entire arcs with a single reward.

| Lead | Three existing cases | Campaign link and post-completion use |
|---|---|---|
| Tess | Cab Zero; Four Minutes Late; Breakfast at Seven | M03, M32, community transit |
| Sal | The Weight of Water; A Line Through the Table; The Last Fish Pie | M06/M17, waterfront inspections |
| Dex | An Empty House; A Pair of Left Feet; Rain by Hand | M11/M14, sound archive |
| Anwar | The Thirteenth Lamp; The Occupied Chair; Save Me a Seat | M16/M19/M38, infrastructure |
| Nia | Room Zero; A Good Dry Roof; The Spare Key | M21–24, housing |
| Pearl | A Name in Lead; Carbon Paper; Stop Press | M27, archive/publication |
| Cal | The Wrong Rain; Higher Ground; The All-Clear | M31–33, weather/emergency services |
| Bea | Dead Air; Right of Reply; The Extra Minute | M36–37, civic broadcast |

Dead Letters remains an optional parallel investigation. If completed, use its proof and ending; preserve both outcomes. All B-Sides remain: White Clam Express, Channel Nine, Afterimage, Four Corners of '94, Be Kind Decide, Pocket Pigeon, The 56K Club, The Coat That Broke the Chat, Eighty-Eight Minutes, Found Footage, Jurassic Yarn, Out of the Screensaver, Do It for the Clip; plus 12 keepsakes and final mural event. Preserve all 25 collectibles. Golden Receipt remains a separate fictional satire investigation. Do not conflate it with Ward's Meridian Civic Partnership or force its optional portrait assets into story distribution.

## 7. Asset collections already in project/source map

Every source-map asset reference has exact inclusion in the [map inventory](../assets/MAP_ASSET_INVENTORY.md), grouped by these pack names: Low Poly Roads; Low Poly City Pack (Casual Town, Coastal City, City Set, Mini City Islands, Cute Town); Low Poly Ultimate Asset Pack; City details; Wild West Pack; Farming Pack (Farm, Medieval City); Race Track Pack; War Pack 001; HanX School/City/Park/Shop/GasStation; City landmarks. One unnamed pier_park reference has no pack in the map; preserve ID and validate locally. Keep scenery and roads as environmental continuity rather than changing their placement for a cutscene.

Generated location bundles known to the repository: AfterDark.glb, AvalonLocations.glb, Avenues.glb, Billa.glb, CityDetails.glb, Dizzy.glb, FilmSets.glb, Kickturn.glb, Quad.glb, Shoal.glb, Survey.glb, Wildlife.glb (plus documented art and data). Treat GLB names as known files, not proof of every individual mesh inside. Use original Blender source and exported collision plans where applicable. Existing expedition pack assets: cave entrance, buoy, wreck, memorial/plaza, apizza, pavilion, cherry tree plus existing cache, line, postbag, clue props per scripts. Verify actual files imported from the user's earlier expedition ZIP / local checkout; no need to remodel them without a real deficiency.

The repository also documents character/cast assets, period clothes, storefront sets, rugs and furniture, industry/harbor equipment, mobile fleet, military and leisure assets, wild habitats, campus floors and film sets. Use those facilities before requesting new ones. Audio: local CityAudio, CityAudio_B, CityAudio_C, CityRadioPack, Music, actual soundtrack recording, original Brass/Tide/QuadChime loops; never publish local licensed media or synthesize substitute actors. Movies/Reading/Comics archives remain optional activities, with original rights/credits intact. The core missions use only recordable fictional dialogue and existing original game art, not redistributing media packs.

## 8. Separate World Exhibition catalog — consider, but do not teleport assets into New Avalon

These venue designs exist in the broader editor/World Exhibition library. They are NOT all placed in NewAvalon.world.json. Reuse as traveling exhibits, optional expansion, or separate citizen maps only after explicit placement and interior validation. Their presence in a catalog is not proof of a ready Story location. Fourteen actual placed landmarks were identified above.

- Heritage/monuments: Eiffel Tower, Great Pyramid of Giza, Colosseum, Taj Mahal, Palace of Westminster, Leaning Tower of Pisa, Arc de Triomphe, Parthenon, Temple of Kukulcán, Stonehenge, Burj Khalifa, Sydney Opera House, Pantheon of Rome, Petra Treasury, Hagia Sophia, Florence Cathedral, Hall of Prayer for Good Harvests, Himeji Castle, Great Wall/Mountain Pass, Taipei 101, Empire State Building, Louvre Courtyard, Brandenburg Gate, Five Storey Pagoda. Optional tourism, photography, architecture/history exhibits in separate maps; do not duplicate the entire world in New Avalon.
- Civic/education/culture: Deep Time Museum, Grand City Hall, Lyric Concert Hall, Central Terminal, Founders University, Harbour Medical Centre, Civic Library, Orbital Research Institute, Metropolitan Stadium, Regent Grand Hotel, Beacon Observation Tower, Royal Conservatory, Blue Lagoon Aquarium, Meridian Planetarium, Azure Thermal Baths, Old Exchange Market, National Railway Museum, Forma Modern Art Centre, Riverside Maker Foundry, Helix Residences, Sunflower Palace, High Court of Justice, Glacier Ice Arena, Pioneer Aviation Hall, Hanging Gardens Hotel. Existing placed instances get story roles; other designs are candidates for museum rescues, health visits, school trips, interpretation or postgame cultural projects only once placed.
- Utility: Watt a Steal/Steam Station, Gas You Later/Combined Cycle, Nucleus of Attention/Atomic Energy, Deep Heat/Geothermal Works, Ray of Pay/Solar Farm, Park & Spark/Solar Carports, Fan Club/Wind Farm, Twist & Shout/Wind Works, Dam Good/Hydroelectric Station, Current Affairs/Tidal Array. Use resource-allocation activities and fictional utility simulation for postgame city resilience. Do not assume operating these plants is part of current main map.
- Tech: Cache Me Outside/Cloud Campus, Byte Me/Compute Centre, Cold Storage/Data Vault, Pear Park/Fruit Loop, Gaggleplex/Search Labs, MacroHard/Window Works, Mehta/Infinite Scroll Labs, Amazing/Same Day Spheres, EnvyDia/Silicon Valley, Test La/Giga Workshop. Optional employee jobs, archive restoration and supply contracts. Meridian is fictional; do not make actual brand satire a mandatory conspiracy element.
- Health: Heart & Sole/Cardiac Institute, Small Wonders/Children's Hospital, Brain Trust/Neuroscience Campus, Joint Venture/Rehab Gardens. Separate educational activities and possible health-resilience expansion; no mandatory medical misinformation/mechanics.
- Mirage Mile, Neon Pearl and other after-hours assets: reuse placed Neon Pearl and documented existing venues; Mirage Mile is a separate exhibition site unless local world placed.
- Additional example maps Harbor, MarketSquare, PierDistrict, UltimaCity and WorldExhibition stay independently accessible in the editor. No main-story chapter changes world files mid-save just to visit them.

## 9. Requested future attractions — integrate without blocking launch

| Requested feature | Existing verified foundation | Story extension and actual new work |
|---|---|---|
| Full interactive marina | Existing Wharf/Jetty/Ferry, harbor models, rentals, cranes, fishing, jet skis, boat activities | Expand M06/M17/Pier Patrol with rentals, docking, fuel/maintenance, vendors, harbor NPC schedules, additional berths and services. Need approved marina layout, interactions, collision, boat handling and tested signage. |
| Interactive aquarium | Blue Lagoon Aquarium is in broader asset/activity catalog and supports feeding activity in World Exhibition, not a verified placed New Avalon landmark | Place audited aquarium in a harbor district or connect via field-trip gate. O 'The Water Between Us': aquarium staff explain tides, observation/feeding education, family day and rescue story on land. Integrate M31 optional tide data once functional. Need tank/animal/visitor animations, exhibits, educational content and safe controls. |
| Birdwatching | Five wildlife field-trip sites and wild birds, Field Notes | M08/M31 observation, O photo journal, seasonal reports, preserve protected habitat. Add improved species data/behaviors only after checking local pack. |
| Concerts | Lyric placed, nightlife and music/venue logic exist | M12/M36 use current venues; full touring circuit, local original performers across rock/R&B/hip-hop, video/lighting, crowd choreography, concessions, schedule and staff. Add performer instruments/rigs, audio rights, crowd LOD and animation. |
| Sunday football | Metropolitan Stadium exists; wider catalog sports activity is penalty shootout, not full gridiron league | O/P 'Sunday in Avalon': original team identity, simulated fixtures/rosters/stats, playoffs/championship and game day concessions; optional M32 shelter/traffic when season scene verified. Design crowd/coaches/referees/mascots/players and own uniforms; do not claim full league already functions. |
| Advanced dynamic weather & disasters | Existing weather, water/road, contractor staging, destruction/reconstruction; current repairs temporary across some reloads | Authored M31–33 storm works as limited stage; upgrade simulation for persistent rare events, building damage, safe routes, repairs, recovery, accessibility and reasonable performance before systemic hazards enabled. |

## 10. Avoid the empty-attraction problem

Every destination should earn its place with at least one of:
- meaningful story clue or character encounter;
- a real repeatable activity or job;
- a relationship/community event;
- a navigation/transport or economic service;
- natural environment, city ambience or postcard scene.

Do not add an objective at every building just to claim usage. Hundreds of residential lots and trees should be meaningful through ambient life and infrastructure; forcing the player to visit 3,695 placements is not good design. Keep destination access after the story; no plot event permanently closes ordinary activities unless the consequence has an explicit repair/reopen arc.

## 11. Proposed postgame side stories (present timeline)

| Arc | Length target | Destinations and gameplay |
|---|---:|---|
| Pier Patrol | 3h | Long Wharf, Wharf, marina, ferry, Westwatch; harbor checks, delivery, salvage, seafood business |
| The Water Between Us | 2h once aquarium placed | Blue Lagoon, Tern Point, Juniper, community education, conservation visits |
| Sunday in Avalon | 4h initial season once football implemented | Metropolitan Stadium, Harbor Park, shops, transport and game-day events; simulate schedule, no required perfect wins |
| Loud Enough | 3h | Lyric, Frequency, Neon Pearl, Side B, Undertow, Dizzy; original performers, rehearsals, festival logistics |
| City After Rain | 4h | Mill River, Quinnipiac Meadows, Westbrook, East Ridge, contractors; persistent recovery upgrades |
| The Green Line | 3h | all five wildlife locations and River Trail; observe, photograph and supply, not combat |
| Roads and Horizons | 3h | three race tracks, airport, East Ridge, stunt park, ski/flight; optional vehicle competitions |
| A Life Here | 4h | university, resort, neighborhood homes, work, friendships, restaurants, reading and shops |
| The Missing Rooms | 4h | old records, motel and Westville, postgame housing cases, hearing |
| Hidden City | 4h+ | caves, diving, Dead Letters and B-Sides; reward existing case progress, optional secret discoveries |

These are design estimates, not completed scripts for every incidental NPC or live simulation. Existing authored cases and activities provide the rest of the optional hours; measure unique play, not repeat grinding. For 1928 ending, present-only arcs stay in labeled pre-departure snapshot/NG+, while a smaller era-safe studio and newspaper epilogue is authored in [branches and endings](BRANCHES_ENDINGS.md).

## 12. Actual asset watchlist before production
- Verify all 206 asset references resolve from locally licensed packs; pack/source name is not a license certificate.
- Map every core mission gate against actual coordinates, UID and reachable navmesh/road.
- Validate full 1928 corridor and every proposed building interior. If not available, use a verified existing room/set rather than inventing inaccessible doors.
- Verify asset geometry, imported materials, scale, collision and LOD, actor retargeting, vehicle physics; capture local proof before declaring complete.
- New assets should be exceptional: Meridian signage/records props, a few fictional business/authority graphics, new scripted cast wardrobe/portraits, new actor-recorded voices, and only venue-specific modules not already supplied. Keep textures/audio legally usable; inspect local catalog first.

## 13. Exact named attraction and wildlife coverage

### Dizzy World existing 16 rides
All remain in the guide and passport; X01 may choose one (or spectate), not require all sixteen.
- Merry Go Broke; Tax Cups; Orbital Overdraft; Sky Receipts; Wheel of Fortune Spent; Ship of Fools; Price Drop; The Iron Ledger; Taxicab Tornado; Hopportunity; Disco Dividend; Flying Invoice; Balloon Bust; Rock the Boat; Fender Lenders; The Last Cent Express.
- Existing five zones: Mint Street, Royal Revenue, Wild West Wallet, Tomorrow's Bill, North Midway.
- Palace of Small Print; Churro Bankruptcy; The Daily Deductible; Royal Refills; Cone Alone; Fiscal Fries; restrooms; Pip the Pear; Moxie the Fox; The Three Ball Bailout; The Overdraft Band. X01 use original staff, mascot greetings and concession systems. The existing Dizzy actor/crowd approach is a useful prototype to inspect for concert and stadium crowd reuse, not proof of football rig compatibility.

### Billa Billa
Beach houses 1–10; overwater suites 11–70; The Non-Inclusive; Baggage Claim Bar; Spa La Debt; chapel; pool; Sunset Club; Paddle & Pay; Pearl Lab; Cedar Sauna; Lagoon Massage; Cold Plunge; Sun Salutation; Lagoon Sprint. X03 uses actual three reef survey stops and ordinary kayaking, or equivalent shore observation. Rest, meals and optional wellness/racing available later without mandatory performance or extra rent.

### Wildlife.json actual 44 species designs
- Land/semiaquatic (28): tiger, jaguar, lion, snow leopard, zebra, giraffe, elephant, rhino, hippo, tapir, capybara, boar, red panda, panda, anteater, bison, gazelle, okapi, camel, llama, wolf, fox, lemur, howler, tortoise, caiman, deer, bear.
- Birds (16): cardinal, blue jay, finch, robin, sparrow, starling, dove, crow, gull, tern, pelican, cormorant, puffin, macaw, toucan, ibis.
- Catalog contains named clip groups walk, run, rest, look, graze, peck, fly, glide, land, deliver, beg; exact per-species animation coverage needs local verification. X13 and optional Green Line use existing logged observations rather than new animal characters or a guaranteed rare spawn. Preserve the 30 zoo exhibit identifiers and habitat-specific rules.
