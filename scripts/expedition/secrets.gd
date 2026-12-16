extends RefCounted
## The B-Sides project. Every playable stop has one stable save key.
## Save decisions and elapsed challenges, never nodes, world positions or routes.
const Props = preload("res://scripts/expedition/secrets_props.gd")
const JOBS := {
	"pie": ["White clam express", 35],
	"tv": ["Channel Nine", 45],
	"film": ["Afterimage", 45],
	"block": ["Four corners of ’94", 50],
	"tape": ["Be kind, decide", 30],
	"pet": ["Pocket pigeon", 25],
	"dial": ["The 56K club", 25],
	"dress": ["The coat that broke the chat", 30],
	"clock": ["Eighty-eight minutes", 75],
	"footage": ["Found footage", 65],
	"amber": ["Jurassic yarn", 55],
	"code": ["Out of the screensaver", 70],
	"jump": ["Do it for the clip", 25],
}
# Keys other than the start keys represent follow-up stops. Positive Z is south.
# @ = a named underground landmark. D = a submerged marker at the specified depth.
const STOPS := {
	"pie": ["Wooster Square", "NE", "pie", "Collect hot apizza"],
	"door": ["Wooster Square", "SW", "bell", "Ring for table two"],
	"tv": ["New Haven Green", "NW", "tv", "Read a bent aerial"],
	"snow": ["New Haven Green", "NE", "tv", "Tune SNOW"],
	"bars": ["New Haven Green", "SW", "bars", "Tune BARS"],
	"film": ["Westville", "SW", "camera", "Set the self-timer"],
	"print": ["Westville", "SE", "print", "Dip the negative"],
	"block": ["Dixwell", "NW", "deck", "Open a DJ’s crate"],
	"mic": ["Dixwell", "NE", "mic", "Sign the MC’s notebook"],
	"floor": ["Dixwell", "SE", "tape", "Unroll the breaking mat"],
	"paint": ["Dixwell", "SW", "paint", "Trace the mural"],
	"tape": ["Dwight", "NW", "tape", "Check the return slot"],
	"benefit": ["Dwight", "SE", "tv", "Donate the tape to the library"],
	"screen": ["Westville", "NE", "camera", "Screen the tape at the gallery"],
	"pet": ["Prospect Hill", "NE", "pet", "Adopt a pixel pigeon"],
	"dial": ["Whitneyville", "NW", "pc", "Wake the family PC"],
	"line": ["Whitneyville", "SE", "bell", "Claim the phone line"],
	"dress": ["Grand Avenue", "SW", "coat", "Sample a viral coat"],
	"shadow": ["Grand Avenue", "NE", "print", "Photograph in shade"],
	"sun": ["Grand Avenue", "NW", "camera", "Try the warm lamp"],
	"clock": ["Mill River", "SW", "clock", "Check the time slip"],
	"hand": ["Old Quarry", "@iron_chute", "", "Pull the minute hand free"],
	"footage": ["Long Wharf", "SE", "camera", "Play the first frame"],
	"lens": ["East Shore Deep", "D", "camera", "Salvage the film can", 8.0],
	"edit": ["Long Wharf", "NW", "bars", "Thread the last reel"],
	"amber": ["West Rock", "SE", "print", "Study the amber sample"],
	"fossil": ["West Rock", "@fossil_hall", "", "Make a fossil rubbing"],
	"moth": ["West Rock", "@moth_chamber", "", "Compare wing prints"],
	"code": ["East Rock", "SW", "pc", "Read the green terminal"],
	"glass": ["East Rock", "@glass_grotto", "", "Look behind the falling digits"],
	"mirror": ["East Rock", "@mirror_pool", "", "Follow the reflection"],
	"eye": ["East Rock", "@gypsum_eye", "", "Follow the light"],
	"jump": ["The Hill", "SW", "camera", "Arm a loop camera"],
	"landing": ["The Hill", "SE", "tape", "Save the jump"],
	"finale": ["New Haven Green", "SE", "mural", "Pull the mural’s dust sheet"],
	"coin": ["Beaver Hills", "NW", "arcade", "Inspect the coin return"],
	"stool": ["East Rock Heights", "SW", "arcade", "Check the high scores"],
	"crate": ["Quinnipiac Meadows", "NE", "deck", "Flip a blank sleeve"],
	"rent": ["The Hill", "NW", "pc", "Read a 1999 listing"],
	"page": ["Dwight", "NE", "pet", "Read a pocket pager"],
	"buffer": ["Whitneyville", "SW", "tv", "Refresh a video"],
	"watch": ["Wooster Square", "SE", "clock", "Inspect a stopped watch"],
	"chat": ["Prospect Hill", "SW", "pc", "Open the neighborhood chat"],
	"loaf": ["Grand Avenue", "SE", "camera", "Check the bakery feed"],
	"floppy": ["Lake Wintergreen Deep", "D", "pc", "Rescue a floppy disk", 7.0],
	"void": ["West River Deep", "D", "tv", "Check a glowing screen", 9.0],
	"fog": ["Old Quarry", "@signal_cairn", "", "Read a movie rental receipt"],
}
# One-shot finds are readable in the phone after collection.
const FINDS := {
	"coin": ["One more quarter", "1982. A quarter tied to fishing line. The cabinet has reeled in a tiny striped bass."],
	"stool": ["High society", "AAA holds every record since 1986. A booster seat under the cabinet says ‘Amara A. Adams, age six.’"],
	"crate": ["White label", "The crate says ‘Rare 12-inch, Dixwell, 1994.’ Inside is a clean cardboard circle where somebody ate a pie."],
	"rent": ["Y2K", "The rent rolled back to $19.00 in January. The landlord fixed the millennium bug by lunch."],
	"page": ["143", "A pager flashes 143. Under the battery, the same three words June wrote in every one of Ruth’s birthday cards."],
	"buffer": ["Dial-up exclusive", "The last frame of a 2006 skate video just loaded. The kid landed it. His kid is filming the sequel."],
	"watch": ["The queue", "The wait for a pie stopped this watch in ’85. The hostess says you’re up next."],
	"chat": ["Local legend", "The neighborhood app has 81 posts about a suspicious goat. All but one are by the goat."],
	"loaf": ["Is it cake?", "The phone, the cutting board and the baker’s apron were cake. The loaf was a real cat."],
	"floppy": ["Save icon", "A child on the dive boat thinks somebody 3D printed the save button. Sol asks for his disk back."],
	"void": ["Endless scroll", "The feed ends nine metres down. A handwritten sign says ‘You’re all caught up. Go outside.’"],
	"fog": ["Director’s cut", "A 1980s rental lists four sequels to Fog on Route 6. The director’s cut shows one clear day."],
}
const FINALE := "Everybody on the wall"
const SIGNAL := ["snow", "bars", "bars", "snow"]
const LIMIT := 22.0
const RADIUS := 3.8
var book: Dictionary
var sites: Dictionary
var targets := {}
var points := {}
var nearby := ""
var feet := Vector3.INF
var room := ""
var water := 0.0
var night := false
var vintage := false
var scene := Props.new()

