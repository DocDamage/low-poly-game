extends RefCounted
## Arcade bicycle model with a separate lateral tire velocity, in metres and seconds.
const MAX_SPEED=32.
var yaw_rate:=0.
var slip:=0.
var roll:=0.
var pitch:=0.

func reset():
	yaw_rate=0.
	slip=0.
	pitch=0.
	roll=0.

func step(car,dt:float,steer:float,pedal:float,handbrake:bool,grip:float,heavy:bool,top_speed:=0.,bike_base:=0.)->Vector3:
	var initial:float=car.speed
	var speed:=absf(initial)
	if speed<.02:reset()
	var braking:=pedal*initial<0.
	var limit:=top_speed if top_speed>0 else (23. if heavy else MAX_SPEED)
	var high:=smoothstep(5.,limit,speed)
	var desired:=pedal*(limit if pedal>0. else (1.4 if bike_base>0 else 8.))
	var rate:float
	if handbrake:
		desired=0.
		rate=lerpf(21.,10.,high)*grip
	elif braking:
		rate=22.*absf(pedal)*grip
		desired=0.
	elif absf(desired)<speed:
		rate=2.1+speed*speed*.004
	else:
		rate=(8. if heavy else 11.)*sqrt(limit/MAX_SPEED)*(1.-high*.67)*sqrt(absf(pedal))*grip
	car.speed=move_toward(initial,desired,dt*rate)
	var turn_speed:=lerpf(5.7,2.8,high)
	car.steering=move_toward(car.steering,steer,dt*(7. if absf(steer)<.05 else turn_speed))
	var wheelbase:=bike_base if bike_base>0. else 3.65 if heavy else 2.68
	var angle:float=car.steering*lerpf(.54,.12,smoothstep(2.,limit,speed))
	var yaw_limit:=lerpf(1.72,.74,high)*sqrt(grip)
	if handbrake:
		angle*=1.6
		yaw_limit*=1.75
	var target:=clampf(-car.speed*tan(angle)/wheelbase,-yaw_limit,yaw_limit)
	yaw_rate=lerpf(yaw_rate,target,1.-exp(-dt*11.*grip))
	var yaw:=yaw_rate*dt
	car.heading+=yaw
	# Rotate remaining momentum into the new local frame before applying tire friction.
	slip=(slip*cos(yaw)+car.speed*sin(yaw))*exp(-dt*(2.1 if handbrake else 10.5)*grip)
	slip=clampf(slip,-speed*.63,speed*.63)
	var acceleration:float=(car.speed-initial)/maxf(.0001,dt)
	pitch=lerpf(pitch,clampf(acceleration*.003,-.055,.035),1.-exp(-dt*7.))
	roll=lerpf(roll,clampf(-yaw_rate*car.speed*.004,-.095,.095),1.-exp(-dt*8.))
	if is_zero_approx(car.speed):
		yaw_rate=0.
		slip=0.
	return Basis(Vector3.UP,car.heading)*Vector3(slip,0,-car.speed)*dt
