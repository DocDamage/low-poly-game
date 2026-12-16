extends RefCounted
## The original story rows are permanent save anchors. A case starts AFTER one
## of them. A ~ separates two readings of a field, keyed to the previous choice.
const FILES = preload("res://scripts/story/cases_west.gd").FILES + preload("res://scripts/story/cases_east.gd").FILES

static func expand(original:Array) -> Array:
	var expanded=[]
	var previous={}
	for beat in original:
		expanded.append(beat)
		for file in FILES:
			if file[0]!=beat.id:continue
			var rows=file[3].split("\n",false)
			var lead=file[2]
			var fork=previous.get(lead,"")
			for i in rows.size():
				var fields=rows[i].split("|")
				var last=i==rows.size()-1
				var id="case_%s_%02d"%[beat.id,i+1]
				var node={
					"id":id, "title":file[1], "lead":lead, "step":i+1, "steps":rows.size(),
					"options":file.slice(4,6) if last else [],
					"aftermath":file.slice(6,8) if last else [],
					"fork":fork, "alt":{}
				}
				for j in fields.size():
					var key=["place","task","who","line","game"][j]
					var versions=fields[j].split("~")
					node[key]=versions[0]
					if versions.size()>1:node.alt[key]=versions[1]
				expanded.append(node)
				if last:previous[lead]=id
	return expanded

static func resolve(node:Dictionary,choices:Dictionary) -> Dictionary:
	if not node.has("fork") or node.alt.is_empty() or choices.get(node.fork,0)!=1:return node
	return node.merged(node.alt,true)

# Legacy chapter indices refer to the short script, including chapter checkpoints.
# New saves use a stable ID so inserted leads cannot move an in-progress player.
static func restore_index(d:Dictionary,chapter:Array):
	var wanted=d.get("lead_id","")
	if wanted=="":
		var originals=chapter.filter(func(b):return not b.has("lead"))
		wanted=originals[clampi(int(d.index),0,originals.size()-1)].id
	var index=chapter.find_custom(func(b):return b.id==wanted)
	d.index=maxi(0,index)
	d.lead_id=chapter[d.index].id

static func result(story,b,choice:int):
	var d=story.state()
	var who=b.lead
	var message=b.aftermath[choice]
	story.adjust(who,1)
	story.send(who,message)
	d.get_or_add("reports",[]).push_front({"title":b.title,"who":who,"choice":b.options[choice],"line":message})
	d.evidence.push_front("%s   /   %s\n%s"%[b.title,who,message])
	if b.title==last_title(who):
		d.calls.append(who)
		story.news(who+"   /   "+message)
		if choice==0:
			# The volunteer signs immediately, once, before the public vote.
			d.get_or_add("allies",[]).append(who)
			if who not in d.get("campaigners",[]):
				d.get_or_add("campaigners",[]).append(who)
				d.votes+=1
		else:
			story.Life.post(story.city(),story.player(),150,b.title+" • commission")

static func last_title(who:String) -> String:
	for i in range(FILES.size()-1,-1,-1):
		if FILES[i][2]==who:return FILES[i][1]
	return ""
