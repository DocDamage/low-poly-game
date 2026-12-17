# WorldBuilder Themed Blender Asset Packs

This guide documents all **11 themed low-poly Blender 3D asset packs** located under `tools/blender/`. Each pack is generated reproducibly with Blender 5.3+ headless scripts (`--background --factory-startup --python-exit-code 1 --python <script>.py`) and exports both an editable `.blend` scene and a Godot-ready `.glb` bundle using WorldBuilder conventions.

## Shared Technical Standards

- **Coordinate & Scale Convention:** 1 Blender unit = 1 metre (`+Y` forward in Blender maps to `-Z` in Godot; Z-up grounded at `Z = 0` unless documented otherwise such as subterranean bunker levels).
- **Geometry & Shading:** Faceted low-poly proportions matching `wildlife.py`, `heritage.py`, and `resident.gd` pivot conventions; flat shading with recalculated outward normals.
- **Materials & Vertex Encoding:** `Wardrobe` `FLOAT_COLOR` (`CORNER`) vertex color attributes (`alpha = 0.0` for palette slot + tone, `alpha = 1.0` for literal sRGB hexes), `0.83` matte base roughness, and `3.2–4.2` emission strength on backlit displays, bioluminescent accents, warning beacons, stage lights, and exhaust plumes.
- **Godot Import Isolation:** Every pack directory contains an empty `.gdignore` file so source `.blend` files and development renders are skipped until selectively copied into `data/` or instantiated in a scene.

---

## Pack Index

| Pack | Directory | Bundles (`.blend` / `.glb`) | Generator Scripts | Highlights |
| --- | --- | --- | --- | --- |
| **1. Football Players & Stadium Extras** | `tools/blender/FootballPlayers/` | `FootballPlayers`, `AmericanFootballPlayers`, `AmericanFootballTeam`, `StadiumExtras` | `build_footballers.py`, `build_american_footballers.py`, `build_football_team.py`, `build_stadium_extras.py` | Soccer players, 11-player American football roster + 2 coaches + 2 mascots, 3 officials, field training gear, & stadium concessions |
| **2. Criminal Ecosystem** | `tools/blender/CriminalEcosystem/` | `CriminalEcosystem`, `GangRoster` | `build_criminal_ecosystem.py`, `build_gang_roster.py` | Detectives, beat/moto/SWAT officers, forensically equipped safes/evidence props, & 12-member rival gang roster across 3 factions |
| **3. Marina & Harbor** | `tools/blender/Marina/` | `Marina` | `build_marina.py` | Boardwalk, 3 finger piers, launch ramp, 5 vessels (sailboat, trawler, cruiser, skiff, jet ski), fishing gear, harbormaster/bait/fuel/seafood facilities, & 2 characters |
| **4. Music Industry** | `tools/blender/MusicIndustry/` | `MusicPerformers_Bands`, `MusicPerformers_Rappers`, `MusicVenues_Stages_Studios` | `build_bands.py`, `build_rappers.py`, `build_venues_and_gear.py` | 3 Rock bands (12), 3 R&B groups (9), 2 Boy bands (8), 10 distinct rappers, arena & club stages w/ pyro/smoke/lasers, recording studio, & 12 standalone instruments |
| **5. Disasters & Emergency** | `tools/blender/Disasters/` | `Disasters_Buildings_Hazards`, `Disasters_Debris_Emergency` | `build_damaged_buildings_and_disasters.py`, `build_debris_and_emergency.py` | 4 damaged buildings (apartment, warehouse, cracked house, corner ruin), 7 active hazards, 8 debris types, & 11 emergency vehicles/equipment |
| **6. Extensive City Life** | `tools/blender/CityLife/` | `CityLife_NPCs_HollywoodPerformers`, `CityLife_MorePerformers_32`, `CityLife_MoreNPCs_32`, `CityLife_Businesses`, `CityLife_Furnishings_Interactives` | `build_hollywood_street_npcs.py`, `build_more_street_performers.py`, `build_more_urban_npcs.py`, `build_city_businesses.py`, `build_city_furnishings_interactives.py` | 44 street/Hollywood performers + 40 urban NPCs (84 characters total), 5 storefront businesses, 8 furnishings, & 8 interactive street props |
| **7. Boston Aquarium** | `tools/blender/BostonAquarium/` | `BostonAquarium_MainBuilding`, `BostonAquarium_MarineAnimals`, `BostonAquarium_Exhibits_Envs` | `build_aquarium_building.py`, `build_marine_animals.py`, `build_exhibits_and_environments.py` | Full cutaway New England Aquarium w/ 3-story Giant Ocean Tank & spiral ramps, 21 marine animal species, & 12 exhibits/environments/kiosks |
| **8. The Meadows Music Theatre** | `tools/blender/MeadowsMusicTheatre/` | `MeadowsMusicTheatre_Venue`, `MeadowsMusicTheatre_Interiors_Props` | `build_meadows_venue.py`, `build_meadows_interiors.py` | Xfinity/Meadows 30k-cap indoor-outdoor amphitheater (stage, 100–800 sections, toggleable shed roof, FOH, colonnade, lawn, Savitt Way train) & 8 human-scale interior/venue modules |
| **9. Gillette Stadium** | `tools/blender/GilletteStadium/` | `GilletteStadium_Venue`, `GilletteStadium_Interiors` | `build_gillette_venue.py`, `build_gillette_interiors.py` | Tri-tier Foxborough bowl (`100` Navy, Red East `200` Club, `300` Upper canopies), 2023 22-story Lighthouse & curved HD Jumbotron, 4 corner ramps, Patriot Place facade, & 8 interior club/locker/field modules |
| **10. NASA Space Launch Complex** | `tools/blender/NASASpaceCenter/` | `NASA_LaunchComplex39_Venue`, `NASA_MissionControl_And_Props`, `NASA_WorkingRocket_And_LaunchPad` | `build_nasa_complex.py`, `build_nasa_props.py`, `build_working_rocket.py` *(+ `launch_controller.gd`)* | Pad 39B flame trench, VAB (open Bay 1 w/ crane), Crawlerway + Transporter, 3 lightning towers, LCC + Firing Room 1, ground support gear, & **animated multi-stage SLS Rocket + ML-1 tower** |
| **11. Area 51 Complex** | `tools/blender/Area51Complex/` | `Area51_MilitaryAndScientists`, `Area51_SurfaceComplex_And_Elevator`, `Area51_UndergroundBunker`, `Area51_ScienceAndAlienProps` | `build_area51_characters.py`, `build_area51_surface.py`, `build_area51_underground.py`, `build_area51_props.py` *(+ `elevator_controller.gd`)* | `92×92m` desert base, Runway + Janet 737 + Hangar 18 (`TR-3B`), **working `-18m` animated underground elevator**, 4-wing Sector-4 Alien/Future Bunker, 12 characters, & 12 secret tech props |