func setup(record: Dictionary, locations: Dictionary) -> void:
	book = record.get_or_add("b_sides", {})
	book.get_or_add("done", {})
	book.get_or_add("stage", {})
	sites = locations
	feet = Vector3.INF
	room = ""
	nearby = ""
	points.clear()
	for key in STOPS:
		var row: Array = STOPS[key]
		if not sites.has(row[0]): continue
		var at: Array = sites[row[0]]
		var p := Vector3(at[0], 0., at[1])
		var mark: String = row[1]
		if mark == "D":
			p += Vector3(5., -.35 - float(row[4]), -4.)
		elif mark.begins_with("@"):
			p.z += 4.5
		else:
			p += Vector3(-20 if "W" in mark else 20, 0., -20 if "N" in mark else 20)
		points[key] = p
	_refresh()

func visuals(parent: Node3D) -> void:
	scene.attach(parent)
	_update_scene()

func _update_scene() -> void:
	scene.update(feet, room, targets, points, STOPS, book.done.size(), book.done.has("finale"))

func _stage(job: String) -> int:
	return int(book.stage.get(job, 0))

func _next(job: String) -> Array:
	if not _stage(job): return [job]
	match job:
		"pie": return ["door"] if book.timer > 0. else ["pie"]
		"tv": return ["snow", "bars"]
		"film": return ["print"] if _stage(job) == 2 else ["film"]
		"block": return ["mic", "floor", "paint"].filter(func(key): return not book.stamps.has(key))
		"tape": return ["benefit", "screen"]
		"dial": return ["line"]
		"dress": return ["sun"] if _stage(job) == 2 else ["shadow"]
		"clock": return ["clock"] if _stage(job) == 2 else ["hand"]
		"footage": return ["edit"] if _stage(job) == 2 else ["lens"]
		"amber": return ["moth"] if _stage(job) == 2 else ["fossil"]
		"code": return ["mirror", "eye"] if _stage(job) == 2 else ["glass"]
		"jump": return ["landing"]
	return [job]

