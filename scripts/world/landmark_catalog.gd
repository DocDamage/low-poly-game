extends RefCounted
# Exported by tools/import_landmarks.gd
const ENTRIES={
	"Eiffel": {
		"title": "Eiffel Tower",
		"event": "Ironwork light show",
		"tour": [
			"Riveted arches",
			"First deck",
			"Summit observatory"
		],
		"cost": 125000.0,
		"pop": 400.0,
		"group": "Wonders",
		"size": [
			160.289474487305,
			330.124206542969,
			160.0
		],
		"origin": [
			-0.0752639770507813,
			0.124198138713837,
			0.0
		]
	},
	"Khufu": {
		"title": "Great Pyramid of Giza",
		"event": "Desert stargazing",
		"tour": [
			"North entrance",
			"Grand Gallery",
			"King’s Chamber"
		],
		"cost": 98000.0,
		"pop": 350.0,
		"group": "Wonders",
		"size": [
			264.0,
			146.139999389648,
			264.0
		],
		"origin": [
			0.0,
			0.0,
			0.0
		]
	},
	"Colosseum": {
		"title": "Colosseum",
		"event": "Arena concert",
		"tour": [
			"East arcade",
			"Arena floor",
			"Upper ring"
		],
		"cost": 115000.0,
		"pop": 350.0,
		"group": "Wonders",
		"size": [
			212.0,
			48.3500022888184,
			180.0
		],
		"origin": [
			0.0,
			0.0,
			0.0
		]
	},
	"Taj": {
		"title": "Taj Mahal",
		"event": "Garden illumination",
		"tour": [
			"Great gate",
			"Reflection pool",
			"Marble terrace"
		],
		"cost": 160000.0,
		"pop": 550.0,
		"group": "Wonders",
		"size": [
			306.0,
			77.0,
			576.0
		],
		"origin": [
			0.0,
			0.0,
			0.0
		]
	},
	"Westminster": {
		"title": "Palace of Westminster",
		"event": "Public debate",
		"tour": [
			"Westminster Hall",
			"Commons chamber",
			"Clock gallery"
		],
		"cost": 142000.0,
		"pop": 500.0,
		"group": "Wonders",
		"size": [
			292.289489746094,
			103.0,
			128.0
		],
		"origin": [
			-0.0752716064453125,
			0.0,
			0.0
		]
	},
	"Pisa": {
		"title": "Leaning Tower of Pisa",
		"event": "Bell recital",
		"tour": [
			"Base arcade",
			"Spiral stair",
			"Bell chamber"
		],
		"cost": 45000.0,
		"pop": 150.0,
		"group": "Wonders",
		"size": [
			46.2894744873047,
			55.5617980957031,
			46.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Arc": {
		"title": "Arc de Triomphe",
		"event": "Ceremonial parade",
		"tour": [
			"Relief court",
			"Attic gallery",
			"Roof terrace"
		],
		"cost": 52000.0,
		"pop": 200.0,
		"group": "Wonders",
		"size": [
			76.2894744873047,
			50.0,
			65.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Parthenon": {
		"title": "Parthenon",
		"event": "Acropolis lecture",
		"tour": [
			"East pediment",
			"Outer colonnade",
			"Sanctuary"
		],
		"cost": 55000.0,
		"pop": 200.0,
		"group": "Wonders",
		"size": [
			56.2894744873047,
			18.1000003814697,
			92.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Kukulkan": {
		"title": "Temple of Kukulcán",
		"event": "Equinox gathering",
		"tour": [
			"North staircase",
			"Nine terraces",
			"Summit temple"
		],
		"cost": 39000.0,
		"pop": 150.0,
		"group": "Wonders",
		"size": [
			82.2894744873047,
			30.1499996185303,
			82.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Stonecircle": {
		"title": "Stonehenge",
		"event": "Solstice walk",
		"tour": [
			"Earth bank",
			"Sarsen ring",
			"Trilithon horseshoe"
		],
		"cost": 22000.0,
		"pop": 75.0,
		"group": "Wonders",
		"size": [
			122.0,
			7.69999980926514,
			122.0
		],
		"origin": [
			0.0,
			0.0,
			0.0
		]
	},
	"Burj": {
		"title": "Burj Khalifa",
		"event": "Skyline gala",
		"tour": [
			"Y-shaped podium",
			"Sky lobby",
			"Cloud terrace"
		],
		"cost": 245000.0,
		"pop": 750.0,
		"group": "Wonders",
		"size": [
			190.289474487305,
			828.00830078125,
			190.0
		],
		"origin": [
			-0.0752639770507813,
			0.008324452675879,
			0.0
		]
	},
	"Sydney": {
		"title": "Sydney Opera House",
		"event": "Harbour opera",
		"tour": [
			"Monumental steps",
			"Shell walk",
			"Concert hall"
		],
		"cost": 135000.0,
		"pop": 450.0,
		"group": "Wonders",
		"size": [
			140.0,
			66.1554870605469,
			204.0
		],
		"origin": [
			0.0,
			0.0,
			0.0
		]
	},
	"Capitol": {
		"title": "Grand City Hall",
		"event": "Citizen assembly",
		"tour": [
			"Council steps",
			"Rotunda",
			"Council chamber"
		],
		"cost": 48000.0,
		"pop": 120.0,
		"group": "City landmarks",
		"size": [
			108.289474487305,
			45.0,
			76.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Lyric": {
		"title": "Lyric Concert Hall",
		"event": "Symphony night",
		"tour": [
			"Brass foyer",
			"Orchestra pit",
			"Upper circle"
		],
		"cost": 61000.0,
		"pop": 175.0,
		"group": "City landmarks",
		"size": [
			114.289474487305,
			31.2000007629395,
			88.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"GrandTerminal": {
		"title": "Central Terminal",
		"event": "Heritage train day",
		"tour": [
			"Clock entrance",
			"Ticket arcade",
			"Glass train shed"
		],
		"cost": 85000.0,
		"pop": 225.0,
		"group": "City landmarks",
		"size": [
			142.289474487305,
			46.0,
			214.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Quad": {
		"title": "Founders University",
		"event": "Graduation day",
		"tour": [
			"College green",
			"Great hall",
			"Faculty library"
		],
		"cost": 110000.0,
		"pop": 325.0,
		"group": "City landmarks",
		"size": [
			190.289474487305,
			52.0,
			146.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Medical": {
		"title": "Harbour Medical Centre",
		"event": "Community health fair",
		"tour": [
			"Admissions",
			"Teaching ward",
			"Helipad gallery"
		],
		"cost": 93000.0,
		"pop": 240.0,
		"group": "City landmarks",
		"size": [
			145.289474487305,
			50.1399993896484,
			112.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Stacks": {
		"title": "Civic Library",
		"event": "Book festival",
		"tour": [
			"Book return",
			"Reading gallery",
			"Rare books room"
		],
		"cost": 31000.0,
		"pop": 75.0,
		"group": "City landmarks",
		"size": [
			94.2894744873047,
			26.8500003814697,
			76.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Orbit": {
		"title": "Orbital Research Institute",
		"event": "Telescope night",
		"tour": [
			"Signal garden",
			"Control room",
			"Telescope dome"
		],
		"cost": 76000.0,
		"pop": 275.0,
		"group": "City landmarks",
		"size": [
			126.289474487305,
			38.3459320068359,
			116.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Bowl": {
		"title": "Metropolitan Stadium",
		"event": "Championship final",
		"tour": [
			"Players’ gate",
			"Pitch gallery",
			"Press box"
		],
		"cost": 135000.0,
		"pop": 500.0,
		"group": "City landmarks",
		"size": [
			216.0,
			35.2536888122559,
			184.0
		],
		"origin": [
			0.0,
			0.0,
			0.0
		]
	},
	"Regent": {
		"title": "Regent Grand Hotel",
		"event": "Rooftop gala",
		"tour": [
			"Porte cochère",
			"Ballroom",
			"Sky bar"
		],
		"cost": 79000.0,
		"pop": 250.0,
		"group": "City landmarks",
		"size": [
			104.289474487305,
			91.0,
			92.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Beacon": {
		"title": "Beacon Observation Tower",
		"event": "Sunset viewing",
		"tour": [
			"Lift lobby",
			"Panorama deck",
			"Sky lounge"
		],
		"cost": 67000.0,
		"pop": 200.0,
		"group": "City landmarks",
		"size": [
			90.2894744873047,
			220.0,
			90.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"GlassGarden": {
		"title": "Royal Conservatory",
		"event": "Orchid exhibition",
		"tour": [
			"Palm house",
			"Cloud forest",
			"Orchid pavilion"
		],
		"cost": 42000.0,
		"pop": 100.0,
		"group": "City landmarks",
		"size": [
			130.289474487305,
			43.0,
			100.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Lagoon": {
		"title": "Blue Lagoon Aquarium",
		"event": "Reef discovery",
		"tour": [
			"Tidal pools",
			"Ocean tunnel",
			"Coral nursery"
		],
		"cost": 53000.0,
		"pop": 150.0,
		"group": "City landmarks",
		"size": [
			142.289474487305,
			27.0,
			89.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Pantheon": {
		"title": "Pantheon of Rome",
		"event": "Oculus concert",
		"tour": [
			"Portico",
			"Rotunda",
			"High altar"
		],
		"cost": 65000.0,
		"pop": 175.0,
		"group": "Wonders",
		"size": [
			78.2894744873047,
			43.2000007629395,
			96.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Petra": {
		"title": "Petra Treasury",
		"event": "Canyon lantern night",
		"tour": [
			"Rock portico",
			"Inner hall",
			"Carved chamber"
		],
		"cost": 58000.0,
		"pop": 160.0,
		"group": "Wonders",
		"size": [
			92.0,
			36.6500015258789,
			48.0
		],
		"origin": [
			0.0,
			0.0,
			0.0
		]
	},
	"Sophia": {
		"title": "Hagia Sophia",
		"event": "Mosaic evenings",
		"tour": [
			"Narthex",
			"Great dome",
			"Upper gallery"
		],
		"cost": 128000.0,
		"pop": 420.0,
		"group": "Wonders",
		"size": [
			155.289474487305,
			68.0,
			142.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Duomo": {
		"title": "Florence Cathedral",
		"event": "Choir festival",
		"tour": [
			"Marble nave",
			"Choir",
			"Lantern lookout"
		],
		"cost": 119000.0,
		"pop": 410.0,
		"group": "Wonders",
		"size": [
			92.2894744873047,
			80.0,
			99.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Harvest": {
		"title": "Hall of Prayer for Good Harvests",
		"event": "Harvest procession",
		"tour": [
			"Circular terrace",
			"Dragon pillars",
			"Painted vault"
		],
		"cost": 74000.0,
		"pop": 200.0,
		"group": "Wonders",
		"size": [
			144.289474487305,
			45.0,
			140.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Himeji": {
		"title": "Himeji Castle",
		"event": "Cherry blossom court",
		"tour": [
			"Stone gate",
			"Timber keep",
			"White heron lookout"
		],
		"cost": 96000.0,
		"pop": 290.0,
		"group": "Wonders",
		"size": [
			129.289474487305,
			50.0,
			115.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Wall": {
		"title": "Great Wall • Mountain Pass",
		"event": "Beacon relay",
		"tour": [
			"West watchtower",
			"Rampart",
			"East watchtower"
		],
		"cost": 91000.0,
		"pop": 260.0,
		"group": "Wonders",
		"size": [
			294.0,
			23.0,
			69.0
		],
		"origin": [
			0.0,
			0.0,
			0.0
		]
	},
	"Taipei": {
		"title": "Taipei 101",
		"event": "Sky lantern gala",
		"tour": [
			"Bamboo lobby",
			"Damper hall",
			"Skyline deck"
		],
		"cost": 190000.0,
		"pop": 650.0,
		"group": "Wonders",
		"size": [
			95.2894744873047,
			508.0,
			95.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Empire": {
		"title": "Empire State Building",
		"event": "Deco lights",
		"tour": [
			"Deco lobby",
			"Office suites",
			"Observation terrace"
		],
		"cost": 164000.0,
		"pop": 560.0,
		"group": "Wonders",
		"size": [
			112.289474487305,
			443.0,
			89.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Louvre": {
		"title": "Louvre Courtyard",
		"event": "Art after dark",
		"tour": [
			"Glass pyramid",
			"Sculpture court",
			"Painting salons"
		],
		"cost": 154000.0,
		"pop": 490.0,
		"group": "Wonders",
		"size": [
			175.289474487305,
			32.0,
			159.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Gate": {
		"title": "Brandenburg Gate",
		"event": "Unity procession",
		"tour": [
			"Guardhouse",
			"Column walk",
			"East pavilion"
		],
		"cost": 38000.0,
		"pop": 110.0,
		"group": "Wonders",
		"size": [
			118.289474487305,
			29.1581134796143,
			75.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Pagoda": {
		"title": "Five Storey Pagoda",
		"event": "Lantern ascent",
		"tour": [
			"Temple threshold",
			"Central pillar",
			"Eaves balcony"
		],
		"cost": 57000.0,
		"pop": 160.0,
		"group": "Wonders",
		"size": [
			118.289474487305,
			74.0,
			126.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Cosmos": {
		"title": "Meridian Planetarium",
		"event": "Meteor night",
		"tour": [
			"Solar promenade",
			"Projection dome",
			"Star terrace"
		],
		"cost": 56000.0,
		"pop": 165.0,
		"group": "City landmarks",
		"size": [
			104.289474487305,
			38.0,
			90.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Baths": {
		"title": "Azure Thermal Baths",
		"event": "Steam evening",
		"tour": [
			"Changing hall",
			"Hot pools",
			"Cooling court"
		],
		"cost": 49000.0,
		"pop": 140.0,
		"group": "City landmarks",
		"size": [
			100.289474487305,
			20.0,
			90.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Market": {
		"title": "Old Exchange Market",
		"event": "Harvest fair",
		"tour": [
			"Fruit hall",
			"Spice aisle",
			"Food court"
		],
		"cost": 35000.0,
		"pop": 100.0,
		"group": "City landmarks",
		"size": [
			115.289474487305,
			20.0,
			97.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"RailHall": {
		"title": "National Railway Museum",
		"event": "Steam festival",
		"tour": [
			"Ticket office",
			"Engine shed",
			"Signal room"
		],
		"cost": 64000.0,
		"pop": 190.0,
		"group": "City landmarks",
		"size": [
			122.289474487305,
			25.0,
			179.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Forma": {
		"title": "Forma Modern Art Centre",
		"event": "Open studios",
		"tour": [
			"Sunken lobby",
			"Colour rooms",
			"Sculpture roof"
		],
		"cost": 59000.0,
		"pop": 165.0,
		"group": "City landmarks",
		"size": [
			123.289474487305,
			39.0,
			110.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Works": {
		"title": "Riverside Maker Foundry",
		"event": "Invention fair",
		"tour": [
			"Assembly hall",
			"Machine shop",
			"Design loft"
		],
		"cost": 45000.0,
		"pop": 125.0,
		"group": "City landmarks",
		"size": [
			108.289474487305,
			52.0,
			96.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Twist": {
		"title": "Helix Residences",
		"event": "Open homes",
		"tour": [
			"Garden lobby",
			"Apartments",
			"Sky garden"
		],
		"cost": 122000.0,
		"pop": 410.0,
		"group": "City landmarks",
		"size": [
			77.2894744873047,
			160.279998779297,
			78.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Sun": {
		"title": "Sunflower Palace",
		"event": "Golden masquerade",
		"tour": [
			"Reception court",
			"Throne room",
			"Banquet wing"
		],
		"cost": 107000.0,
		"pop": 345.0,
		"group": "City landmarks",
		"size": [
			101.289474487305,
			55.0,
			103.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Justice": {
		"title": "High Court of Justice",
		"event": "Mock trial",
		"tour": [
			"Hall of justice",
			"Courtroom",
			"Judges’ library"
		],
		"cost": 43000.0,
		"pop": 120.0,
		"group": "City landmarks",
		"size": [
			96.2894744873047,
			47.0,
			87.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Ice": {
		"title": "Glacier Ice Arena",
		"event": "Winter games",
		"tour": [
			"Skate hire",
			"Ice rink",
			"Club lounge"
		],
		"cost": 86000.0,
		"pop": 245.0,
		"group": "City landmarks",
		"size": [
			154.289474487305,
			29.8632488250732,
			121.0
		],
		"origin": [
			-0.0752639770507813,
			0.566847920417786,
			0.0
		]
	},
	"Flight": {
		"title": "Pioneer Aviation Hall",
		"event": "Flight expo",
		"tour": [
			"Arrivals",
			"Aircraft hangar",
			"Control gallery"
		],
		"cost": 95000.0,
		"pop": 275.0,
		"group": "City landmarks",
		"size": [
			150.289474487305,
			43.3677597045898,
			136.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Oasis": {
		"title": "Hanging Gardens Hotel",
		"event": "Rooftop picnic",
		"tour": [
			"Water garden",
			"Garden suites",
			"Palm terrace"
		],
		"cost": 112000.0,
		"pop": 375.0,
		"group": "City landmarks",
		"size": [
			117.289474487305,
			51.0,
			105.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"SteamWorks": {
		"title": "Watt a Steal • Steam Station",
		"event": "Power hour",
		"tour": [
			"Boiler hall",
			"Generator row",
			"Dispatch"
		],
		"cost": 92000.0,
		"pop": 160.0,
		"group": "Power",
		"output": 1280.0,
		"care": 0.0,
		"demand": 0.0,
		"size": [
			158.289474487305,
			82.0,
			116.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"GasWorks": {
		"title": "Gas You Later • Combined Cycle",
		"event": "Grid open house",
		"tour": [
			"Turbine hall",
			"Heat recovery",
			"Controls"
		],
		"cost": 74000.0,
		"pop": 125.0,
		"group": "Power",
		"output": 960.0,
		"care": 0.0,
		"demand": 0.0,
		"size": [
			119.289474487305,
			39.0,
			97.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Fission": {
		"title": "Nucleus of Attention • Atomic Energy",
		"event": "Science weekend",
		"tour": [
			"Visitor concourse",
			"Energy theatre",
			"Viewing lounge"
		],
		"cost": 219000.0,
		"pop": 650.0,
		"group": "Power",
		"output": 3200.0,
		"care": 0.0,
		"demand": 0.0,
		"size": [
			159.289474487305,
			56.1699981689453,
			133.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Geo": {
		"title": "Deep Heat • Geothermal Works",
		"event": "Hot springs day",
		"tour": [
			"Geology hall",
			"Steam engines",
			"Control loft"
		],
		"cost": 81000.0,
		"pop": 170.0,
		"group": "Power",
		"output": 800.0,
		"care": 0.0,
		"demand": 0.0,
		"size": [
			110.289474487305,
			23.0,
			97.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"SunFarm": {
		"title": "Ray of Pay • Solar Farm",
		"event": "Sun festival",
		"tour": [
			"Panel walk",
			"Inverters",
			"Battery shed"
		],
		"cost": 38000.0,
		"pop": 75.0,
		"group": "Power",
		"output": 640.0,
		"care": 0.0,
		"demand": 0.0,
		"size": [
			178.0,
			5.65000009536743,
			126.0
		],
		"origin": [
			0.0,
			0.0,
			0.0
		]
	},
	"SunCharge": {
		"title": "Park & Spark • Solar Carports",
		"event": "Electric rally",
		"tour": [
			"Charging plaza",
			"Solar canopy",
			"Storage"
		],
		"cost": 18000.0,
		"pop": 40.0,
		"group": "Power",
		"output": 240.0,
		"care": 0.0,
		"demand": 0.0,
		"size": [
			88.2894744873047,
			7.65000009536743,
			71.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Breeze": {
		"title": "Fan Club • Wind Farm",
		"event": "Kite weekend",
		"tour": [
			"Tower base",
			"Rotor workshop",
			"Viewpoint"
		],
		"cost": 58000.0,
		"pop": 95.0,
		"group": "Power",
		"output": 720.0,
		"care": 0.0,
		"demand": 0.0,
		"size": [
			226.0,
			96.3101806640625,
			128.0
		],
		"origin": [
			0.0,
			0.0,
			0.0
		]
	},
	"HelixWind": {
		"title": "Twist & Shout • Wind Works",
		"event": "Breeze lab",
		"tour": [
			"Wind gallery",
			"Drive trains",
			"Roof turbines"
		],
		"cost": 29000.0,
		"pop": 60.0,
		"group": "Power",
		"output": 400.0,
		"care": 0.0,
		"demand": 0.0,
		"size": [
			108.289474487305,
			38.0,
			86.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Hydro": {
		"title": "Dam Good • Hydroelectric Station",
		"event": "River day",
		"tour": [
			"Intake hall",
			"Turbines",
			"Crest walk"
		],
		"cost": 139000.0,
		"pop": 300.0,
		"group": "Power",
		"output": 1760.0,
		"care": 0.0,
		"demand": 0.0,
		"size": [
			193.0,
			34.5425186157227,
			129.0
		],
		"origin": [
			0.0,
			0.542518794536591,
			0.0
		]
	},
	"Tide": {
		"title": "Current Affairs • Tidal Array",
		"event": "Tide watch",
		"tour": [
			"Wave hall",
			"Generator gallery",
			"Sea deck"
		],
		"cost": 72000.0,
		"pop": 145.0,
		"group": "Power",
		"output": 880.0,
		"care": 0.0,
		"demand": 0.0,
		"size": [
			154.0,
			14.0,
			92.0
		],
		"origin": [
			0.0,
			0.0000000205443519973869,
			0.0
		]
	},
	"Cache": {
		"title": "Cache Me Outside • Cloud Campus",
		"event": "Cloud open day",
		"tour": [
			"Network operations",
			"Server racks",
			"Cooling plant"
		],
		"cost": 67000.0,
		"pop": 140.0,
		"group": "Data & Tech",
		"output": 0.0,
		"care": 0.0,
		"demand": 300.0,
		"size": [
			168.289474487305,
			17.4400005340576,
			128.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Byte": {
		"title": "Byte Me • Compute Centre",
		"event": "Cloud open day",
		"tour": [
			"Network operations",
			"Server racks",
			"Cooling plant"
		],
		"cost": 90000.0,
		"pop": 205.0,
		"group": "Data & Tech",
		"output": 0.0,
		"care": 0.0,
		"demand": 520.0,
		"size": [
			168.289474487305,
			23.4400005340576,
			128.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Frost": {
		"title": "Cold Storage • Data Vault",
		"event": "Cloud open day",
		"tour": [
			"Network operations",
			"Server racks",
			"Cooling plant"
		],
		"cost": 113000.0,
		"pop": 270.0,
		"group": "Data & Tech",
		"output": 0.0,
		"care": 0.0,
		"demand": 210.0,
		"size": [
			168.289474487305,
			29.4400005340576,
			128.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Pear": {
		"title": "Pear Park • The Fruit Loop",
		"event": "Product reveal",
		"tour": [
			"Orchard",
			"Design studios",
			"Keynote theatre"
		],
		"cost": 165000.0,
		"pop": 470.0,
		"group": "Data & Tech",
		"output": 0.0,
		"care": 0.0,
		"demand": 80.0,
		"size": [
			206.289474487305,
			19.5200004577637,
			194.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Gaggle": {
		"title": "Gaggleplex • Search Labs",
		"event": "Search party",
		"tour": [
			"Innovation lobby",
			"Search labs",
			"Skybridge"
		],
		"cost": 133000.0,
		"pop": 350.0,
		"group": "Data & Tech",
		"output": 0.0,
		"care": 0.0,
		"demand": 110.0,
		"size": [
			173.289474487305,
			31.0,
			122.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Macro": {
		"title": "MacroHard • Window Works",
		"event": "Patch Tuesday",
		"tour": [
			"Window court",
			"Software studio",
			"Systems lab"
		],
		"cost": 125000.0,
		"pop": 330.0,
		"group": "Data & Tech",
		"output": 0.0,
		"care": 0.0,
		"demand": 95.0,
		"size": [
			167.289474487305,
			25.0,
			148.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Mehta": {
		"title": "Mehta • Infinite Scroll Labs",
		"event": "Virtual open house",
		"tour": [
			"Social lounge",
			"Reality lab",
			"Garden loop"
		],
		"cost": 112000.0,
		"pop": 325.0,
		"group": "Data & Tech",
		"output": 0.0,
		"care": 0.0,
		"demand": 105.0,
		"size": [
			169.289474487305,
			19.7399997711182,
			116.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Amazing": {
		"title": "Amazing • Same Day Spheres",
		"event": "Prime time",
		"tour": [
			"Rainforest",
			"Robotics floor",
			"Cloud suite"
		],
		"cost": 141000.0,
		"pop": 365.0,
		"group": "Data & Tech",
		"output": 0.0,
		"care": 0.0,
		"demand": 150.0,
		"size": [
			159.289474487305,
			42.1526985168457,
			131.0
		],
		"origin": [
			-0.0752639770507813,
			0.0270433090627193,
			0.0
		]
	},
	"Envy": {
		"title": "EnvyDia • Silicon Valley",
		"event": "Pixel expo",
		"tour": [
			"Chip gallery",
			"Rendering lab",
			"Compute hall"
		],
		"cost": 148000.0,
		"pop": 390.0,
		"group": "Data & Tech",
		"output": 0.0,
		"care": 0.0,
		"demand": 280.0,
		"size": [
			148.289474487305,
			36.0,
			113.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"TestLa": {
		"title": "Test La • Giga Workshop",
		"event": "Electric showcase",
		"tour": [
			"Design office",
			"Assembly line",
			"Battery lab"
		],
		"cost": 102000.0,
		"pop": 280.0,
		"group": "Data & Tech",
		"output": 0.0,
		"care": 0.0,
		"demand": 125.0,
		"size": [
			195.289474487305,
			25.0,
			132.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Pulse": {
		"title": "Heart & Sole • Cardiac Institute",
		"event": "Community health day",
		"tour": [
			"Admissions",
			"Cardiac ward",
			"Heart lab"
		],
		"cost": 86000.0,
		"pop": 170.0,
		"group": "Medical",
		"output": 0.0,
		"care": 1200.0,
		"demand": 0.0,
		"size": [
			156.289474487305,
			43.6500015258789,
			132.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Kids": {
		"title": "Small Wonders • Children’s Hospital",
		"event": "Community health day",
		"tour": [
			"Play atrium",
			"Children’s ward",
			"Family suites"
		],
		"cost": 97000.0,
		"pop": 205.0,
		"group": "Medical",
		"output": 0.0,
		"care": 1000.0,
		"demand": 0.0,
		"size": [
			156.289474487305,
			28.6499996185303,
			132.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Neuro": {
		"title": "Brain Trust • Neuroscience Campus",
		"event": "Community health day",
		"tour": [
			"Diagnostics",
			"Research ward",
			"Neuro lab"
		],
		"cost": 108000.0,
		"pop": 240.0,
		"group": "Medical",
		"output": 0.0,
		"care": 1400.0,
		"demand": 0.0,
		"size": [
			156.289474487305,
			61.6500015258789,
			132.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Recovery": {
		"title": "Joint Venture • Rehab Gardens",
		"event": "Community health day",
		"tour": [
			"Garden walk",
			"Therapy rooms",
			"Recovery suites"
		],
		"cost": 119000.0,
		"pop": 275.0,
		"group": "Medical",
		"output": 0.0,
		"care": 900.0,
		"demand": 0.0,
		"size": [
			156.289474487305,
			22.6499996185303,
			132.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Fossil": {
		"title": "Deep Time Museum",
		"event": "Night at the dig",
		"tour": [
			"Giants of the Mesozoic",
			"Ancient oceans",
			"Lost mammals"
		],
		"cost": 69000.0,
		"pop": 175.0,
		"group": "City landmarks",
		"size": [
			72.0,
			39.7110900878906,
			90.0
		],
		"origin": [
			0.0,
			0.0,
			0.0
		]
	},
	"Pearl": {
		"title": "The Neon Pearl",
		"event": "Orbital premiere",
		"tour": [
			"Ticket atrium",
			"Immersion bowl",
			"Projection gallery"
		],
		"cost": 155000.0,
		"pop": 200.0,
		"group": "City landmarks",
		"size": [
			142.0,
			100.0,
			140.0
		],
		"origin": [
			0.0,
			0.0,
			0.0
		]
	},
	"Mile": {
		"title": "Mirage Mile",
		"event": "Midnight buskers",
		"tour": [
			"Neon gate",
			"Ribbon of light",
			"Street stage"
		],
		"cost": 85000.0,
		"pop": 200.0,
		"group": "City landmarks",
		"size": [
			52.0,
			21.8097496032715,
			134.0
		],
		"origin": [
			0.0,
			0.0,
			0.0
		]
	},
	"Flush": {
		"title": "Royal Flush Club",
		"event": "Swing night",
		"tour": [
			"Reel hall",
			"Roulette salon",
			"Show lounge"
		],
		"cost": 73000.0,
		"pop": 200.0,
		"group": "City landmarks",
		"size": [
			84.2894744873047,
			26.6499996185303,
			74.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Cactus": {
		"title": "Lucky Succulent",
		"event": "Desert lights",
		"tour": [
			"Reel hall",
			"Roulette salon",
			"Show lounge"
		],
		"cost": 81000.0,
		"pop": 200.0,
		"group": "City landmarks",
		"size": [
			84.2894744873047,
			28.0,
			74.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	},
	"Dice": {
		"title": "Paradice Palace",
		"event": "High roller revue",
		"tour": [
			"Reel hall",
			"Roulette salon",
			"Show lounge"
		],
		"cost": 89000.0,
		"pop": 200.0,
		"group": "City landmarks",
		"size": [
			84.2894744873047,
			28.0,
			74.0
		],
		"origin": [
			-0.0752639770507813,
			0.0,
			0.0
		]
	}
}
