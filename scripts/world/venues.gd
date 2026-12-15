extends RefCounted
## Asset names stay descriptive in the editor. A shop's public identity is
## stored separately so changing land use never changes asset matching.
const BRANDS:={
	"Dispensary":["Fern & Fog","Luna Leaf","Mesa Botanics"],
	"Sushi":["Rolls Royce Sushi","Sushi & the City","Maki Donald's","Wasabi Express","Nobuoy","Yo Roll","Sashimi Hendrix","Itsu Good","Benihana Banana","Soy Division"],
	"Burgers":["Burger Earl","McDoodles","Five Guise","Shake Shed","In & Doubt","Whatabun","Jack in the Buns","White Sandcastle","Wendy's Cousin","Hardly's"],
	"Noodles":["Panda Local","Wok of America","Ramen Holiday","Pei Maybe","Wagamama Mia","Pho Ever 21","Noodle & Coaster","Wok This Way","Ramen Empire","Cup o' Dudes"],
	"Coffee":["Starbuoys","Costa Lot Coffee","Bean & Jerry's","Peet Moss","Caribrew","Tim Hortensia","Caffe Nearly","Dutch Brews","Blue Kettle","Pret a Latte"],
	"Bakery":["Paneara Bread","Bread Bath & Beyond","The Rolling Scones","Au Bon Bun","Cinnabunions","Nothing Bundt Crumbs","Knead for Speed","Paris Baguess","Flour Rangers","Baker's Dozen Plus"],
	"Donuts":["Dunkin' Dodos","Crispy Crime","Glazed & Confused","Shipley Do-Nots","Duck Doodles","Honey Dew Over","Mister Doughnutty","Voodoo Dough","Tim Holes","Krispy Kelp"],
	"Ice cream":["Baskin Puffins","Dairy Duchess","Cold Boulder","Ben & Dairy","Häagen Docks","Salt & Shovel","Carve Well","Blue Bunny Slopes","Friendly-ish","Soft Serve Safari"],
	"Pizza":["Domino Effect","Pizza Yurt","Little Czar's","Papa Yawns","Pizza Express-ish","Chuck E. Cheesecloth","Round Stable","Sbarrow","California Pizza Kitten","Marco Polo Pizza"],
	"Market":["Trader Moe's","Whole Paycheck","CostCoast","Wailmart","Tarjay","Smallgreens","Seven-Eleventeen","Safeway-ish","Publix Opinion","Lidless","Aisle Di","Kroger Coast"],
	"Boutique":["The Gasp","Forever 22","Old Gravy","H & Emu","Banana Public","Zebra","The North Farce","Unicloak","American Beagle","Urban Outfibs","Ross Dress for Stress"],
	"Electronics":["Best Byte","Circuit Village","The Pear Store","Radio Shackles","Micro Centerfold","Fry's & Chips","Sam Sunglasses","Bose & Arrows","Neweggplant","Geek Squid"],
	"Florist":["Blooming Deals","Petal Express","1-800-FLORETS","ProFlours","Edible Derangements","Petal Republic","Bouquet of America","Teleflora Borealis","FTDelivery","Bloom Depot"],
	"Pet shop":["PawSmart","PetCoast","Chewie's","BarkBox Office","Pet Supplies Minus","Petlandia","Paw Depot","FetchEx","Pets at Foam","Mud Baywatch"],
	"Pharmacy":["Sea Vee S","Whalegreens","Rite Tide","Bootstraps","Shoppers Rug Mart","Capsule Coast","Pill Pack Rat","Drugstore Dot Calm","Vitamin Sea Shoppe","GoodRxcept"],
	"Laundry":["Spin Depot","Wash & Unfold","Suds R Us","Spin Cycle City","Tide Clean-ish","Speed Duchess","Mr Clean Socks","WashMart","Lather Republic","Dry Times"],
	"Warehouse":["FedUp","Parcel Force One","U-P-Sea","Amazone Prime","DHLater","Ship Happens","Royal Snail","Parcel Postpone","Box Depot","Cargo Cult Club","Prime Rib Logistics"],
	"Office":["Macrosoft","Gaggle","Dunder Minnow","InstaClam","Netfish","Facebrook","Yelp Wanted","Twiddler","LinkedOut","SpotiFly","DropCrate","AdoBee"],
	"Bank":["Goldman Snacks","Bank of A-meri-cod","Wells Cargo","Chase Your Tail","CitiBarn","Capital Fun","US Bancake","Barclayside","TD Garden Hose","Credit Where Due"],
	"Workshop":["The Foam Depot","Ace Hardwear","AutoZoned","NAPA Time","Pep Buoys","O'Really Auto","Jiffy Lube-ish","Lowe Tide","Harbor Fright","Midas Touchup"],
	"Farm":["John Deerly","Old MacData","Green Gigantic","Dole Drums","Del Mountain","Ocean Spritz","Green Thumb Mills","Quaker Goats","Earthbound Charm","MorningStarfish"],
	"Fishery":["Bass Pro Docks","CodCo","Long John Slivers","Chicken of the Pier","StarKissed","Bumble Bay","Gorton's Cousin","Mrs Pollock","Captain Deep Sea","Sea's Candy"],
	"Hotel":["Holiday Finn","Motel Seven","Hilton Headwind","Marry Yacht","Four Seasonings","Hyatt Tide","Comfort Fin","Best Eastern","Days Out","Ritz Cracker Inn"],
	"Cinema":["IMin","Regal Seagull","AMC Ya Later","Cinemarq","Alamo Drafty House","Vue Again","Showcase Closed","Fandango Tango","Odeon and On"],
	"Arcade":["Dave & Blisters","GameStall","Chuck E. Quiche","Main Eventual","Round Two","Barcadia Bay","Insert Coinstar","Game OverStop","Nickelodeonion","Fun Depot"],
	"Station":["AmTrick","Railbnb","Grand Central-ish","Union Vacation","Greyhoundstooth","EuroStarfish","Metro Gnome","Virgin Tracks","Trainspot"],
	"Gym":["Planet Fitted","Goldfish Gym","Anytime Sitness","Orange Theory Test","Crunch Time","LA Witness","Equinoxious","24 Hour Naptime","SoulTricycle"],
	"Power":["General Eel-ectric","Watts Up","Duke Entropy","Con Edible","National Griddle","Pacific Gas & Eel","Energizer Bay","Shell Shocked","British Grass"],
	"Water":["Aqua Fina-ish","Evian Flow","Perrier Pressure","Fiji Business","Smartish Water","Nestle Splashdown","Aqueduct Tape","Liquid Death Valley","Poland Sprung"],
	"Waste":["Waste Mismanagement","Bin There","Republic Disservices","Clean Harborside","Rumpke Stiltskin","Waste Connections Lost","Casella Bella","Glad Bags & Co","Hefty Lefty"],
	"Fuel":["Shellfish","Exxoff","Sea Pea","Chevron & On","Texaco Taco","Moby Oil","Gulp","Circle Kayak","Speedaway","Sunoco Loco"],
	"Bookshop":["Barnes & Fables","Books a Billion","Half Plot Books","Waterstones Throw","Page Turner Classic","Amazon Raintexts"],
	"Record shop":["Tower Wreckords","Vinyl Countdown","SoundCloud Nine","HMSea","Virgin Megachords","Spotify Offline"],
	"Photo studio":["Koduck","Shutterflea","Polaroid Rage","Snapfishy","Nikon Artist","Canon Fodder"],
	"Art gallery":["Tate Slightly Modern","Mo' Ma","The Glouvre","Getty Imagesque","Guggenhome","Saatchi & Sketchy"],
	"Kitchenware":["Williams So-Nom-Nom","Sur La Ladle","Crate & Bagel","Pottery Pan","Bed Bath & Broil","Kitchen Aide"],
	"Furniture":["Idea Furniture","La-Z-Buoy","Ashley Homely","West Elbow","Rooms to Row","Wayfair Enough"],
	"Game store":["GameSlop","EB Eclectronics","Steam Room","GOGgles","Epic Gains","PlayStash"],
	"Garden centre":["The Gnome Depot","Lowe's & Grows","Miracle Slow","Burpee Seeds Please","Plant Parenthood","Whole Roots"],
	"Salon":["Great Snips","Supercutbacks","Sport Splits","Fantastic Scissors","Hair Cuttersea","Paul Mismatch"],
	"Appliances":["Sears & Cheers","Whirlpond","General Eclectic","Maytag Along","Dyson Spheres","KitchenAid Band"],
	"Radio studio":["Siriusly FM","iHeart Static","BBC Side","NPRhapsody","Clear Canal","Radio Ga GaGa"],
	"Sleep shop":["Mattress Firmish","Sleep Lumber","Casper the Mattress","Purple Haze Beds","Tempur Pedal","Tuft & Knead"],
	"Baby shop":["Babies Arrr Us","Buy Buy Maybe","The Children's Plaice","Carter's Tots","Tiny Gap","Mother Scare"],
	"Home cinema":["Dolby Surroundings","Sonos and Daughters","Bang & Olives","Bose Coast","Sony Side Up","Vizio Vision"],
	"Spa":["Massage Envy Me","Hand & Sand","Bath & Bodysurf","Blissfully Late","Bath Bomb Bay","Lush Hour"],
	"Trophies":["Things Misremembered","Crown Awords","Trophy Depot","Medal of Humor","Academy Rewards","Oscar's Shelf"],
	"Design studio":["SketchUp Late","AutoCadillac","Figma Leaf","Canvasty","InDesignated","Pixel & Mortar"],
	"Yoga":["Lululemonade","CorePower Nap","YogaSix Pack","Downward Dock","Stretch Lab Rat","Alo There"],
	"Computer repair":["Genius Sandbar","iFix-ish","U Break We Guess","Nerd Herdware","Ctrl Alt Deli","Byte Squad"],
	"Coffee gear":["Nespresslow","Breville & Hyde","Mr Coffeeshop","KeuRigged","DeLongish","Bean Depot"],
	"Lounge":["Hard Rocking Chair","House of Blurs","The Laugh Factory Outlet","Blue Note Pad","Coyote Snugly","Cheers-ish"],
	"Sporting goods":["Decathlong","Sports AuthoRarity","REI Spy","Under Armoire","Academy Sporting Odds","Bass Pro Shopsocks"],
	"Lighting":["Lamps Plus Tax","Light Elm","Bulbs Unlimited-ish","Lightyear Outlet","Restoration Electricity","Pier One Watt"],
	"Vintage":["Goodwill Hunting Ground","The Salvation Armchair","Thriftway Back","Value Villagers","Savers & Sailors","Antiques Roadshop"],
}
const SPECIALTIES:=["Bookshop","Record shop","Photo studio","Art gallery","Kitchenware","Furniture","Game store","Garden centre","Salon","Appliances","Radio studio","Sleep shop","Baby shop","Home cinema","Spa","Trophies","Design studio","Yoga","Computer repair","Coffee gear","Lounge","Sporting goods","Lighting","Vintage"]
const FOOD:=["Sushi","Burgers","Noodles","Coffee","Bakery","Donuts","Ice cream","Pizza"]
const SERVICES:={
	"Radio studio":["go on air","Recorded a guest segment"],
	"Yoga":["join class","Finished a yoga class"],
	"Photo studio":["sit for portrait","Sat for a portrait"],
	"Salon":["get haircut","Got a new hairstyle"],
	"Spa":["book massage","Finished a massage"],
	"Art gallery":["tour exhibit","Visited the exhibition"],
	"Design studio":["review plans","Reviewed the district plans"],
	"Lounge":["request song","Requested a song"]
}
const RETAIL:=["Dispensary","Boutique","Market","Florist","Pharmacy","Pet shop","Electronics","Laundry","Fuel"]+SPECIALTIES
const MATCHES:={
	"fire station":"Fire station","civic hall":"Civic hall","rail station":"Station","train station":"Station",
	"coffee":"Coffee","cafe":"Coffee","donut":"Donuts","bakery":"Bakery","burger":"Burgers","noodle":"Noodles",
	"pizza":"Pizza","sushi":"Sushi","ice cream":"Ice cream","diner":"Burgers","restaurant":"Sushi",
	"warehouse":"Warehouse","factory":"Warehouse","barn":"Farm","greenhouse":"Farm","farm":"Farm",
	"workshop":"Workshop","garage":"Workshop","repair":"Workshop","gas station":"Fuel",
	"office":"Office","skyscraper":"Office","bank":"Bank","hotel":"Hotel","computer":"Electronics",
	"pet shop":"Pet shop","laundry":"Laundry","pharmacy":"Pharmacy","florist":"Florist","boutique":"Boutique",
	"grocery":"Market","butcher":"Market","cinema":"Cinema","gym":"Gym","arcade":"Arcade",
	"striped awning":"Boutique","pink shop":"Florist","teal shop":"Pharmacy","purple shop":"Arcade",
	"red trim shop":"Electronics","brick shop":"Market","western store":"Workshop","corner store":"Market"
}