---

## Detailed Pack Specifications

### 1. Football Players & Stadium Extras (`tools/blender/FootballPlayers/`)
- **`build_footballers.py` (`FootballPlayers.glb`):** Two soccer players in articulated low-poly proportions matching `resident.gd`.
- **`build_american_footballers.py` (`AmericanFootballPlayers.glb`):** Two helmeted American football players with shoulder pads, facemasks, visors, gloves, and ball details.
- **`build_football_team.py` (`AmericanFootballTeam.glb`):** Complete team pack: **11 players** (Offense, Defense, Special Teams with jersey numbers `0–9`, neck rolls, visors, spats), **2 sideline coaches** (Head Coach & Coordinator with headsets/playbooks), **2 oversized mascots** (Bulldog `#00` & Eagle `#01`), and sideline props (footballs, kicking tee, cooler).
- **`build_stadium_extras.py` (`StadiumExtras.glb`):** **3 officials** (Head Referee, Line Judge, Chain Crew Official), **training/field gear** (Goalpost, Tackling Sled, Blocking Dummy + Cones, Sideline Bench, Helmet/Ball Rack, Kicking Net, Pylons & Down/Chain Markers), and **concessions** (Main Snack Booth, Mobile Hot Dog Cart, Hawker Vendor, Foam Finger, Popcorn, Hot Dog, Pretzel, Nachos, Cup).

