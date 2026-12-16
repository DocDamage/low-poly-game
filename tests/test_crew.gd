extends SceneTree
const Worker=preload("res://scripts/world/trade_worker.gd")
func _person(i,j,k):
	var n=preload("res://scripts/world/resident.gd").new()
	n.build(i,j,k)
	return n
func _initialize():run.call_deferred()
func run():
	var stage=Node3D.new()
	root.add_child(stage)
	var cam=Camera3D.new()
	stage.add_child(cam)
	cam.current=true
	var light=DirectionalLight3D.new()
	stage.add_child(light)
	light.rotation_degrees=Vector3(-52,112,0)
	var errors=0
	for i in range(-1,12):
		var w=Worker.new()
		stage.add_child(w)
		w.setup(self,i)
		var err=0.
		w.animate(5.99)
		for marker in w.marks:
			if marker.visible and marker.scale==Vector3.ONE:errors+=1
		for frame in 480:
			w.animate(frame/30.)
			err=maxf(err,w.reach_error)
			if frame==53:
				cam.position=Vector3(2,1.7,-2.2)
				cam.look_at(Vector3(0,1,-.2))
				await process_frame
				await RenderingServer.frame_post_draw
				root.get_texture().get_image().save_png("res://build/trade"+str(i)+".png")
		print(i," ",w.role," error ",err," contacts ",w.contacts)
		if err>.045:errors+=1
		w.free()
	quit(errors)