static func kind(o:PlacedObject,role:String) -> String:
	if o.asset_id.begins_with("@site/Landmark/"):return "Landmark"
	if o.layer!="structure" or role in ["Park","Transit",""]:
		return ""
	if role!="Business":
		return role
	if o.extra.get("venue","") in BRANDS:return o.extra.venue
	if o.extra.get("fishery",false): return "Fishery"
	if o.extra.get("trade")=="Farm": return "Farm"
	if o.extra.get("trade") in ["Industry","Warehouse"]: return "Warehouse"
	if o.extra.get("trade")=="Restaurant": return "Sushi"
	var label:=o.display_name.to_lower()
	for token in MATCHES:
		if token in label:return MATCHES[token]
	if o.extra.get("district")=="Industrial":return "Warehouse"
	if "shop" in label or "store" in label or o.extra.get("district")=="Commercial":
		return ["Market","Boutique","Arcade","Pet shop","Florist","Electronics"][o.uid.hash()%6]
	return "Office"

static func title(o:PlacedObject,type:String,city:Dictionary) -> String:
	if type not in BRANDS:return o.display_name
	var register:Dictionary=city.get_or_add("business_names",{})
	if register.has(o.uid) and register[o.uid].kind==type:
		return register[o.uid].title
	var taken:={}
	for record in register.values():
		taken[record.title]=true
	var names:Array=BRANDS[type].duplicate()
	var favorite:String=o.extra.get("brand","")
	if favorite in names:
		names.erase(favorite)
		names.push_front(favorite)
	var i:=0
	var chosen:String=names[0]
	while taken.has(chosen):
		i+=1
		chosen=names[i%names.size()]
		if i>=names.size():
			chosen+=" #"+str(1+i/names.size())
	register[o.uid]={"title":chosen,"kind":type}
	return chosen