func _refresh() -> void:
	scene.last = Vector3.INF
	targets.clear()
	for job in JOBS.keys() + FINDS.keys():
		if book.done.has(job): continue
		for key in _next(job):
			if points.has(key): targets[key] = job
	if book.done.size() == JOBS.size() + FINDS.size() and points.has("finale"):
		targets.finale = "finale"
	nearby = _nearest()
	_update_scene()

func _cave(key: String) -> String:
	var marker: String = STOPS[key][1]
	return marker.substr(1) if marker.begins_with("@") else ""

func _distance(key: String) -> float:
	var offset: Vector3 = points[key] - feet
	return Vector2(offset.x, offset.z).length()

func _nearest() -> String:
	if not feet.is_finite(): return ""
	for key in targets:
		if room != _cave(key): continue
		if room != "": return key
		var diving: bool = STOPS[key][1] == "D"
		if diving:
			if water < STOPS[key][4] - 1.5 or absf(feet.y - points[key].y) > 3.: continue
		elif absf(feet.y) > 2.5 or water > .5: continue
		if _distance(key) <= RADIUS: return key
	return ""

func tick(dt: float, pos: Vector3, cave_id: String, hour: float, past: bool, depth: float) -> void:
	var old := feet
	feet = pos
	room = cave_id
	water = depth
	night = hour < 6. or hour >= 18.
	vintage = past
	var step := pos.distance_to(old) if old.is_finite() else INF
	if _stage("pie") and book.timer > 0.:
		book.timer = maxf(0., book.timer - dt)
		if book.timer == 0.: _refresh()
	nearby = _nearest()
	if _stage("film") == 1:
		book.exposure = minf(3., book.exposure + dt) if nearby == "film" and step < .015 else 0.
	if _stage("pet") and room == "" and _distance("pet") <= 60. and step <= 11. * dt + .03:
		book.walked = minf(45., book.walked + Vector2(pos.x - old.x, pos.z - old.z).length())
	if _stage("dial"):
		book.cycle = fposmod(book.cycle + dt, 6.)
	if _stage("jump") and not book.landed:
		if nearby != "landing":
			book.air = false
		elif feet.y >= .48:
			book.air = true
		elif feet.y <= .32 and book.air:
			book.landed = true
	_update_scene()

func prompt() -> String:
	if nearby == "": return ""
	match nearby:
		"door": return "Serve the apizza  •  %.1f s" % book.timer
		"film":
			if _stage("film"):
				return "Take the portrait" if book.exposure >= 3. else "Hold still  •  %.1f s" % (3. - book.exposure)
		"pet":
			if _stage("pet"): return "Check pigeon  •  %d / 45 m" % int(book.walked)
		"line": return "Dial now  •  FREE" if book.cycle >= 3. else "Wait  •  BUSY"
		"clock":
			if _stage("clock"): return "Install the minute hand"
		"landing":
			if not book.landed: return "Jump here and land in frame"
		"print":
			if not night and not vintage: return "Darkroom opens at 18:00"
	return STOPS[nearby][3]

