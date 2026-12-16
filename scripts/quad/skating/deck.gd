extends Node3D
# All parts retain the Blender wheel-contact origin. The axles roll independently.
const SHADE=["f44059","ff8a32","e9f451","40ccb3","407eee","a377ed","ff92bd","f8ecd3","353949","191b26"]
const COLORS=["Cherry","Citrus","Lime","Lagoon","Cobalt","Iris","Bubblegum","Bone","Slate","Carbon"]
const FIELDS=["Deck","Graphic","Base paint","Print ink","Grip tape","Trucks","Wheels"]
const SHAPES=["Street 8.6","Pool cruiser","Short fishtail"]
const PRINTS=["Hazard","Three suns","Checker","Lightning"]
const DEFAULT=[0,3,0,2,9,8,7]
var library={}
var clips={}
var parts=[]
var board=Node3D.new()
var axles=[]
var rider
var paints={}
var phase=0.
var roll=0.
var bend=0.
var facing=1.

func load_parts(scene):
	clips=JSON.parse_string(FileAccess.get_file_as_string("res://data/locations/KickturnMoves.json"))
	add_child(board)
	for obj in scene.find_children("*","MeshInstance3D",true,false):
		var id=str(obj.name)
		if id in ["Deck0","Deck1","Deck2","Trucks","Axle","Print0","Print1","Print2","Print3"]:
			library[id]=obj.mesh
			obj.hide()

func install(style):
	for n in parts:
		n.hide()
		n.queue_free()
	parts.clear()
	axles.clear()
	var dyes={"DeckPaint":style[2],"PrintInk":style[3],"GripTape":style[4],"TruckPaint":style[5],"WheelPaint":style[6]}
	for id in ["Deck"+str(int(style[0])),"Print"+str(int(style[1])),"Trucks","Axle","Axle"]:
		var n=MeshInstance3D.new()
		n.mesh=library[id]
		board.add_child(n)
		parts.append(n)
		for j in n.mesh.get_surface_count():
			var mat=n.mesh.surface_get_material(j)
			if dyes.has(mat.resource_name):
				var index=int(dyes[mat.resource_name])
				var key=mat.resource_name+str(index)
				if not paints.has(key):
					var copy=mat.duplicate()
					copy.albedo_color=Color(SHADE[index])
					paints[key]=copy
				n.set_surface_override_material(j,paints[key])
		if id=="Axle":
			n.position=Vector3(0,.038,-.217 if axles.is_empty() else .217)
			axles.append(n)

func value(style,i):
	var k=int(style[i])
	if i==0:return SHAPES[k]
	if i==1:return PRINTS[k]
	return COLORS[k]

func animate(g,dt,steer):
	var b=rider
	var grind=g.line>=0
	var air=g.air
	var t=clampf(g.action_age/g.duration,0.,1.)
	var kick=sin(t*PI)
	var flick=t
	var grab=0.
	var tip=0.
	var tilt=0.
	var swivel=0.
	var lift=0.
	var reach=0.
	var side=0
	var kind=g.action
	if air:
		tip=.21*sin(minf(g.flight*7.,PI))
		if kind in clips:
			var frames=clips[kind]
			var frame=flick*(frames.size()-1)
			var index=mini(floori(frame),frames.size()-2)
			var start=frames[index]
			var finish=frames[index+1]
			var f=frame-index
			tip=lerpf(start[0],finish[0],f)
			tilt=lerpf(start[1],finish[1],f)
			swivel=lerpf(start[2],finish[2],f)
			lift=lerpf(start[3],finish[3],f)
		elif kind in g.GRABS:
			grab=smoothstep(0.,.18,g.action_age)
			var pose=g.GRABS[kind]
			side=pose[0]
			tip=grab*pose[1]
			tilt=grab*pose[2]
			reach=grab*pose[3]
			lift=.18*grab
	elif grind:
		var pose=g.GRINDS[kind]
		swivel=pose[0]
		tip=pose[1]
		tilt=g.balance*.25
	elif g.manual:
		tip=.28*g.manual+g.balance*.14
		lift=.048
	var landing=maxf(0.,1.-g.impact/.29)
	var crouch=maxf(g.charge,landing)
	if air:crouch=.49+kick*.18+grab*.33
	if grind:crouch=.54
	bend=lerpf(bend,crouch,1.-exp(-dt*21.))
	phase+=dt*(6.+g.speed*.26)
	var push=clampf(1.-g.speed/11.,0.,1.) if g.pushing and not air and not grind else 0.
	var stride=sin(phase)*push
	roll=wrapf(roll+g.speed*dt/.038,-PI,PI)
	for axle in axles:axle.rotation.x=-roll
	board.position=Vector3(0,.09+lift,0)
	board.basis=Basis(Vector3.UP,swivel)*Basis(Vector3.RIGHT,tip)*Basis(Vector3.BACK,tilt)
	board.position-=board.basis.y*.09
	board.scale=Vector3(1.16,1.,1.11)
	b.rotation.y=facing*1.37+swivel*(.48 if grind else 0.)
	b.position.y=.145+lift+(.26*kick if air and kind in clips else 0.)
	b.pose(0.,0.)
	b.hips.position.y=(.74-.235*bend)*b.hips.scale.y
	b.chest.rotation.y=-facing*(.6+.23*steer)
	b.chest.rotation.x=-.23-.54*bend-.38*grab
	b.chest.rotation.z=-steer*.19+g.balance*.3
	b.head.rotation.y=-facing*.54
	b.head.rotation.x=.15+.26*bend
	for j in 2:
		var s=-1 if j==0 else 1
		var back=s*facing<0
		var knee=.31+.59*bend
		var trailing=back and kind in ["Benihana","Airwalk","Madonna"]
		b.thighs[j].rotation.x=knee+(.44*stride if back else 0.)+(.4*kick if air and not back else 0.)
		b.thighs[j].rotation.z=s*(.17+.085*bend+(.77*grab if trailing else 0.))
		b.shins[j].rotation.x=-2.*knee-(.62*grab if trailing else 0.)
		b.arms[j].rotation.z=s*(.38+.49*absf(steer)+(.81 if grind or g.manual else .4*kick))-g.balance*.46
		b.arms[j].rotation.x=.15+.26*s*steer-s*stride*.42
		b.elbows[j].rotation.x=.37+.24*bend
		if grab and j==side:
			b.arms[j].rotation.z=s*.07
			b.arms[j].rotation.x=.17+reach
			b.elbows[j].rotation.x=.16
		elif grab:b.arms[j].rotation.z=s*(1.+grab*.94)
