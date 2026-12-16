extends RefCounted
# First ten entries are the house specialties, in the brand order in Venues.
const FOOD={
"Sushi":"Sunset maki|Tuna tataki|Avocado roll|Wasabi prawns|Salmon nigiri|Dragon roll|Sesame eel|Cucumber maki|Crab hand roll|Tofu inari",
"Burgers":"Earl's double|Pickle stack|Smash burger|Smokehouse BBQ|Green chile melt|Onion crunch|Pepper jack|Truffle slider|Mushroom Swiss|Ranch chicken",
"Noodles":"Dan dan|Sesame udon|Miso ramen|Ginger lo mein|Curry soba|Beef pho|Chilli garlic|Cashew chow fun|Shoyu ramen|Laksa",
"Coffee":"Maple latte|Flat white|Vanilla mocha|Hazelnut brew|Oat cortado|Honey espresso|Orange tonic|Cold brew|Rose cappuccino|Lavender latte",
"Bakery":"Olive loaf|Almond twist|Berry scone|Brioche bun|Cinnamon roll|Lemon bundt|Rye sourdough|Butter baguette|Apricot tart|Sugar brioche",
"Donuts":"Maple ring|Crème brûlée|Lemon glaze|Cherry jelly|Honey cruller|Mocha twist|Jam pillow|Caramel cake|Cocoa bites|Pistachio ring",
"Ice cream":"Berry ripple|Mint chip|Rocky road|Brownie scoop|Hazelnut gelato|Salted caramel|Mango sorbet|Peach swirl|Fudge sundae|Vanilla bean",
"Pizza":"Margherita|Spicy salami|Four cheese|Basil pesto|Garden pie|Garlic ricotta|Olive & feta|Hot honey|Wild mushroom|Roast pepper"
}
const GOODS={
"Dispensary":"Harbor Haze|Violet Tide|Fog Tea",
"Market":"Orchard apples|Salad greens|Potato sack","Boutique":"Cotton shirt|Scarf|Denim jacket",
"Electronics":"Earbuds|Charger|USB cable","Florist":"Tulips|Orchids|Roses","Pet shop":"Kibble|Collar|Chew toy",
"Pharmacy":"Bandages|Hand cream|Sunblock","Laundry":"Wash|Dry|Press","Fuel":"Fuel|Screen wash|Motor oil",
"Bookshop":"Novel|Atlas|Poetry","Record shop":"Jazz LP|Rock EP|Soul single","Photo studio":"Portrait|Print|Passport set",
"Art gallery":"Exhibition|Art print|Postcard","Kitchenware":"Skillet|Whisk|Tea towel","Furniture":"Chair|Side table|Planter",
"Game store":"Dice|Card deck|Board game","Garden centre":"Seedlings|Compost|Flower pot","Salon":"Haircut|Trim|Styling",
"Appliances":"Toaster|Kettle|Blender","Radio studio":"Guest spot|Request|Dedication","Sleep shop":"Pillow|Quilt|Linen",
"Baby shop":"Blanket|Bib|Rattle","Home cinema":"Speakers|Remote|Projector","Spa":"Massage|Facial|Sauna",
"Trophies":"Medal|Cup|Plaque","Design studio":"Consultation|Site plan|Sketch","Yoga":"Class|Mat|Towel",
"Computer repair":"Diagnostics|Tune up|Data backup","Coffee gear":"Grinder|Filters|Press","Lounge":"Song request|Jazz set|Piano set",
"Sporting goods":"Ball|Racket|Gloves","Lighting":"Desk lamp|Bulb|Pendant","Vintage":"Watch|Brooch|Jacket"
}
const DIRECTORY={
"Bank":"Savings  •  Loans","Workshop":"Repairs  •  Service","Office":"Reception  •  Suites",
"Warehouse":"Receiving  •  Dispatch","Fishery":"Fresh catch  •  Wholesale","Farm":"Local produce  •  Wholesale",
"Hotel":"Rooms  •  Check-in","Gym":"Weights  •  Fitness","Cinema":"Tickets  •  Screenings",
"Arcade":"Games  •  Tokens","Station":"Tickets  •  Platforms","Power":"Grid operations","Water":"Treatment works","Waste":"Recycling depot"
}
const SHOPS={
	"Fern & Fog":["Fern",["Harbor Haze","Violet Tide","Fog Tea"],[22,31,12],["Flower jar","Reserve tin","Botanical tea"],"15463d","9d6846"],
	"Luna Leaf":["Luna",["Moon Mint","Night Bloom","Star Balm"],[10,26,18],["Mint tin","Flower pouch","Balm jar"],"222850","74748a"],
	"Mesa Botanics":["Mesa",["Canyon Gold","Peach Sun","Sage Tonic"],[29,15,9],["Reserve jar","Gummy pouch","Botanical drink"],"9e4721","c68754"]
}
static func shop(title:String)->Array:
	return SHOPS.get(title.get_slice(" #",0),SHOPS["Fern & Fog"])