### 2. Criminal Ecosystem (`tools/blender/CriminalEcosystem/`)
- **`build_criminal_ecosystem.py` (`CriminalEcosystem.glb`):** **3 gang archetypes** (Enforcer, Lookout, Boss), **2 detectives** (Trenchcoat Lead Detective, Forensic Investigator), **3 police officers** (Patrol Beat Cop, Traffic/Moto Officer, SWAT Tactical Officer w/ NVGs & shield), plus props (Cracked Safe & Cash Duffels, Crime Scene Barricades & Evidence Markers, Forensics Table, Mugshot Height Chart + Camera, Tactical Gear & Spike Strip).
- **`build_gang_roster.py` (`GangRoster.glb`):** **12 distinct gang members** across 3 rival factions:
  - *Crimson Syndicate:* `Crimson_Boss`, `Crimson_Enforcer`, `Crimson_Muscle`, `Crimson_Wheelman`
  - *Emerald Vipers:* `Viper_Leader`, `Viper_TagArtist`, `Viper_Bruiser`, `Viper_Hacker`
  - *Purple Crowns:* `Crown_Mastermind`, `Crown_Burglar`, `Crown_Runner`, `Crown_Lookout`

### 3. Marina (`tools/blender/Marina/`)
- **`build_marina.py` (`Marina.glb`):** Waterfront boardwalk (pilings, cleats, lamps, life-rings), **3 floating finger piers** w/ power pedestals, sloped gangway, concrete boat launch ramp, **5 vessels** (Coastal Sailboat, Fishing/Lobster Trawler, Lagoon Sport Cruiser, Wooden Rowboat Skiff, Personal Watercraft), **fishing gear** (Rod Rack, Bait & Tackle Station, Fish Cleaning Table, Crab/Lobster Traps + Buoys, Ice Coolers, Fish Crates), **5 facilities** (Harbormaster Office, Bait & Tackle Shop, Marine Fuel Pump, Harbor Davit Crane, Pier Seafood Shack), and **2 harbor characters** (Harbormaster & Dockside Angler).

### 4. Music Industry (`tools/blender/MusicIndustry/`)
- **`build_bands.py` (`MusicPerformers_Bands.glb`):** **29 performers** — **3 Rock Bands** (`The Iron Volts`, `Neon Static`, `Crimson Tide` — 4 each), **3 R&B Groups** (`Velvet Harmony`, `Midnight Silk`, `Solar Groove` — 3 each), and **2 Boy Bands** (`Starlight 4`, `Apex Crew` — 4 each).
- **`build_rappers.py` (`MusicPerformers_Rappers.glb`):** **10 solo hip-hop performers** (`KingGold`, `AlleyFlow`, `CyberBarz`, `OldSchoolDJ`, etc.) carrying mics, chains, boomboxes, and MPC beat pads.
- **`build_venues_and_gear.py` (`MusicVenues_Stages_Studios.glb`):** Main Arena Concert Stage (overhead box truss, LED EQ backdrop, amp stacks, wedge monitors, 5-piece drum kit riser, **4 Pyro Flame Jets**, **2 Smoke Machines + fog plumes**, **8 Laser Light Beams**), Club Acoustic Stage (grand piano, velvet drape), Cutaway Recording Studio (Control Room w/ mixing console + glass Tracking Room w/ vocal booth), and **12 standalone instruments** (Strat, Flying V, Acoustic, Bass, Keytar, Synth, Drum Kit, Sax, Trumpet, DJ Deck, Chrome Mic, Boombox).

### 5. Disasters, Damaged Buildings & Emergency (`tools/blender/Disasters/`)
- **`build_damaged_buildings_and_disasters.py` (`Disasters_Buildings_Hazards.glb`):** **4 damaged buildings** matching New Avalon street scale (`Bldg_CollapsedApartment`, `Bldg_BurnedWarehouse`, `Bldg_SunkenCrackedHouse`, `Bldg_Storefront_TowerRuin`) and **7 active hazards** (`Disaster_TornadoFunnel`, `Disaster_EarthquakeCrack`, `Disaster_VolcanicLava`, `Disaster_InfernoPlume`, `Disaster_FloodSinkhole`, `Disaster_HazmatSpill`, `Disaster_DownedPowerPole`).
- **`build_debris_and_emergency.py` (`Disasters_Debris_Emergency.glb`):** **8 debris pieces** (`ConcreteRubble`, `CharredTimbers`, `ShatteredCarWreck`, `FallenTree`, `RoadCrater`, `TwistedTruss`, `HydrantGeyser`, `SandbagWall`) and **11 emergency units & tools** (`Emerg_FireTruck`, `Emerg_Ambulance`, `Emerg_RescueHeli`, `Emerg_CommandTent`, `Emerg_FloodlightTower`, `Emerg_HoseCart_Nozzle`, `Emerg_Stretcher`, `Emerg_JawsOfLife`, `Emerg_Barricades`, `Emerg_WaterPump`, `Emerg_DeconShower`).

