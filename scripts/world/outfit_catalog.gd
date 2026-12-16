extends RefCounted
const Cast=preload("res://scripts/world/resident.gd")
const Venues=preload("res://scripts/world/venues.gd")
# Shirt, coat, trousers, footwear, hat, glasses, cape, shirt dye, trouser dye, accent
const LOOKS={
	"Black tie":[6,6,3,4,0,0,0,"f3eee1","252735","191b29"],
	"Boardroom":[7,1,8,4,0,6,0,"b7d3de","32354b","353b57"],
	"Gala":[12,0,3,4,6,10,5,"f1ddbd","36253d","913450"],
	"Promenade":[3,2,12,1,9,8,0,"ecd7bb","9c6845","36495c"],
	"Sunset":[8,0,5,6,10,13,0,"b7394f","255874","ffbb56"],
	"Surf club":[10,0,9,7,12,12,0,"186d93","1a404d","46d3c2"],
	"Yacht club":[2,0,4,9,11,11,0,"23456e","efe6cf","c44238"],
	"Court":[5,0,11,9,12,0,0,"468568","f1ece0","feb146"],
	"Street":[13,8,1,10,1,7,0,"ba7134","314056","2c2934"],
	"Campus":[14,0,7,2,5,0,0,"962b3c","182c42","e4dcc9"],
	"After rain":[15,3,2,8,7,6,0,"546675","343d4b","b59968"],
	"Festival":[16,9,12,12,8,15,1,"663d7a","344a58","bb568b"],
	"Alpine":[11,7,6,11,3,14,0,"ebe0cf","5d6358","c35533"],
	"Harbor":[9,4,10,3,0,0,0,"933a33","324e65","cf9344"],
	"Regalia":[12,0,3,8,13,0,3,"e4dbc3","283051","752542"]
}
static func look(title):
	var a=LOOKS[title]
	return {"Shirt":a[0],"Outer":a[1],"Leg":a[2],"Shoe":a[3],"Hat":a[4],"Specs":a[5],"Cape":a[6],"Coat":a[7],"Pants":a[8],"Knit":a[9],"OuterColor":a[9],"CapeColor":a[9],"ShoeColor":a[9],"Trim":"e4bc64","glasses":a[5]>0}
const LABELS={"style":"Hairstyles","Shirt":"Shirts","Leg":"Pants & shorts","Outer":"Coats","Cape":"Capes","Sock":"Socks","Shoe":"Shoes","Specs":"Eyewear","Hat":"Headwear","Bag":"Bags","Layer":"Details","Neck":"Neckwear","Ear":"Jewelry","outfit":"Classics"}
const COST={"style":19,"Shirt":18,"Leg":30,"Outer":68,"Cape":43,"Sock":6,"Shoe":35,"Specs":25,"Hat":15,"Bag":32,"Layer":19,"Neck":14,"Ear":12,"outfit":29}
static func business(kind):
	return kind in Venues.FOOD or kind in Venues.RETAIL or kind in ["Gym","Hotel","Cinema","Arcade"]
static func departments(kind):
	var sections=["Merch"]
	match kind:
		"Boutique","Vintage":sections.append_array(["Looks","Shirt","Leg","Outer","Shoe","Hat","Specs","Cape","Sock","Neck","Ear","Bag","Layer","outfit"])
		"Sporting goods","Gym","Yoga":sections.append_array(["Sport & beach","Shoe","Sock","Specs","Hat","Bag"])
		"Design studio","Art gallery":sections.append_array(["Formal","Cape","Outer","Neck","Ear"])
		"Salon","Spa":sections.append_array(["style","Ear","Specs","Hat"])
		"Pharmacy":sections.append("Specs")
		"Hotel":sections.append_array(["Sport & beach","Specs","Hat"])
	return sections

static func item(code,title,values,price):
	return {"id":code,"title":title,"parts":values,"price":price}

static func stock(kind,brand,section):
	var result=[]
	if not section in departments(kind):return result
	if section=="Merch":
		var colors=Venues.Street.palette(kind,brand)
		var logo=brand.get_slice(" #",0)
		var tint=colors[0].to_html(false)
		var detail=colors[1].to_html(false)
		for row in [["Shirt","tee",1,"Coat",19],["Sock","socks",3,"SockColor",7],["Hat","cap",1,"Knit",16]]:
			var parts={"Trim":detail}
			parts[row[0]]=row[2]
			parts[row[0]+"Logo"]=logo
			parts[row[3]]=tint
			result.append(item(logo+"-"+row[0],logo+" "+row[1],parts,row[4]))
	elif section in ["Looks","Sport & beach","Formal"]:
		var names=LOOKS.keys()
		if section=="Sport & beach":names=names.slice(4,8)
		if section=="Formal":names=names.slice(0,4)
		for title in names:result.append(item("set-"+title,title,look(title),89))
	else:
		var names=Cast.STYLES if section=="style" else Cast.OUTFITS if section=="outfit" else Cast.PARTS[section]
		for i in range(0 if section in ["style","outfit"] else 1,names.size()):
			var parts={}
			parts[section]=i
			result.append(item(section+str(i),names[i],parts,COST[section]))
	return result

static func apply_item(player,product):
	var values=product.parts
	for key in ["Hat","Sock","Shirt"]:
		if values.has(key):player.erase(key+"Logo")
	if product.id.begins_with("set-"):
		for key in ["Layer","Neck","Bag","Sock"]:player[key]=0
		player.erase("SockLogo")
	if values.has("outfit"):
		player.Shirt=0
		player.erase("ShirtLogo")
	if values.has("style"):
		player.Hat=0
		player.erase("HatLogo")
	if values.has("Specs"):player.glasses=values.Specs>0
	player.merge(values,true)