static func items(kind:String,title:String) -> Array:
	if title.begins_with("McDoodles") and kind=="Burgers":return ["Grin & Fry It","Double Doodle","Doodle fries"]
	if kind=="Dispensary":return shop(title)[1]
	if not FOOD.has(kind):
		var stock:=Array(String(GOODS.get(kind,DIRECTORY.get(kind,kind))).split("|"))
		if kind in GOODS and title!="":
			var brands:Array=preload("res://scripts/world/venues.gd").BRANDS[kind]
			var branch_index:=maxi(0,brands.find(title.get_slice(" #",0)))
			if branch_index>0:
				var selections:Array=["Classic","Select","Mini","Deluxe","Local","Special","Premium","Small","Large","Signature","Value"]
				stock[0]=selections[branch_index-1]+" "+String(stock[0]).to_lower()
		return stock
	var names:Array=preload("res://scripts/world/venues.gd").BRANDS[kind]
	var index:=maxi(0,names.find(title.get_slice(" #",0)))
	var branch:=maxi(1,int(title.get_slice(" #",1)))
	var options:=String(FOOD[kind]).split("|")
	return [options[index]+(" Nº%d"%branch if branch>1 else ""),options[(index+3)%10],options[(index+7)%10]]

static func part(parent:Node3D,key:String,pos:Vector3,yaw:=0.0) -> MeshInstance3D:
	var n:=MeshInstance3D.new()
	n.mesh=load("res://scenes/street/"+key+".res")
	n.position=pos
	n.rotation.y=yaw
	n.visibility_range_end=105
	parent.add_child(n)
	return n

static func line(parent:Node3D,value:String,y:float,z:float,width:float,height:float,gold:=false) -> Label3D:
	var label:=Label3D.new()
	label.text=value
	label.font=ThemeDB.fallback_font
	label.font_size=64
	label.pixel_size=minf(height/64,width/maxf(1,label.font.get_string_size(value,HORIZONTAL_ALIGNMENT_LEFT,-1,64).x))
	label.outline_size=0
	label.modulate=Color("ffca79") if gold else Color("fff3d6")
	label.position=Vector3(0,y,z)
	label.visibility_range_end=90
	parent.add_child(label)
	return label

static func palette(kind:String,title:String)->Array:
	if title.begins_with("McDoodles"):return [Color("bd1521"),Color("ffca18")]
	var base:Color={
		"Coffee":Color("09533f"),"Sushi":Color("18252c"),"Bakery":Color("763823"),
		"Donuts":Color("b32165"),"Pizza":Color("99201c"),"Ice cream":Color("126599"),
		"Burgers":Color("a63717"),"Noodles":Color("9d1b22"),"Pharmacy":Color("087566"),
		"Florist":Color("693958"),"Bookshop":Color("533424"),"Electronics":Color("102f78")
	}.get(kind,Color.from_hsv((kind.hash()%100)/100.,.68,.38))
	var n:=title.hash()
	return [Color.from_hsv(fposmod(base.h+(n%11-5)*.009,1.),base.s,base.v),Color.from_hsv(fposmod(base.h+.07+(n%7)*.091,1.),.52,1.)]

