extends RefCounted
# Plate numbers refer to the two archived, illustrated editions in Reading.zip.
const CASES=[
["Tyrannosaurus","Dinosaur","19302",16,"Compare the deep jaw with the short forelimbs."],
["Allosaurus","Dinosaur","19302",11,"Trace the long tail behind the hips."],
["Brontosaurus","Dinosaur","19302",19,"Compare the thick neck bones with the tail tip."],
["Diplodocus","Dinosaur","19302",20,"Follow the tail to its slender tip."],
["Triceratops","Dinosaur","42584",724,"Find the frill and the three horns."],
["Stegosaurus","Dinosaur","42584",687,"Look for the plates and the paired tail spikes."],
["Camptosaurus","Dinosaur","19302",26,"Compare the front and rear limbs."],
["Ornitholestes","Dinosaur","19302",17,"Look closely at the slender limbs of this small mount."],
["Ichthyosaurus","Marine reptile","42584",339,"Look for a long snout and downward bend in the tail."],
["Plesiosaurus","Marine reptile","42584",438,"Count the broad paddles beneath the body."],
["Elasmosaurus","Marine reptile","42584",866,"Compare the length of the neck and the trunk."],
["Clidastes","Marine reptile","42584",894,"Look for the long, flexible backbone."],
["Woolly mammoth","Mammal","42584",1136,"Follow the sweeping curve of the tusks."],
["Mastodon","Mammal","42584",1191,"Compare this skull with its neighbour across the aisle."],
["Giant deer","Mammal","42584",1312,"Follow the branching antlers from the skull."],
["Brontops","Mammal","42584",969,"Look for the bony projection above the nose."],
["Woolly rhinoceros","Mammal","42584",1219,"Compare the position of the horn with the skull plate."],
["Glyptodon","Mammal","42584",1083,"Inspect the mosaic of armour over the body."]]
const GROUPS=["Dinosaur","Marine reptile","Mammal"]
static func at(floor_no:int,i:int)->Vector3:
	return Vector3(-11 if i%2==0 else 11,0,18-18*int(i/2))
static func plate(reader,i:int):
	var item:Array=CASES[i]
	var id:String=item[2]
	var parts:Array=JSON.parse_string(reader.zip.read_file(id+"/text.json").get_string_from_utf8())
	var name:String=""
	if id=="19302":
		for s in parts:
			if s.ends_with("_fig%03d.jpg"%item[3]):name=s;break
	else:name=parts[item[3]]
	if name.begins_with("@"):reader.image(id+"/"+name.substr(1))
