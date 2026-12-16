extends Node3D
## Matched aerial, tracking, slow-motion and splashdown shots on the last
## refrain. Use the playable watercraft and sample its wake from the edit.
const Water=preload("res://scripts/leisure/watersports.gd")
const LAUNCH=302.19
const LAND=305.55
const SPEED=20.
const LIP=Vector2(50.,226.)
var harbor=Water.new()
var ski=Water.Slalom.new()
var movie

func setup(director):
	movie=director
	add_child(harbor)
	harbor.host=self
	var ed=movie.story.hud.ed
	var city=ed.get("world")
	if city:harbor.water=city.get("water")
	ski.build_rider(harbor)
	var ramp=ski._ramp(1)
	ramp.position=ski._position(LIP)
	ramp.rotation.y=-PI*.5

func actor(parent):
	return movie.lead(parent)

func block(parent,size,at,tint,light):
	return movie.story.stage.block(parent,size,at,tint,light)

func course(now:float):
	var seconds=now-LAUNCH
	# Half speed between the ramp lip and the splashdown cut.
	var airtime=LAND-LAUNCH
	if seconds>=0. and seconds<airtime:
		return seconds*.5
	if seconds>=airtime:return seconds-airtime*.5
	return seconds

func sample(id:String,t:float,now:float):
	var dist=course(now)*SPEED
	var spin=clampf((now-LAUNCH)/(LAND-LAUNCH),0.,1.)
	var lift=maxf(0.,1.6+.20*dist) if dist<0. else (1.-spin)*(1.6+15.*spin)
	var pos=ski._position(LIP+Vector2.RIGHT*dist)
	var bank=sin(1.8*now)*.14
	var pitch=clampf((13.4-30.*spin)*.024,-.29,.32) if now>=LAUNCH and now<LAND else .06+.055*sin(now*7.)
	ski.hull.position=pos+Vector3.UP*lift
	ski.hull.rotation=Vector3(pitch,-PI*.5-TAU*smoothstep(.04,.96,spin),bank)
	ski.rider.hips.position.y=.58+.12*sin(PI*spin)
	ski.rider.chest.rotation=Vector3(-.35,-.22*sin(spin*TAU),-bank)
	ski.rider.head.rotation.x=.17-pitch
	harbor.clock=now
	ski.speed=0.
	for i in ski.WAKE_SIZE:
		var at=now-i*.045
		var mark=course(at)*SPEED
		if mark> -8. and at<LAND:
			ski.trail[i]={}
			for j in 4:ski.wake.set_instance_transform(i*4+j,Transform3D(Basis.IDENTITY,Vector3.DOWN*5.))
		else:
			var burst=58. if at>=LAND and at<LAND+.25 else SPEED
			var origin=ski._position(LIP+Vector2.RIGHT*(mark-1.22))
			ski.trail[i]={"start":at,"from":origin,"speed":burst,"right":Vector3.BACK}
	ski._wash(lift)
	var aim=ski.hull.position+Vector3.UP*.85
	match id:
		"harbor":movie.view(aim+Vector3(-24.+t*17.,39.-t*31.,22.-t*14.),aim+Vector3.RIGHT*6.,50.,-8.*t)
		"race":movie.view(aim+Vector3(3.-5.*t,-.24,4.3+.8*t),aim+Vector3.RIGHT*.48,51.,-5.+9.*t)
		"jump":movie.view(aim+Vector3(cos(2.3*t)*6.9,-.43-lift*.57,4.7+sin(2.3*t)*2.),aim,46.,-10.*sin(t*PI))
		"rush":movie.view(aim+Vector3(-5.-3.*t,.6+4.*t,2.+9.*t),aim+Vector3.RIGHT*2.,54.+4.*t,4.*t)