### 6. Extensive City Life (`tools/blender/CityLife/`)
- **`build_hollywood_street_npcs.py` (`CityLife_NPCs_HollywoodPerformers.glb`):** **12 Hollywood Blvd performers** (`SilverStatue`, `GoldRoman`, `SuperheroCap`, `CyberBot`, `GalacticKnight`, `RetroElvis`, `PopMoonwalk`, `Magician`, `Juggler`, `Caricaturist`, `Busker`, `Breakdancer`) + **8 urban NPCs** (`BikeCourier`, `TourGuide`, `Paparazzi`, `BusinessExec`, `Barista`, `FoodVendor`, `SkateTeen`, `Tourist`).
- **`build_more_street_performers.py` (`CityLife_MorePerformers_32.glb`):** **32 additional street performers** across 4 themed rows (Living Statues & History, Cosplay & Icons, Circus & Variety, Musicians & Blvd Acts).
- **`build_more_urban_npcs.py` (`CityLife_MoreNPCs_32.glb`):** **32 additional urban NPCs** across 4 themed rows (Commuters & Shoppers, Civic & Trades, Service & Culture, Tech/Sports/Nightlife).
- **`build_city_businesses.py` (`CityLife_Businesses.glb`):** **5 stylized storefronts** (`Biz_SidewalkCafe_Bakery`, `Biz_CinemaMarquee_Theater`, `Biz_VinylComicBookshop`, `Biz_Bodega_Newsstand`, `Biz_RetroDiner_Arcade`).
- **`build_city_furnishings_interactives.py` (`CityLife_Furnishings_Interactives.glb`):** **8 interior furnishings** (diner jukebox booth, office desk, bookcase + ladder, park fountain, etc.) and **8 interactive props** (`ATMKiosk`, `VendingMachine`, `ArcadeCabinet`, `EVCharger_Meter`, `Mailbox_Newsstand`, `BikeShareDock`, `HotDogCart`, `PhotoBooth`).

### 7. Boston Aquarium (`tools/blender/BostonAquarium/`)
Modeled after the **New England Aquarium** multi-level cutaway map:
- **`build_aquarium_building.py` (`BostonAquarium_MainBuilding.glb`):** Central 3-story **Giant Ocean Tank** ringed by 3 spiral viewing decks rising to **Top of the GOT** (`Aquarium_GOT_CoralReef` w/ miniature turtle & shark), Level 1 Atrium (U-shaped **Penguin Pool** with 3 rock islands, orange Information Desk, Member Services, Lockers, Elevators, ATM, glowing open-bay **Amazing Jellies**, **Gift Shop**, red-star marker), crossed flat-plank atrium ramps, Level 2 Café/Medical/Discovery balconies, and Level 3 Touch Tank & Gulf of Maine galleries.
- **`build_marine_animals.py` (`BostonAquarium_MarineAnimals.glb`):** **21 species** — African, Rockhopper & Little Blue Penguins, Reef & Hammerhead Sharks, Manta Ray, Green Sea Turtle, Clownfish, Blue Tang, Moray Eel, Pufferfish, Seahorse, Boston Lobster, Sea Star & Urchin, Octopus, Moon & Sea Nettle Jellyfish, Harbor Seal, Sea Lion w/ ball, Bottlenose Dolphin, Humpback Whale.
- **`build_exhibits_and_environments.py` (`BostonAquarium_Exhibits_Envs.glb`):** **12 props** — 3 reef/seabed environments (`CoralReefBommie`, `KelpForestBed`, `DeepSeaShipwreck`), 6 exhibits (`EdgeOfSeaTouchTank`, `AmazingJelliesPod`, `GulfOfMaineTank`, `TropicalWallTank`, `FreshwaterAmazonTank`, `PenguinRockery`), and 3 lobby facilities (`OrangeInfoDesk`, `AquariumCafe`, `GiftShopBay`).