static func panel(parent:Node3D,pos:Vector3,dim:Vector3,color:Color)->MeshInstance3D:
	var node:=part(parent,"Panel",pos)
	node.scale=dim
	var mat:=StandardMaterial3D.new()
	mat.albedo_color=color
	mat.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	node.material_override=mat
	return node

# The sign faces are finished illustrations. The .tres files identify individual
# print regions on the sheets, including the fixed counter menus.
static func artwork(kind:String,title:String,menu:=false)->Texture2D:
	var brand:=title.get_slice(" #",0)
	var directory:="res://scenes/signs/"
	if menu and ResourceLoader.exists(directory+brand+" Menu.tres"):
		return load(directory+brand+" Menu.tres")
	if ResourceLoader.exists(directory+brand+".tres"):return load(directory+brand+".tres")
	if ResourceLoader.exists(directory+kind+".tres"):return load(directory+kind+".tres")
	return null

static func print_sign(parent:Node3D,pos:Vector3,tex:Texture2D,width:float,height:float):
	if not tex:return
	var sheet:String=tex.atlas.resource_path.get_file() if tex is AtlasTexture else ""
	var trim:="WalnutFrame" if sheet in ["market.png","dining.png","shops.png"] else "MetroFrame"
	if sheet in ["foodhall.png","more.png"]:trim="BotanicalFrame"
	var frame:=part(parent,trim,pos)
	frame.scale=Vector3(width*.25,height,minf(.95,width*.24))
	var face:=Sprite3D.new()
	face.name="PrintedSign"
	face.texture=tex
	face.position=pos
	face.pixel_size=width/tex.get_width()
	face.scale.y=height/(tex.get_height()*face.pixel_size)
	face.transparent=false
	face.double_sided=false
	face.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR
	face.visibility_range_end=105
	parent.add_child(face)

static func fern_sign(parent:Node3D,pos:Vector3,width:float,asset:String):
	var frame:="MetroFrame" if asset.begins_with("Luna") else ("WalnutFrame" if asset.begins_with("Mesa") else "BotanicalFrame")
	for model in [frame,asset]:
		part(parent,model,pos).scale=Vector3.ONE*width*.25

static func fascia(parent:Node3D,pos:Vector3,width:float,kind:String,title:String):
	if kind=="Dispensary":
		fern_sign(parent,pos+Vector3.BACK*.21,minf(width,6.1),shop(title)[0]+"Wordmark")
		return
	var tex:=artwork(kind,title)
	if not tex:return
	var height:=minf(width*tex.get_height()/tex.get_width(),1.56)
	print_sign(parent,pos+Vector3.BACK*.19,tex,minf(width,height*4.),height)

static func menu(parent:Node3D,pos:Vector3,kind:String,title:String):
	var tex:=artwork(kind,title,true)
	if not tex:return
	var wide:=tex.get_width()>tex.get_height()*4
	print_sign(parent,pos,tex,6.5 if wide else minf(6.4,1.68*tex.get_width()/tex.get_height()),1.35 if wide else 1.68)

static func board(parent:Node3D,pos:Vector3,trade,uid:String,kind:String,title:String) -> void:
	var n:=part(parent,"Pavement",pos)
	if kind=="Dispensary":fern_sign(n,Vector3(0,1.225,.088),1.14,shop(title)[0]+"Wordmark")
	else:print_sign(n,Vector3(0,1.225,.079),artwork(kind,title),1.15,.35)
	var rows:=[]
	for i in 3:rows.append(line(n,"",.86-.221*i,.065,1.16,.107))
	var update:=func():
		if not is_instance_valid(n):return
		var closed:bool=trade.book(uid).get("closed",false)
		var choices:=items(kind,title)
		for i in 3:
			var value:String=("TO LET" if i==0 else "") if closed else choices[i]+"   $"+str(trade.price(uid,i,kind))
			rows[i].text=value
			rows[i].pixel_size=minf(.107/64,1.16/maxf(1,ThemeDB.fallback_font.get_string_size(value,HORIZONTAL_ALIGNMENT_LEFT,-1,64).x))
	update.call()
	trade.displays.get_or_add(uid,[]).append(update)
	n.tree_exiting.connect(func():trade.displays.get(uid,[]).erase(update),CONNECT_ONE_SHOT)
