extends SceneTree
## Exercise every legacy index and every new case, including the alternate forks.
const Book=preload("res://scripts/story/avalon_book.gd")
const Kit=preload("res://scripts/story/field_kit.gd")
var errors=0
var ids={}
var titles={}
var forks={}
var field_count=0
var original_count=0
var distances=[0.,0.]
var last_position=[Vector3.INF,Vector3.INF]

func check(ok,label):
	if not ok:
		printerr("FAIL ",label)
		errors+=1

func _initialize():
	for ch in Book.TITLES.size():
		var chapter=Book.script_for(ch)
		var originals=Book.CHAPTERS[ch].split("\n",false)
		original_count+=originals.size()
		for i in originals.size():
			var legacy={"index":float(i)}
			Book.Cases.restore_index(legacy,chapter)
			check(chapter[legacy.index].id==originals[i].get_slice("|",0),"legacy %d.%d"%[ch,i])
		for i in chapter.size():
			var node=chapter[i]
			check(not ids.has(node.id),"duplicate "+node.id)
			ids[node.id]=true
			var resumed={"index":0,"lead_id":node.id}
			Book.Cases.restore_index(resumed,chapter)
			check(resumed.index==i,"stable ID "+node.id)
			if node.has("lead"):
				check(node.lead in Book.PEOPLE,"lead "+node.lead)
				if node.step==1:
					check(not titles.has(node.title),"case "+node.title)
					titles[node.title]=node.lead
				if node.step==node.steps:
					check(node.who==node.lead and node.options.size()==2 and node.aftermath.size()==2,"choice "+node.title)
				if not node.alt.is_empty():
					check(ids.has(node.fork),"earlier decision for "+node.id)
					forks[node.fork]=true
			for choice in 2:
				var decisions={}
				if node.has("lead"):decisions[node.fork]=float(choice)
				var b=Book.Cases.resolve(node,decisions)
				check(b.who in Book.PEOPLE and b.line!="" and b.task!="","cast and line "+b.id)
				if b.place!="*":
					check(b.place in Book.MAP,"address "+b.place)
					var point=Book.MAP[b.place]
					if point.y==0:
						if last_position[choice].is_finite():distances[choice]+=point.distance_to(last_position[choice])
						last_position[choice]=point
				if b.has("game"):
					if choice==0:field_count+=1
					check_task(b)
	for name in titles.values():
		check(titles.values().count(name)==3,"three cases for "+name)
	check(titles.size()==Book.Cases.FILES.size() and forks.size()==16,"case coverage")
	print("%d cast, %d old leads, %d total leads, %d cases, %d decisions with forks, %d field tasks"%[Book.PEOPLE.size(),original_count,ids.size(),titles.size(),forks.size(),field_count])
	print("Outdoor straight-line legs (km, default / alternate)   %.1f / %.1f"%[distances[0]/1000.,distances[1]/1000.])
	quit(errors)

func check_task(b):
	var kit=Kit.new()
	kit.prepare(b)
	check(kit.kind in Kit.NAMES,"game "+b.id)
	match kit.kind:
		"ask":
			check(kit.question.size()==7 and int(kit.question[5]) in [0,1,2],"question "+b.id)
		"recall":
			check(kit.sequence.size()>=4 and kit.sequence.all(func(v):return v>=0 and v<4),"lamps "+b.id)
		"trace":
			check(not kit.solved(),"preconnected "+b.id)
			kit.switches=kit.sequence.duplicate()
			check(kit.solved(),"switch solution "+b.id)
		_:
			check(not kit.solved(),"prealigned "+b.id)
			kit.knobs=kit.target.clamp(Vector2i(-6,-5),Vector2i(6,5))
			check(kit.solved(),"reachable "+b.id)
	kit.free()