func _title(job: String) -> String:
	if job == "finale": return FINALE
	return FINDS[job][0] if FINDS.has(job) else JOBS[job][0]

func _message(line: String) -> Dictionary:
	return {"message":line, "cash":0, "news":""}

func _advance(job: String, stage: int, line: String) -> Dictionary:
	book.stage[job] = stage
	book.focus = job
	_refresh()
	return _message(line)

func _finish(job: String, line: String, news: String, bonus := 0) -> Dictionary:
	var amount := 5 if FINDS.has(job) else (150 if job == "finale" else int(JOBS[job][1]))
	book.done[job] = line
	book.stage.erase(job)
	if book.get("focus", "") == job: book.focus = ""
	_refresh()
	return {"message":line, "news":news, "cash":amount + bonus}

func interact() -> Dictionary:
	if nearby == "": return {}
	var key := nearby
	var job: String = targets[key]
	if FINDS.has(job): return _finish(job, FINDS[job][1], "")
	match key:
		"pie":
			book.timer = LIMIT
			return _advance(job, 1, "Eddie’s white clam pie. Ring the SW bell in Wooster Square within 22 seconds!")
		"door":
			var tip := 10 if book.timer >= 12. else 0
			var time := LIMIT - float(book.timer)
			return _finish(job, "Still hot in %.1f s!%s Eddie left two slices for the driver." % [time, " $10 tip." if tip else ""],
				"Wooster Square • Table two gets its pie before the waiter can say ‘apizza’.", tip)
		"tv":
			return _advance(job, 1, "1985 cable test. NE snow, SW bars, bars again, then snow. Tune both TVs on the Green.")
		"snow", "bars":
			var n := _stage(job) - 1
			if key != SIGNAL[n]:
				return _advance(job, 1, "Static! Start again with NE snow, then SW bars twice, then snow.")
			if n == 3:
				return _finish(job, "Channel Nine is live. A weather presenter points at you through the screen.",
					"New Haven Green • Public access returns after a forty-year commercial break.")
			return _advance(job, n + 2, "Channel Nine  •  %d / 4. Next, %s." % [n + 1, _signal(n + 1)])
		"film":
			if not _stage(job):
				book.exposure = 0.
				return _advance(job, 1, "Ruth’s camera takes three seconds. Stand still by the tripod, then take the portrait.")
			if book.exposure < 3.: return _message("Hold still by the tripod until the timer hits zero.")
			return _advance(job, 2, "A second face on the negative. Try the Westville SE darkroom after 18:00.")
		"print":
			if not night and not vintage: return _message("Too bright! Try 18:00–06:00 or catch the 1928 overlap.")
			var face := "You’re behind Ruth." if vintage else "Ruth is behind you."
			return _finish(job, face + " The same smile, almost a century apart.", "Westville • Portrait wins in two different years.")
		"block":
			book.stamps = []
			return _advance(job, 1, "The DJ kept a block-party flyer. Collect the three other signatures on Dixwell’s corners.")
		"mic", "floor", "paint":
			book.stamps.append(key)
			var voice: String = {"mic":"The MC signed in silver.", "floor":"The breaker left a sneaker print.", "paint":"The writer drew a skyline."}[key]
			if book.stamps.size() == 3:
				return _finish(job, voice + " DJ, MC, breaking and graffiti. All four on one bill.",
					"Dixwell • Four friends reunite to reprint a 1994 block-party flyer.")
			return _advance(job, 1, voice + " %d / 4." % (book.stamps.size() + 1))
		"tape":
			return _advance(job, 1, "Last copy of a 1988 home movie. Donate in Dwight SE or give it a Westville NE premiere.")
		"benefit": return _finish(job, "The library waives 13,000 late fees. Someone recognizes her dad on the tape.",
			"Dwight • Library starts a free family film archive.")
		"screen": return _finish(job, "Standing ovation. Half the audience remembers the day it was shot.",
			"Westville • A neighborhood home movie sells out three screenings.")
		"pet":
			if not _stage(job):
				book.walked = 0.
				return _advance(job, 1, "1997 pocket pet. Walk 45 m within 60 m of this post, then bring the pigeon back.")
			if book.walked < 45.: return _message("Still needs %d m of exercise near the post." % ceili(45. - book.walked))
			return _finish(job, "It evolved into a parking inspector. Your first ticket is a warning.",
				"Prospect Hill • Tiny digital bird takes city job.")
		"dial":
			book.cycle = 0.
			return _advance(job, 1, "Someone’s on the landline. Try Whitneyville SE and dial when the line reads FREE.")
		"line":
			if book.cycle < 3.: return _message("Busy! Let them finish talking, then try again on FREE.")
			return _finish(job, "Online! Your first download is a picture of this very phone. Only six hours left.",
				"Whitneyville • The 56K club welcomes its second member.")
		"dress":
			return _advance(job, 1 if not night else 2, "The chat can’t agree on this coat. " + ("Try the NE shade." if not night else "Try the NW warm lamp."))
		"shadow", "sun":
			var color := "Blue and black" if key == "shadow" else "White and gold"
			return _finish(job, color + " now. Kit cuts the coat in half. Both sides sell out.",
				"Grand Avenue • One coat becomes two bestsellers.")
		"clock":
			if not _stage(job):
				return _advance(job, 1, "Clock ran 88 minutes fast. Look for its hand at Iron Chute via Old Quarry and Pump Room.")
			return _finish(job, "The clock strikes 1985. A stainless-steel taxi pulls up, right on time.",
				"Mill River • Frankie takes a fare from yesterday and gets tipped in tomorrow’s stamps.")
		"hand": return _advance(job, 2, "‘Please wind by hand.’ Return it to Mill River SW.")
		"footage": return _advance(job, 1, "A fin approaches the camera. Find reel two at East Shore Deep, 8 m down, just NE of the buoy.")
		"lens": return _advance(job, 2, "The can says ‘Do we need a bigger lens?’ Return to Long Wharf NW to find out.")
		"edit": return _finish(job, "Freeze frame. The fin is a rubber glove. Nell waves from the next frame.",
			"Long Wharf • Local diver admits to thirty years of sea monster sightings.")
		"amber": return _advance(job, 1, "The theme park wants a dinosaur. Inside West Rock, take a rubbing at Fossil Hall.")
		"fossil": return _advance(job, 2, "Too many legs. Follow the side passage to Moth Chamber and compare the wings.")
		"moth": return _finish(job, "An ordinary moth, trapped in amber with an extraordinary appetite. The park buys six sweaters.",
			"West Rock • Dinosaur attraction pivots to knitwear.")
		"code": return _advance(job, 1, "The screensaver is leaking through the stone. Look behind the digits in Glass Grotto.")
		"glass": return _advance(job, 2, "Past Salt Steps, choose Mirror Pool for the reflection or Gypsum Eye for the light.")
		"mirror": return _finish(job, "The reflection trails you by a frame. You wave. It waves first.",
			"East Rock • Mirror Pool now predicts the future by 16 milliseconds.")
		"eye": return _finish(job, "Pull the plug. A projector stops. The cave still glows.",
			"East Rock • Geologists cancel computer repair call.")
		"jump":
			book.air = false
			book.landed = false
			return _advance(job, 1, "Shoot a looping skate clip. Jump beside the SE tape on The Hill, land there, then save the shot.")
		"landing":
			if not book.landed: return _message("Jump in place by the tape. Keep your landing in frame.")
			return _finish(job, "Six seconds, three million loops. The top comment asks where you bought your shoes.",
				"The Hill • Local shoe shop sells out by noon.")
		"finale":
			return _finish(job, "The block painted you into the last panel. The mural stays on the Green.",
				"New Haven Green • Everybody on the Wall opens to the public. Admission is one good story.")
	return {}

