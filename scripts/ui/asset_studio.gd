extends Node
const Traits=preload("res://scripts/catalog/asset_traits.gd")
const PREFABS="user://city_prefabs.json"
var main
var drawer: AssetDrawer
var ed: WorldEditor
var filters:={}
var signatures:={}
var revision:=0
var searching:=false
var quick:=HBoxContainer.new()
var hot:=HBoxContainer.new()
var toggle:=Button.new()
var prefabs: Dictionary={}
var library: Dictionary={}
var slots: Dictionary={}

func setup(p_main) -> void:
	main=p_main
	drawer=main.drawer
	ed=main.editor
	prefabs=WBUtil.read_json(PREFABS,{})
	library=Settings.get_value("collections",{})
	slots=Settings.get_value("hotbar",{})
	var bar=drawer._pack.get_parent()
	drawer._status.custom_minimum_size.x=40
	drawer._pack.clip_text=true
	drawer._pack.custom_minimum_size.x=170
	drawer._search.custom_minimum_size.x=165
	toggle.tooltip_text="Visual search, size, color, style, collections and prefabs"
	toggle.text="Filters"
	toggle.pressed.connect(open)
	bar.add_child(toggle)
	bar.move_child(toggle,3)
	drawer.get_child(0).add_child(quick)
	drawer.get_child(0).move_child(quick,1)
	for key in ["Buildings","Roads","Nature","Vehicles","Props","Favorites","Recent"]:
		var tab:=_button(quick,key,func():
			var idx:=drawer._cat_keys.find(key)
			if idx>=0:
				drawer._cats.select(idx)
				drawer._on_cat(idx))
		tab.flat=true
		tab.focus_mode=Control.FOCUS_NONE
		tab.toggle_mode=true
		tab.custom_minimum_size.x=82
	quick.visible=not drawer.collapsed
	drawer.collapse_toggled.connect(func(c): quick.visible=not c)
	drawer.get_child(0).add_child(hot)
	drawer.get_child(0).move_child(hot,2)
	drawer.collapse_toggled.connect(func(c): hot.visible=not c and not slots.is_empty())
	refresh_hot()
	Catalog.catalog_changed.connect(func(): signatures.clear())
	Thumbnails.thumbnail_ready.connect(func(id): signatures.erase(id))
	drawer.studio=self
	drawer.refresh()

func refresh_hot() -> void:
	for child in hot.get_children():
		hot.remove_child(child)
		child.queue_free()
	hot.visible=not slots.is_empty() and not drawer.collapsed
	for index in 9:
		var key:=str(index+1)
		var id:=String(slots.get(key,""))
		var b:=Button.new()
		b.size_flags_horizontal=Control.SIZE_EXPAND_FILL
		b.clip_text=true
		b.text=key+"  "+String(Catalog.get_asset(id).get("name","—"))
		b.tooltip_text="Alt+"+key+"  "+b.text+"   •   Right-click to clear"
		b.disabled=id==""
		b.pressed.connect(func(): activate(key))
		b.gui_input.connect(func(event):
			if event is InputEventMouseButton and event.pressed and event.button_index==MOUSE_BUTTON_RIGHT:
				slots.erase(key)
				save_slots())
		hot.add_child(b)

func activate(key: String) -> void:
	if slots.has(key):
		ed.arm_stamp(slots[key])
		main.viewport_panel.grab_focus()

func save_slots() -> void:
	Settings.set_value("hotbar",slots.duplicate())
	refresh_hot()

func _choice(box: VBoxContainer,label: String,options: Array,current: String) -> OptionButton:
	var pick:=OptionButton.new()
	for key in options:
		pick.add_item(key)
	pick.select(maxi(0,options.find(current)))
	Dialogs._row(box,label,pick)
	return pick

func _button(box: Container,label: String,callable: Callable) -> Button:
	var b:=Button.new()
	b.text=label
	b.pressed.connect(callable)
	box.add_child(b)
	return b