### 8. The Meadows Music Theatre (`tools/blender/MeadowsMusicTheatre/`)
Based on **The Meadows Music Theatre / Xfinity Theatre (Hartford, CT)** architecture and site map:
- **`build_meadows_venue.py` (`MeadowsMusicTheatre_Venue.glb`):** 6 modular objects (`Meadows_SitePlazaAndGates`, `Meadows_StageAndBackstage`, `Meadows_SeatingBowl_And_VIP`, `Meadows_ColonnadeAndSteelTrusses`, toggleable `Meadows_PavilionRoofCanopy`, and `Meadows_LawnAndConcourseKiosks`). Features the proscenium stage + lighting rig + flown PA arrays + video walls, GA Pit, raked Sections `100–300` and `400–800`, dead-center FOH mix booth, VIP boxes, Upper Pavilion vertical roof columns, radial steel trusses under a vaulted white shed roof, curved colonnade rim w/ lawn delay screens, 22,500-cap sloped green lawn w/ ADA pad & crest concessions, red-roofed Hartford plaza pavilions, white VIP tents, Main Lobby / Lobby B, and the northeast Savitt Way steam train.
- **`build_meadows_interiors.py` (`MeadowsMusicTheatre_Interiors_Props.glb`):** **8 human-scale interior/venue modules** (`Interior_VIPClubLounge`, `Interior_MainLobbyConcourse`, `Interior_FOH_MixBooth`, `Module_StageProsceniumRig`, `Module_VIPBoxLoge`, `Module_UpperPavilionBay`, `Module_RedRoofPlazaBooth`, `Module_LawnConcessionKiosk`).

### 9. Gillette Stadium (`tools/blender/GilletteStadium/`)
Based on Populous blueprints, Foxborough aerial layouts, and the **2023 North End Zone Lighthouse** renovation:
- **`build_gillette_venue.py` (`GilletteStadium_Venue.glb`):** 5 modular objects (`Gillette_FieldAndSidelines`, `Gillette_LowerAndClubBowl`, `Gillette_UpperDecksAndCanopies`, `Gillette_NorthEndZone_Lighthouse`, `Gillette_ExteriorFacades_And_Ramps`) covering the alternating turf gridiron + Navy `PATRIOTS` end zones + red dasher wall + yellow goalposts, Navy `100` lower bowl, bright **Red East `200` Club** seats, Glass Suites/Press ribbon, `300` Upper grandstands w/ cantilevered white tubular canopies, the **22-story Lighthouse** + glowing beacon + 360° observation deck + G-P Atrium glass bridge + curved `370×60` HD Jumbotron + Enel Plaza, Patriot Place West brick/glass facade, and all 4 corner switchback ramp towers.
- **`build_gillette_interiors.py` (`GilletteStadium_Interiors.glb`):** **8 human-scale interiors & modules** (`Interior_PatriotsLockerRoom`, `Interior_CelebrationBeerHall`, `Interior_PutnamClubLounge`, `Interior_GPAtrium_ClubBridge`, `Interior_LuxurySuite_And_PressBox`, `Interior_OptumFieldLounge`, `Module_LighthouseBeaconDeck`, `Module_SidelineAndEndZoneBay`).

### 10. NASA Space Launch Complex & Working Rocket (`tools/blender/NASASpaceCenter/`)
Modeled on **NASA Kennedy Space Center LC-39B**, the Vehicle Assembly Building, and an **animated multi-stage Artemis SLS Block 1 rocket**:
- **`build_nasa_complex.py` (`NASA_LaunchComplex39_Venue.glb`):** Pad 39B concrete mound w/ dual-sided `58°` heat-brick flame trench, LH2/LOX cryo spheres, 400,000-gal Sound Suppression Water Tower, 3 lattice Lightning Protection Towers w/ catenary lines, twin-lane Crawlerway w/ Crawler-Transporter, VAB w/ open High Bay 1 (internal crane + orange platforms, NASA meatball & US flag), and 4-story Launch Control Center + digital Countdown Clock.
- **`build_nasa_props.py` (`NASA_MissionControl_And_Props.glb`):** **8 human-scale rooms & props** (`Interior_FiringRoom1_Control`, `Interior_VAB_HighBay_Platform`, `Interior_CrewSuitingAndWhiteRoom`, `Payload_OrionServiceAndSolar`, `GS_LiquidCryoStorageFarm`, `GS_SoundSuppressionWaterSkid`, `GS_CountdownClock_Monument`, `GS_AstroVan_CrewTransport`).
- **`build_working_rocket.py` (`NASA_WorkingRocket_And_LaunchPad.glb` + `launch_controller.gd`):**
  - Hierarchical vehicle + Mobile Launcher (`ML1_PlatformAndTower`, 3 hinged swing arms, `SLS_CoreStage` + `SLS_CorePlume`, separable `SLS_SRB_Left/Right` w/ independent `SLS_SRBPlume_Left/Right`, `SLS_ICPS_UpperStage`, `SLS_Orion_Spacecraft` w/ 4 hinged `Orion_SolarWing_0..3` panels, `SLS_LaunchAbortTower`, and `Pad_IgnitionSteamCloud`).
  - **Embedded 200-frame (`24 fps`) animation:** Swing arm retraction (`-78°`) -> pad deluge steam bloom -> core + SRB ignition -> vertical liftoff -> lateral SRB separation (with SRB plumes extinguishing on detach) + LAS jettison -> ICPS/Orion separation & 4× solar wing deployment.
  - Attach `tools/blender/NASASpaceCenter/launch_controller.gd` to the imported GLB root in Godot 4 (`Space` triggers launch / reset via `AnimationPlayer`).

