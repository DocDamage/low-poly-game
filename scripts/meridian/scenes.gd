extends RefCounted
const One=preload("res://scripts/meridian/chapter_one.gd")
const Two=preload("res://scripts/meridian/chapter_two.gd")
const Three=preload("res://scripts/meridian/chapter_three.gd")
const Four=preload("res://scripts/meridian/chapter_four.gd")
const Five=preload("res://scripts/meridian/chapter_five.gd")
const Six=preload("res://scripts/meridian/chapter_six.gd")
const Seven=preload("res://scripts/meridian/chapter_seven.gd")
const Eight=preload("res://scripts/meridian/chapter_eight.gd")

static func row(id: String, route: String = "independent") -> Array:
	var scene:=One.row(id)
	if not scene.is_empty():return scene
	scene=Two.row(id,route)
	if not scene.is_empty():return scene
	scene=Three.row(id,route)
	if not scene.is_empty():return scene
	for chapter in [Four,Five,Six,Seven,Eight]:
		scene=chapter.row(id)
		if not scene.is_empty():break
	if scene.is_empty():return scene
	var branches={
		"M18_O01":{"law":["West Rock","Ida","The licensed survey party documented a permitted approach at West Rock.","File West Rock survey"],"street":["Old Quarry","Bo","Mercer's freight crew has a documented permitted quarry approach. Keep the original chart.","File quarry freight approach"]},
		"M22_O01":{"law":["Council","Nia","Holt has authorized a signed bond archive review. Preserve the lot reference.","File signed bond archive"],"street":["Motor Row","Gus","A willing freight supplier supplied a duplicate bond account. Retain the permitted copy.","File willing supplier record"]},
		"M32_O01":{"law":["Union","Otis","Authorized emergency transport has a shelter route. Use the approved plan and leave actual dispatch with Operations.","File emergency transport plan"],"street":["Wharf","Sal","Mercer's drivers volunteered the freight route. Same shelter rights, different crew.","File freight aid route"]},
		"M38_O01":{"law":["Council","Nia","The authorized closure order shields the public passenger route. Bring it to the existing Relay.","File legal closure order"],"street":["Depot","Anwar","The duplicate record leaves the private controller without leverage. Bring the witnessed isolation plan to Relay.","File duplicated leverage plan"]}
	}
	var variant: Array=branches.get(id,{}).get(route,[])
	if not variant.is_empty():return [variant[0],variant[1],variant[2],[variant[3]],0,scene[5]]
	return scene