func _signal(n: int) -> String:
	return "NE snow" if SIGNAL[n] == "snow" else "SW bars"

func _hint(key: String) -> String:
	var job: String = targets[key]
	if _stage(job):
		match job:
			"pie":
				if book.timer <= 0.: return "Pie went cold. Pick up a fresh one."
				return "Ring the bell  •  %.1f s left" % book.timer
			"tv": return "Snow, bars, bars, snow. Next, " + _signal(_stage(job) - 1)
			"film":
				return "Darkroom 18:00–06:00 or 1928" if key == "print" else "Stand still 3 s, then shoot"
			"pet": return "Walk 45 m near the post, then return  •  %d m" % int(book.walked)
			"block": return "%s  •  %d / 4" % [STOPS[key][3], book.stamps.size() + 1]
			"dial": return "Dial when the line is FREE"
			"jump": return "Save your clip" if book.landed else "Jump and land beside the tape"
			"clock":
				if key == "clock": return "Replace the minute hand"
	return STOPS[key][3]

func _address(key: String) -> String:
	var row: Array = STOPS[key]
	if _cave(key): return "%s via %s" % [_cave(key).capitalize(), row[0]]
	if row[1] == "D": return "%s • 5 m E, 4 m N of buoy • %d m down" % [row[0], int(row[4])]
	return "%s %s" % [row[0], row[1]]