### 11. Area 51 Complex & Working Underground Elevator (`tools/blender/Area51Complex/`)
- **`build_area51_characters.py` (`Area51_MilitaryAndScientists.glb`):** **12 characters** — 6 security/ops (`GateMP_Rifle`, `BaseCommander`, `HeavySpecOps` w/ quad-NVGs, `MIB_Agent`, `FlightDeckCrew`, `RadHazmatGuard`) and 6 lab/extraterrestrial entities (`LeadXenobiologist`, `QuantumPhysicist`, `CleanroomHazmatTech`, `CyberneticsEngineer`, `AlienGreySubject`, `AlienCommanderPod`).
- **`build_area51_surface.py` (`Area51_SurfaceComplex_And_Elevator.glb` + `elevator_controller.gd`):** `92×92m` Groom Lake compound (Mojave perimeter fence, Guard Gate barrier, spotlight towers, Admin/Barracks + Radar dome, `88m` Runway w/ **Janet 737** & stealth recon jet, **Hangar 18** housing a parked **TR-3B Astra**, Hangar 19, Humvees), concrete headhouse & cutaway blast shaft plunging from **`Z = 0` to `Z = -18.0m`**, and `Area51_WorkingElevatorCar` animated across Surface (`Z = 0.05`) -> Mid Security Check (`Z = -9.0`) -> Underground Arrival (`Z = -17.95`) in frames `1..160`. Attach `elevator_controller.gd` in Godot 4 and press **`E`** to ride between levels.
- **`build_area51_underground.py` (`Area51_UndergroundBunker.glb`):** Massive `62×56m` cutaway subterranean Sector-4 complex aligned at `(0, 0, -18.0)`: `Bunker_CentralHub_And_Airlock`, `Bunker_WingNW_SaucerBay` (Roswell saucer on hydraulic cradles + pulled reactor core), `Bunker_WingNE_XenobiologyLab` (6 glowing alien/crystal stasis pods + autopsy rig), `Bunker_WingSW_QuantumPortal` (rotating Stargate ring collider + anti-matter pylons), and `Bunker_WingSE_FutureTechVault` (Quantum AI servers, 2 Exo-Mechs, Hover Speeder, & Holo Star-Map War Table).
- **`build_area51_props.py` (`Area51_ScienceAndAlienProps.glb`):** **12 standalone modular props** (`Prop_StasisPod_Alien`, `Prop_QuantumPortalRing`, `Prop_ElectronMicroscopeBench`, `Prop_AutoDocBioBed`, `Prop_QuantumServerRack`, `Prop_HologramStarMapTable`, `Prop_GravityReactorCore`, `Prop_RecoveredUFO_Disk`, `Prop_TR3B_BlackTriangle`, `Prop_PrototypeExoMech`, `Prop_PlasmaWeaponRack`, `Prop_ContainmentArtifactCase`).

---

## Regenerating Any Pack Locally

Run any generator script from the repository root with Blender 5.3+:

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --factory-startup --python-exit-code 1 --python tools/blender/NASASpaceCenter/build_working_rocket.py
```

The script writes `<BundleName>.blend` and `<BundleName>.glb` inside the pack folder. Copy the desired `.glb` files (and any companion `.gd` controllers) into `data/` or a scene folder without `.gdignore` to import them into Godot 4.
