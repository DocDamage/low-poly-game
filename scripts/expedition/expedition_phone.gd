extends RefCounted
const Chart=preload("res://scripts/expedition/cave_chart.gd")
const Scenery=preload("res://scripts/expedition/expedition_sites.gd")
var expedition
var phone

func track(key:String, dive_index:=-1):
	if dive_index>=0:expedition.record.dive=dive_index
	expedition.focus(key)
	phone.close()
	if expedition.cave:expedition.cave.orient(expedition.route_id())

func orient(id:String):
	expedition.selected=id
	expedition.cave.orient(id)
	phone.close()

func show(tab:String):
	phone=expedition.phone
	var ex=expedition
	var case=ex.letters
	var state=case.data
	if not ex.field_choice.is_empty():
		var target=ex.field_choice
		phone.note(target.title,true)
		phone.note(target.hint)
		if target.kind=="choice":
			phone.note("Broadcast the agreement to earn Nia’s support, or return the letters privately to help Eddie’s kitchen. Your decision is permanent.")
		else:phone.note(case.CLUES[target.index])
		var opts=case.options(target)
		for i in opts.size():phone.action(opts[i],ex.answer.bind(i))
		phone.action("Leave this for later",phone.close)
		return
	if tab=="B-Sides":
		phone.note("B-SIDES    /    AVALON AFTER HOURS",true)
		phone.note("Look for unusual objects around the squares. E or D-pad right inspects a find.")
		var next=ex.secrets.lead()
		if not next.is_empty():
			phone.note(next.title+"   •   "+next.site,true)
			phone.action("Track this rumor",track.bind("secret"))
			if not ex.cave and case.sites.has(next.site):
				phone.action("Travel to "+next.site,ex.travel.bind(next.site))
		for line in ex.secrets.journal():phone.note(line)
		phone.action("Back to Expeditions",phone.open.bind("Expeditions"))
		return
	if tab=="Cave survey" and ex.cave:
		phone.note("SURVEY    /    19 CHAMBERS",true)
		phone.note("Choose a destination. G or LB turns toward the next passage. Esc or Start returns to your original entrance.")
		phone.action("Guide me to the nearest exit",orient.bind("exit"))
		for id in Chart.ROOMS:phone.action(Chart.title(id),orient.bind(id))
		return
	if tab=="Neighborhoods":
		phone.note("AROUND NEW AVALON",true)
		for site in Scenery.DISTRICTS:
			if not case.sites.has(site):continue
			phone.action("Travel to "+site,ex.travel.bind(site))
			var area=ex.city.get("neighborhood",{}).get("streets",{}).get(site,{})
			phone.note(Scenery.DISTRICTS[site][1])
			if area.has("rent"):phone.note("Local rent index   $%d"%area.rent,true)
		return
	if tab=="Dive log":
		phone.note("SURVEY DIVES   /   NELL",true)
		phone.note("Swim to a buoy. Descend along the cable to the amber rings. Hold C / L3 to dive and Space / X to surface. Inspect each target with E / D-pad right.")
		for i in 4:
			phone.note(case.TITLES[i]+"   •   "+case.SHORE[i],true)
			if case.done(i):phone.note(case.CLUES[i])
			else:
				var site=case.dive(i)
				phone.note("%s at %.1f m   •   %d / %d"%[site.hint,site.depth,case.phase(i)+1,case.points[i].size()])
				phone.action("Track this dive",track.bind("dive",i))
			if not ex.cave:phone.action("Travel to "+case.SHORE[i],ex.travel.bind(case.SHORE[i]))
		return
	phone.note("DEAD LETTERS   /   "+str(state.rooms.size())+" of 4 chambers searched",true)
	var goal=case.objective()
	if goal.is_empty():
		phone.note("Case closed   •   "+("Public record" if state.ending=="public" else "Private delivery"),true)
	else:
		phone.note(goal.site+"   /   "+goal.title,true)
		phone.note(goal.hint)
		phone.action("Follow Dead Letters",track.bind("letters"))
		if not ex.cave:phone.action("Travel to "+goal.site,ex.travel.bind(goal.site))
	if not ex.lead().is_empty():phone.action("Stop tracking expedition",track.bind(""))
	if ex.cave:
		phone.action("Cave survey   /   Set destination",phone.open.bind("Cave survey"))
		phone.action("Return to the surface",ex.surface)
		phone.note("E clips the rope. W and S move along it. Release movement to brake. Hold Space and push forward on a climbing wall.")
	else:
		phone.action("Neighborhoods   /   14 squares",phone.open.bind("Neighborhoods"))
		for gate in case.GATES:phone.action("Cave entrance   /   "+gate,ex.travel.bind(gate))
	phone.action("Dive log   /   4 salvage jobs",phone.open.bind("Dive log"))
	phone.action("B-Sides   /   Secret missions",phone.open.bind("B-Sides"))
	if ex.tale.active():
		phone.action("Save Story",func():phone.change("Story saved." if ex.tale.save_slot() else ex.tale.last_error))
	if not state.log.is_empty():
		phone.note("FIELD RECORD",true)
		for line in state.log:phone.note(line)