const Street=preload("res://scripts/world/high_street.gd")
static func sign(sim,o:PlacedObject,type:String,title_text:String) -> void:
	if type not in BRANDS:return
	var span:Vector3=(o.size*o.scale).abs()
	var frame:=Node3D.new()
	sim.detail.add_child(frame)
	frame.rotation.y=o.rotation.y
	frame.position=o.position+frame.basis.z*(span.z*.5+.09)
	var width:=clampf(span.x*.84,2.2,6.7)
	if type=="Fishery":width=minf(width,3.3)
	var label:="Food processor" if o.extra.get("processor",false) else type
	Street.fascia(frame,Vector3.UP*minf(4.03,span.y*.88),width,label,title_text)
	if type=="Dispensary":
		for i in 2:
			var window:=Street.part(frame,"FernWindow"+str(i),Vector3((i*2-1)*span.x*.262,span.x*.18,.12))
			window.scale=Vector3.ONE*span.x/10.8
	if type in FOOD or type in RETAIL:
		if span.x>=3 and span.y>3:
			Street.part(frame,"Portal",Vector3(0,0,.06))
			sim.doors[o.uid]=Street.part(frame,"Door",Vector3(-.56,.06,.08))
		var x:=minf(span.x*.39,2.62)
		Street.board(frame,Vector3(x,.04,2.42 if type in FOOD else .55),sim.trade,o.uid,type,title_text)
		if type in FOOD:
			var canopy:=Street.part(frame,"Canopy",Vector3(0,3.06,0))
			canopy.scale.x=width/6.48

