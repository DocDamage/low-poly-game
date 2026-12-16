extends RefCounted
## One shuffle bag per event, retained across world loads.
var events:={}
var counts:={}
var bags:={}
var previous:={}
var cache:={}
var hot:={}
var rng:=RandomNumberGenerator.new()

func initialize() -> void:
	rng.randomize()
	for folder in ["CityAudio","CityAudio_B","CityAudio_C"]:
		var base:String="res://"+folder+"/"
		var rows=JSON.parse_string(FileAccess.get_file_as_string(base+"Catalog.json"))
		counts[folder]=0
		if not rows is Array:
			push_error("Missing catalog "+base)
			continue
		for take in rows:
			take.path=base+take.file
			var ogg=take.path.get_basename()+".ogg"
			if ResourceLoader.exists(ogg):take.path=ogg
			take.get_or_add("slot",take.id)
			take.get_or_add("pack","A")
			if not ResourceLoader.exists(take.path):
				push_error("Missing sound "+take.path)
				continue
			events.get_or_add(take.event,[]).append(take)
			counts[folder]+=1
			if take.mode=="Screen":
				hot[take.id]=stream(take)
	if events.size()!=295:push_error("Incomplete audio catalog "+str(counts))

func pick(event:String) -> Dictionary:
	if not events.has(event):
		push_error("Unknown sound "+event)
		return {}
	var bag:Array=bags.get_or_add(event,[])
	if bag.is_empty():
		bag.append_array(events[event])
		for i in range(bag.size()-1,0,-1):
			var j:=rng.randi_range(0,i)
			var tmp=bag[j]
			bag[j]=bag[i]
			bag[i]=tmp
	var last:Dictionary=previous.get(event,{})
	var best:=0
	var score:=-1
	for i in bag.size():
		var t:Dictionary=bag[i]
		var value:=4*int(t.id!=last.get("id"))+2*int(t.slot!=last.get("slot"))+int(t.pack!=last.get("pack"))
		if value>score:
			best=i
			score=value
			if value==7:break
	previous[event]=bag.pop_at(best)
	return previous[event]

func stream(take:Dictionary) -> AudioStream:
	if hot.has(take.id):return hot[take.id]
	var clip:AudioStream=cache.get(take.id)
	if clip:
		cache.erase(take.id)
	else:
		clip=load(take.path)
		if clip is AudioStreamOggVorbis:
			clip.loop=take.loop
			clip.loop_offset=0
		elif clip is AudioStreamWAV:
			clip.loop_mode=AudioStreamWAV.LOOP_FORWARD if take.loop else AudioStreamWAV.LOOP_DISABLED
			if take.loop:clip.loop_end=roundi(clip.get_length()*clip.mix_rate)
		else:
			push_error("Could not decode "+take.path)
			return null
	cache[take.id]=clip
	if cache.size()>36:cache.erase(cache.keys()[0])
	return clip
