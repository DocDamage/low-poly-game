extends Node3D
## Original, local story chain. Host may connect objective_completed and completed signals.
signal objective_completed(area:String,index:int)
signal completed(area:String)
const MISSIONS={
	"TH":[["MARK_TH_Entry","The missing engineer","Inspect the canopy entrance for a Meridian maintenance tag."],
	["MARK_TH_Residence_00_Entry","A home above the trees","Reach Canopy 01 and collect the engineer's hidden log."],
	["MARK_TH_ZipStart","The Monarch file","Reach the lookout and recover the encrypted transmitter."],
	["MARK_TH_ZipEnd","Canopy escape","Ride the trolley or return to the lower landing and upload the log."]],
	"CT":[["MARK_CT_Entry","The frozen hour","Inspect the clock tower entrance to begin the restoration."],
	["MARK_CT_Stop_012","The maintenance record","Ride the lift to level 12 and retrieve the clockwork schematic."],
	["MARK_CT_Stop_072","Resynchronize the mechanism","Reach level 72 to inspect the drive system."],
	["MARK_CT_Stop_156","The time capsule","Recover the Meridian capsule on level 156."]],
	"EN":[["MARK_EN_Emerald_Canopy_Entry","The greenhouse anomaly","Collect the tropical specimen report."],
	["MARK_EN_Frozen_Frontier_Entry","Cold storage","Recover the arctic research record."],
	["MARK_EN_Midnight_Garden_Entry","The light beneath","Identify the bioluminescent signature."],
	["MARK_EN_Project_Genesis_Entry","Project Genesis","Locate the restricted habitat and restore its climate system."],
	["MARK_EN_Project_Genesis_Entry","Containment restored","Submit the restored climate readings and close the case."]]
}
var area:=""
var progress:=0
var markers:Array[Node3D]=[]
var climate:Node
var beacon:MeshInstance3D
var quest_item:Node3D
var evidence:Array[String]=[]
const ITEMS={"TH":["AccessTag","EngineerLog","Transmitter","Tablet"],
             "CT":["AccessTag","Schematic","Tablet","TimeCapsule"],
             "EN":["Vial","Tablet","Vial","AccessTag","Tablet"]}
func install(prefix:String,world:Node3D,climate_source:Node,start_index:int=0)->void:
	area=prefix;progress=start_index;climate=climate_source
	for i in range(mini(progress,ITEMS[area].size())):evidence.append(ITEMS[area][i])
	for item in MISSIONS[area]:
		var n:=world.find_child(item[0],true,false) as Node3D
		assert(n!=null,"Missing mission marker "+item[0]);markers.append(n)
	beacon=MeshInstance3D.new()
	var mesh:=CylinderMesh.new();mesh.top_radius=.12;mesh.bottom_radius=.12;mesh.height=2.2
	var m:=StandardMaterial3D.new();m.albedo_color=Color(.95,.65,.15);m.emission_enabled=true;m.emission=Color(.95,.55,.05);m.emission_energy_multiplier=1.8
	mesh.material=m;beacon.mesh=mesh;add_child(beacon)
	update_beacon()
func update_beacon()->void:
	beacon.visible=progress<markers.size()
	if is_instance_valid(quest_item):
		remove_child(quest_item);quest_item.queue_free();quest_item=null
	if beacon.visible:
		beacon.global_position=markers[progress].global_position+Vector3.UP*1.4
		var scene:=load("res://data/QP_"+ITEMS[area][progress]+".glb") as PackedScene
		assert(scene!=null,"Quest prop missing")
		quest_item=scene.instantiate()
		add_child(quest_item)
		quest_item.global_position=markers[progress].global_position+Vector3.UP*.85
		quest_item.scale=Vector3.ONE*1.5
func status(point:Vector3)->String:
	if progress>=markers.size():return "Case completed: "+area
	var item:Array=MISSIONS[area][progress]
	return "%s | %s | %.0fm | F investigate" % [item[1],item[2],point.distance_to(markers[progress].global_position)]
func interact(point:Vector3)->String:
	if progress>=markers.size():return "Case already completed"
	if point.distance_to(markers[progress].global_position)>4.5:return "Move closer to the objective beacon"
	if area=="EN" and progress==3:climate.set_operational(7,false)
	if area=="EN" and progress==4:
		if not climate.profiles[7].operational:return "Use C near the Genesis climate console to restore containment"
		if climate.profiles[7].value.distance_to(climate.profiles[7].target)>3:return "Wait for climate stabilization"
	var title:String=MISSIONS[area][progress][1]
	evidence.append(ITEMS[area][progress])
	objective_completed.emit(area,progress);progress+=1;update_beacon()
	if progress==markers.size():completed.emit(area);return title+" — CASE COMPLETE"
	return title+" — objective complete"


func _process(delta:float)->void:
	if is_instance_valid(quest_item):quest_item.rotate_y(delta*.65)