func open() -> void:
	var dialog:=AcceptDialog.new()
	dialog.title="Asset studio"
	var tabs:=TabContainer.new()
	dialog.add_child(tabs)
	var f:=VBoxContainer.new()
	f.name="Search"
	tabs.add_child(f)
	var inputs:={}
	for label in ["Max width","Max depth","Max height","Min floors","Max floors"]:
		var spin:=Dialogs._spin(0,2000,1,filters.get(label,0),"m" if label.begins_with("Max ") and not label.ends_with("floors") else "")
		inputs[label]=spin
		Dialogs._row(f,label,spin)
	var color:=_choice(f,"Main color",["Any"]+Traits.HUES+["Black","Gray","White"],filters.get("color","Any"))
	var style:=_choice(f,"Building style",["Any"]+Traits.STYLES.keys()+["Other"],filters.get("style","Any"))
	var collection:=_choice(f,"Collection",["Any"]+library.keys(),filters.get("collection","Any"))
	var normalize:=CheckBox.new()
	normalize.text="Normalize scale for new placements"
	normalize.button_pressed=Settings.get_value("normalize",false)
	normalize.toggled.connect(func(v):
		Settings.set_value("normalize",v)
		if ed.placement.active:
			ed.placement.user_scale=Traits.normalized(ed.placement.entry) if v else 1.0)
	f.add_child(normalize)
	var note:=Label.new()
	note.text="Zero removes a limit. Floors use 3.2 m per story. Style and scale\nuse asset names and tags. Color and similarity use thumbnails."
	f.add_child(note)
	_button(f,"Apply to current results",func():
		filters={"color":color.text,"style":style.text,"collection":collection.text}
		if collection.selected>0:drawer._category=""
		for label in inputs:
			filters[label]=inputs[label].value
		drawer.refresh()
		dialog.hide())
	_button(f,"Find visually similar to selected asset",func():
		filters={"like":drawer._current}
		drawer._category=""
		drawer._search.clear()
		drawer._pack.select(0)
		drawer.refresh()
		dialog.hide()).disabled=drawer._current==""
	_button(f,"Clear filters",func():
		filters.clear()
		drawer.refresh()
		dialog.hide())
	var manage:=VBoxContainer.new()
	manage.name="Organize"
	tabs.add_child(manage)
	var label:=LineEdit.new()
	label.placeholder_text="Collection or prefab name"
	manage.add_child(label)
	var ids:=drawer.grid.selected.keys()
	_button(manage,"Add %d drawer items to collection" % ids.size(),func():
		var key:=label.text.strip_edges()
		if key.is_empty() or key in ["Any","Choose"]: return
		var list: Array=library.get(key,[])
		for id in ids:
			if not list.has(id): list.append(id)
		library[key]=list
		Settings.set_value("collections",library.duplicate(true))
		dialog.hide()).disabled=ids.is_empty()
	var group:=_choice(manage,"Edit collection",["Choose"]+library.keys(),"")
	_button(manage,"Remove drawer selection from collection",func():
		if group.selected<1: return
		for id in ids: library[group.text].erase(id)
		if library[group.text].is_empty(): library.erase(group.text)
		Settings.set_value("collections",library.duplicate(true))
		filters.clear()
		drawer.refresh()
		dialog.hide())
	var slot:=_choice(manage,"Hotbar slot",["1","2","3","4","5","6","7","8","9"],"1")
	_button(manage,"Pin selected asset to slot",func():
		slots[slot.text]=ids[0]
		save_slots()
		dialog.hide()).disabled=ids.size()!=1
	_button(manage,"Save world selection as new prefab",func():
		if save_prefab(label.text.strip_edges()):
			dialog.hide()
		else:
			label.placeholder_text="Enter a unique name"
			label.clear()).disabled=ed.selection.selected.is_empty()
	var prefab:=_choice(manage,"Saved prefab",prefabs.keys(),"")
	_button(manage,"Place prefab at view center",func():
		dialog.hide()
		place_prefab(prefab.text,ed.rig.target)).disabled=prefabs.is_empty()
	_button(manage,"Replace all instances of selected world model with drawer item",func():
		replace_all(ids[0])
		dialog.hide()).disabled=ids.size()!=1 or ed.selection.selected.size()!=1
	_button(manage,"Randomize selected building colors",func():
		colorize(false)
		dialog.hide()).disabled=ed.selection.selected.is_empty()
	_button(manage,"Restore original building colors",func():
		colorize(true)
		dialog.hide()).disabled=ed.selection.selected.is_empty()
	main.add_child(dialog)
	dialog.visibility_changed.connect(func():
		if not dialog.visible: dialog.queue_free())
	dialog.popup_centered(Vector2i(560,540))

func apply(ids: Array) -> Array:
	revision+=1
	for child in quick.get_children():child.set_pressed_no_signal(drawer._category==child.text)
	searching=false
	toggle.text="Filters" if filters.is_empty() else "Filters •"
	if filters.is_empty():
		return ids
	var filtered: Array=[]
	var like_layer:=String(Catalog.get_asset(String(filters.get("like",""))).get("layer",""))
	var collection:String=filters.get("collection","Any")
	var group:Array=library.get(collection,[])
	var style:String=filters.get("style","Any")
	var like:String=filters.get("like","")
	for id in ids:
		if collection!="Any" and not group.has(id): continue
		var e:=Catalog.get_asset(id)
		if like!="" and e.layer!=like_layer: continue
		if style!="Any" and (e.layer!="structure" or Traits.style(e)!=style): continue
		var size:=WBUtil.arr_to_vec3(e.size)
		if Settings.get_value("normalize",false): size*=Traits.normalized(e)
		var floors:=maxi(1,roundi(size.y/3.2)) if e.layer=="structure" else 0
		if floors<filters.get("Min floors",0) or (filters.get("Max floors",0)>0 and (floors==0 or floors>filters["Max floors"])): continue
		if _over("Max width",size.x) or _over("Max depth",size.z) or _over("Max height",size.y): continue
		filtered.append(id)
	if like!="" or filters.get("color","Any")!="Any":
		searching=true
		_visual.call_deferred(filtered,revision,like)
		return []
	return filtered

