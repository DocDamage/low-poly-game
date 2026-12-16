extends Node3D
const Kit=preload("res://scripts/world/night_kit.gd")
const Trades=preload("res://scripts/world/trades.gd")
const Sound=preload("res://scripts/leisure/action_audio.gd")
var body
var tool
var work
var tip
var role
var lamp
var sparks
var sound
var last_hit=-1
var cargo
var nail
var marks=[]
var active=false
var contacts=0
var reach_error=0.
var hoist
var line
var carrier=false

func setup(life,index):
	var spec=Trades.LIST[index] if index>=0 else []
	role=spec[3] if spec else "Pack"
	body=life._person(520+index,false,{"style":17,"Shirt":3,"Shoe":3,"Coat":"ef7719","Pants":"344354","Trim":"fbdf54","beard":false,"glasses":false,"head_scale":1.})
	add_child(body)
	body.set_process(false)
	body.hips.scale=Vector3.ONE
	Kit.put(body.head,"Hardhat")
	Kit.put(body.chest,"Reflectors")
	body.pose(0,0)
	carrier=role in ["Pack","Salvage"]
	if carrier:
		cargo=Kit.put(self,role)
		Kit.put(self,"Pallet",Vector3(0,0,3.4))
		if role=="Pack":
			hoist=Kit.put(self,"Hoist",Vector3(0,.27,0))
			line=Kit.put(self,"Line")
		else:Kit.put(self,"Skip")
		return
	tool=Kit.put(self,role)
	work=Kit.put(self,spec[4],Vector3(0,0,-.53) if role=="Hammer" else Vector3.ZERO)
	if role=="Hammer":nail=Kit.put(self,"Nail")
	if role in ["Welder","Torch"]:Kit.put(body.head,"Shield")
	elif role in ["Hammer","Driver"]:Kit.put(body.head,"Muffs")
	if role=="Driver":tip=Kit.put(tool,"Bit",Vector3(0,.087,-.186))
	if role=="Torch":tip=Kit.put(tool,"Flame",Vector3(0,0,-.208))
	if role in ["Welder","Torch","Driver"]:
		sparks=CPUParticles3D.new()
		add_child(sparks)
		sparks.emitting=false
		sparks.amount=28
		sparks.lifetime=.26
		sparks.direction=Vector3(.2,.4,1)
		sparks.spread=63
		sparks.initial_velocity_min=.6
		sparks.initial_velocity_max=1.6
		sparks.gravity=Vector3.DOWN*5.
		sparks.mesh=BoxMesh.new()
		sparks.mesh.size=Vector3(.009,.026,.009)
		sparks.mesh.material=StandardMaterial3D.new()
		sparks.mesh.material.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
		sparks.mesh.material.albedo_color=Color("e9cd99" if role=="Driver" else "ffba42")
		lamp=OmniLight3D.new()
		add_child(lamp)
		lamp.omni_range=1.9
		lamp.light_color=Color("91deff" if role=="Welder" else "ffa55b")
	sound=AudioStreamPlayer3D.new()
	add_child(sound)
	sound.max_distance=18
	sound.volume_db=-12
	if not Sound.clips.has(role):
		Sound.clips[role]=Sound.noise(.126 if role=="Hammer" else .63,{"Hammer":.12,"Driver":.23,"Welder":.89,"Torch":.44}.get(role,.08),role!="Hammer")
	sound.stream=Sound.clips[role]
	sound.pitch_scale={"Driver":1.73,"Torch":.8,"Hammer":.77}.get(role,1.)
	if role in ["Roller","Trowel","Welder"]:
		for j in 4:
			var marker=Kit.panel(self,Vector3.ZERO,Vector3.ONE,"288e92" if role=="Roller" else ("543524" if role=="Welder" else "afaba6"))
			marker.hide()
			marks.append(marker)

# Analytic two-link IK. Solve in the worker's frame with elbows angled out.
func grip(i,target):
	var upper=body.arms[i]
	var lower=body.elbows[i]
	var shoulder=to_local(upper.global_position)
	var v=target-shoulder
	var axis=v.normalized()
	var bend=Vector3(-.58 if i==0 else .58,-1,.4).slide(axis).normalized()
	var d=clampf(v.length(),.028,.543)
	var a=(.27*.27-.275*.275+d*d)/(2*d)
	var joint=shoulder+axis*a+bend*sqrt(maxf(0,.27*.27-a*a))
	upper.global_basis=global_basis*Basis(Quaternion(Vector3.DOWN,shoulder.direction_to(joint)))
	lower.global_basis=global_basis*Basis(Quaternion(Vector3.DOWN,joint.direction_to(target)))
	reach_error=maxf(reach_error,(to_local(lower.to_global(Vector3.DOWN*.275))-target).length())

func crouch(k):
	body.hips.position.y=.798-.72*(1.-cos(k))
	body.thighs[0].rotation.x=k
	body.thighs[1].rotation.x=k
	for shin in body.shins:shin.rotation.x=-2*k

