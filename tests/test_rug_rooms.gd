extends SceneTree

func _initialize():
	run.call_deferred()

func run():
	var fit=load("res://scripts/world/interiors.gd").new()
	fit.room=Node3D.new()
	var errors=0
	for sample in [["Restaurant","seafood",false],["Restaurant","ceo",false],["Office","open plan",false],["Office","ceo office",true],["Office","board room",true],["Office","boardroom",true],["Retail","gifts",false],["Homes","apartment",true],["Homes","restaurant",false]]:
		fit.room_kind=sample[0]
		fit.room_title=sample[1]
		var count=fit.room.get_child_count()
		fit.animal_rug(Vector3.ZERO,1.)
		var changed=fit.room.get_child_count()>count
		if changed!=sample[2]:errors+=1
		print("PASS " if changed==sample[2] else "FAIL ",sample)
	fit.room.free()
	quit(errors)