func _bearing(key: String) -> String:
	if not feet.is_finite() or room != "": return ""
	var d: Vector3 = points[key] - feet
	var sector := posmod(roundi(atan2(d.x, -d.z) / (PI / 4.)), 8)
	var heading: String = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"][sector]
	return "  •  %d m %s" % [roundi(_distance(key)), heading] if _distance(key) > 2. else ""

# Return one row per story even when the current step offers a choice.
func _ranked() -> Array:
	var claimed := {}
	for key in targets:
		var job: String = targets[key]
		if job == "tv" and _stage(job) and key != SIGNAL[_stage(job) - 1]: continue
		var score := (0. if job == book.get("focus", "") else 1.) if _stage(job) else (3. if FINDS.has(job) else 2.)
		if feet.is_finite(): score += minf(.99, _distance(key) / 10000.)
		if claimed.has(job) and claimed[job].score <= score: continue
		claimed[job] = {"key":key, "score":score}
	var ranked := claimed.values()
	ranked.sort_custom(func(a, b): return a.score < b.score)
	return ranked

func lead() -> Dictionary:
	if targets.is_empty(): return {}
	var key: String = _ranked()[0].key
	return _destination(key)

func live_lead(cached: Dictionary) -> Dictionary:
	var key: String = cached.get("stop", "")
	if key == "door" and targets.has("pie"): return _destination("pie")
	if key in ["door", "pet", "landing"] and targets.has(key): return _destination(key)
	return cached

func _destination(key: String) -> Dictionary:
	var site: String = STOPS[key][0]
	var depth := 0.
	if STOPS[key][1] == "D":
		depth = STOPS[key][4]
		site = site.trim_suffix(" Deep")
		if site != "East Shore": site += " Shore"
	return {"title":_title(targets[key]), "site":site, "pos":points[key], "cave":_cave(key),
		"hint":_hint(key), "kind":"secret", "depth":depth, "stop":key}

func journal() -> Array[String]:
	var total := FINDS.size() + JOBS.size()
	var rows: Array[String] = ["B-SIDES  /  %d of %d  •  13 stories + 12 finds" % [mini(book.done.size(), total), total]]
	if not book.done.has("finale"):
		rows.append("Follow the pink tags. Finish the collection to unveil the mural on New Haven Green.")
	var group := ""
	for row in _ranked():
		var key: String = row.key
		var job: String = targets[key]
		var label := "FINDS" if FINDS.has(job) else ("IN PROGRESS" if _stage(job) else "RUMORS")
		if group != label:
			rows.append(label)
			group = label
		var entry := "%s  /  %s%s\n%s" % [_title(job), _address(key), _bearing(key), _hint(key)]
		if _stage(job) and job != "tv":
			for other in _next(job):
				if other != key and targets.has(other): entry += "\n%s  •  %s" % [_address(other), _hint(other)]
		rows.append(entry)
	if not book.done.is_empty():
		rows.append("SOUVENIRS")
		var ids: Array = book.done.keys()
		ids.reverse()
		for job in ids: rows.append(_title(job) + "  /  " + book.done[job])
	return rows