func haul(t):
	var p=fposmod(t,12.)
	var outward=smoothstep(2.2,5.,p)
	var back=smoothstep(8.1,10.9,p)
	var distance=2.48*(outward-back)
	var turn=smoothstep(1.28,2.22,p)-smoothstep(7.1,8.1,p)
	body.position=Vector3(0,0,2.94-distance)
	body.rotation.y=PI*(1.-turn)
	var bend=smoothstep(0,.65,p)-smoothstep(.73,1.31,p)+smoothstep(5.,5.7,p)-smoothstep(6.08,6.93,p)
	var stride=clampf(8*(outward*(1.-outward)+back*(1.-back)),0,1)
	body.pose((outward+back)*TAU*2.5,stride)
	if bend>0:crouch(1.18*bend)
	body.chest.rotation.x=-.69*bend
	body.head.rotation.x=-.21
	var carry=smoothstep(.33,.68,p)-smoothstep(6.08,6.53,p)
	var low=.39 if hoist else .65
	var lift=.31+(.942-.31)*smoothstep(.70,1.26,p)-(.942-low)*smoothstep(5.,5.72,p)
	var point=body.position+body.basis*Vector3(0,lift,-.46)
	if p<.70:point=Vector3(0,.31,3.4)
	elif p>=5.72:point=Vector3(0,low,0)
	if hoist:
		hoist.position.y=.27+3.61*(smoothstep(6.92,8.8,p)-smoothstep(9.9,11.93,p))
		if p>=5.72:point.y=hoist.position.y+.12
		Kit.line(line,Vector3(0,5.65,0),hoist.position+Vector3.UP*1.42)
	elif p>6.09:point.y-=.49*smoothstep(6.09,6.5,p)
	cargo.position=point
	cargo.rotation.y=body.rotation.y
	cargo.visible=p<9.36
	for i in 2:
		var palm=body.position+body.basis*Vector3((i*2-1)*.237,lift,-.46)
		if carry>0:grip(i,to_local(body.elbows[i].to_global(Vector3.DOWN*.275)).lerp(palm,carry))

func animate(t):
	reach_error=0.
	if carrier:
		haul(t)
		return
	# Inspect, line up, make contact, withdraw, shift to the next fixing.
	var p=fposmod(t,4.)
	var j=int(t/4.)%4
	var reach=smoothstep(.35,1.,p)-smoothstep(3.1,3.73,p)
	var slide=smoothstep(1.,3.1,p)
	var x=.022+.104*j
	var y=1.
	var z=-.53
	var hit=false
	active=p>=1. and p<3.1
	body.pose(0,0)
	body.head.rotation.y=-.17*sin(t)
	body.head.rotation.x=-.22+.12*reach
	body.chest.rotation.y=.14*reach
	body.chest.rotation.x=-.07-.22*reach
	tool.rotation=Vector3.ZERO
	match role:
		"Hammer":
			var phase=(p-1.)/.68
			var stroke=fposmod(phase,1.)
			var raised=(1.-smoothstep(.42,.86,stroke))*smoothstep(.0,.4,stroke)
			var drive=clampf((floor(phase)+smoothstep(.79,.86,stroke))/3.,0.,1.)
			if not active:raised=0.
			nail.position=Vector3(x,.777-.086*drive,z)
			crouch(.41*reach)
			body.chest.rotation.x=-.12-.46*reach
			tool.rotation.x=-PI/2+raised*1.01
			tool.position=nail.position-Vector3(0,-.124,-.28)+Vector3.UP*(raised*.123)
			var count=int(t/4.)*3+int(round(drive*3))
			hit=count>last_hit and drive>0.
			if hit:last_hit=count
		"Driver":
			y=.978+.125*(j%2)
			tool.position=Vector3(x,y-.087,z+.281)
			if active:tip.rotation.z=t*39.
		"Screwdriver":
			x=[0.,.19,0.,.19][j]
			y=1.09 if j<2 else .89
			tool.position=Vector3(x,y,-.254)
			tool.rotation.z=sin(t*11.)*reach
		"Torch":
			x=.32
			y=1.025 if j%2 else .83
			tool.position=Vector3(x+.033*sin(p*5.),y-.015,-.21)
			tip.visible=active
		"Welder":
			x=-.04+.39*slide
			y=.947
			tool.position=Vector3(x,y-.026,z+.215)
		"Roller","Trowel":
			y=.71+.48*slide
			crouch(.68*reach*(1.-slide))
			body.chest.rotation.x-=.24*reach*(1.-slide)
			tool.position=Vector3(x,y-.07,z+(.217 if role=="Roller" else .092))
	if marks:
		if j==0 and p<.35:
			for mark in marks:mark.hide()
		if reach>0:
			var bead=role=="Welder"
			marks[j].visible=slide>0.
			marks[j].position=Vector3((x-.04)/2 if bead else x,.947 if bead else .71+slide*.24,-.516 if bead else -.522)
			marks[j].scale=Vector3(.39*slide+.001 if bead else .139,.02 if bead else .48*slide+.001,.021)
	tool.position=Vector3(.31,.82,-.14).lerp(tool.position,reach)
	grip(1,tool.position)
	var brace=Vector3(-.205,.83,-.38) if role!="Hammer" else Vector3(-.182,.731,-.418)
	grip(0,Vector3(-.28,.755,-.12).lerp(brace,reach))
	if sparks:
		sparks.position=Vector3(x,y,z+.033)
		sparks.emitting=active and role!="Torch"
		lamp.position=sparks.position+Vector3.BACK*.095
		lamp.light_energy=(1.2+.52*sin(t*71.) if role=="Welder" else .35) if active and role!="Driver" else 0.
	if hit or (role!="Hammer" and active and not sound.playing):
		contacts+=1
		sound.position=tool.position
		sound.play()
	elif not active and role!="Hammer":sound.stop()