func _over(label:String,v:float) -> bool:
	return filters.get(label,0)>0 and v>float(filters[label])

func _visual(ids: Array,token:int,like:String) -> void:
	if token!=revision: return
	var result: Array=[]
	var scores:={}
	var deadline:=Time.get_ticks_usec()+4500
	if like!="":
		ids.erase(like)
		ids.push_front(like)
	for i in ids.size():
		var id:String=ids[i]
		if not signatures.has(id):
			var path:=Catalog.thumb_path(Catalog.get_asset(id))
			if Thumbnails.enabled and not FileAccess.file_exists(path):
				Thumbnails.request(id,true)
				for frame in 180:
					await get_tree().process_frame
					if token!=revision: return
					if FileAccess.file_exists(path) or Thumbnails._failed.has(id): break
			var sig:=Traits.thumbnail(path)
			if not sig.is_empty(): signatures[id]=sig
		if like!="" and signatures.has(like) and signatures.has(id) and id!=like:
			scores[id]=Traits.distance(signatures[id].vector,signatures[like].vector)
			result.append(id)
		elif like=="" and signatures.get(id,{}).get("color","")==filters.get("color","Any"):
			result.append(id)
		if Time.get_ticks_usec()>deadline:
			drawer._count.text="Comparing %d/%d" % [i,ids.size()]
			await get_tree().process_frame
			if token!=revision: return
			deadline=Time.get_ticks_usec()+4500
	if like!="":
		result.sort_custom(func(a,b):return scores[a]<scores[b])
		result=result.slice(0,100)
		if not signatures.has(like):
			ed.message.emit("Render the selected asset thumbnail first.","warn")
	drawer.grid.set_items(result)
	drawer._count.text="%d shown" % result.size()
	searching=false

func save_prefab(key: String) -> bool:
	if key.is_empty() or prefabs.has(key) or ed.selection.selected.is_empty(): return false
	var box:=ed.selection.selection_aabb()
	var center:=box.get_center()
	center.y=box.position.y
	var records:=ed.world.get_records(ed.selection.selected).duplicate(true)
	for r in records:
		r.position=WBUtil.vec3_to_arr(WBUtil.arr_to_vec3(r.position)-center)
		r.erase("uid")
	prefabs[key]=records
	if WBUtil.write_json(PREFABS,prefabs)!=OK:
		prefabs.erase(key)
		return false
	return true

func place_prefab(key: String,target: Vector3) -> bool:
	var copies: Array=prefabs.get(key,[]).duplicate(true)
	if copies.is_empty(): return false
	target.y=ed.world.ground_y(Vector2(target.x,target.z))
	for r in copies:
		var p:=WBUtil.arr_to_vec3(r.position)+target
		var size:=WBUtil.arr_to_vec3(r.asset.size)*WBUtil.arr_to_vec3(r.scale)
		var aabb:=Transform3D(Basis(Vector3.UP,deg_to_rad(r.rotation_deg[1])),p)*GridMath.natural_aabb(size)
		var valid:=ed.world.validate(aabb,Rect2(aabb.position.x,aabb.position.z,aabb.size.x,aabb.size.z),r.layer)
		if not valid.ok:
			ed.message.emit("Move the view center to an open site. "+String(valid.reason),"warn")
			return false
		r.position=WBUtil.vec3_to_arr(p)
		r.uid=ed.world.new_uid()
		r.erase("road_tile")
		r.erase("road_decor")
	ed.history.commit("Place "+key,[],copies)
	ed.selection.set_selection(copies.map(func(c):return c.uid))
	return true

func replace_all(id:String) -> void:
	var source:=ed.world.get_object(ed.selection.selected[0]).asset_id
	var before: Array=[]
	var after: Array=[]
	var e:=Catalog.get_asset(id)
	for o in ed.world.objects.values():
		if o.asset_id!=source or o.extra.get("locked",false): continue
		before.append(o.to_record())
		var r:Dictionary=o.to_record()
		r.asset={"id":id}
		r.layer=e.layer
		for key in ["road_tile","road_kit","road_decor","parcel"]:
			r.erase(key)
		if Settings.get_value("normalize",false):
			r.scale=WBUtil.vec3_to_arr(Vector3.ONE*Traits.normalized(e))
		after.append(r)
	ed.history.commit("Replace %d instances"%after.size(),before,after)

func colorize(reset:bool) -> void:
	var before:=ed.world.get_records(ed.selection.selected).filter(func(r):return r.layer=="structure")
	var after:=before.duplicate(true)
	for r in after:
		if reset: r.erase("variant")
		else: r.variant=Color.from_hsv(randf(),0.45,1.0).to_html(false)
	ed.history.commit("Building colors",before,after)