const FACADES:={
	"Dispensary":"Shop::Shop_Boutique",
	"Hotel":"City::Hotel",
	"Bank":"City::Historic_Building",
	"Workshop":"GasStation::Repair_Garage",
	"Gym":"School::Gym_Building",
	"Fuel":"GasStation::Gas_Station_Store",
	"Office":"City::Apartment_4F_B",
	"Cinema":"City::Historic_Building",
	"Market":"Shop::Shop_Grocery",
	"Florist":"Shop::Shop_Florist",
	"Boutique":"Shop::Shop_Boutique",
	"Pharmacy":"Shop::Shop_Pharmacy",
	"Bakery":"Shop::Shop_Bakery",
	"Ice cream":"Shop::Shop_Ice_Cream",
	"Station":"City::Corner_Shop_Building",
	"Coffee":"Shop::Shop_Cafe",
	"Burgers":"Shop::Shop_Butcher",
	"Bookshop":"City::Corner_Shop_Building",
	"Record shop":"Shop::Shop_Boutique",
	"Photo studio":"City::Cafe_Small",
	"Art gallery":"City::Historic_Building",
	"Kitchenware":"Shop::Shop_Grocery",
	"Furniture":"City::Row_Houses_A",
	"Game store":"Shop::Shop_Cafe",
	"Garden centre":"Shop::Shop_Florist",
	"Salon":"Shop::Shop_Ice_Cream",
	"Appliances":"GasStation::Gas_Station_Store",
	"Radio studio":"City::Apartment_4F_A",
	"Sleep shop":"Shop::Shop_Bakery",
	"Baby shop":"City::Corner_Shop_Building",
	"Home cinema":"Shop::Shop_Boutique",
	"Spa":"City::Cafe_Small",
	"Trophies":"City::Historic_Building",
	"Design studio":"Shop::Shop_Grocery",
	"Yoga":"City::Row_Houses_A",
	"Computer repair":"Shop::Shop_Cafe",
	"Coffee gear":"Shop::Shop_Florist",
	"Lounge":"Shop::Shop_Ice_Cream",
	"Sporting goods":"GasStation::Gas_Station_Store",
	"Lighting":"City::Apartment_4F_A",
	"Vintage":"Shop::Shop_Bakery",
}

static func facade(type:String) -> String:
	return "@local/HanX "+FACADES.get(type,"City::Cafe_Small")

