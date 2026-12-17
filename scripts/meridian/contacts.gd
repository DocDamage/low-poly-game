extends RefCounted
## Side meetings use the existing animated cast and Book's real schedules.
## They never pause/reset the main campaign or grant mission progress.
const Book=preload("res://scripts/story/avalon_book.gd")
const Endings=preload("res://scripts/meridian/endings.gd")
var pilot

func setup(owner) -> void:pilot=owner

func selection() -> Dictionary:return pilot.data().get("tracked_contact",{})
func active() -> bool:return not selection().is_empty()
func subject() -> String:return str(selection().get("person",""))
func place() -> String:
	var selected:=selection()
	if selected.has("anchor"):return str(selected.anchor)
	if Book.PEOPLE.has(subject()):return Book.address(subject(),pilot.story.cam.hour)
	return ""

func day() -> int:return int(pilot.story.city().get("day",0))
func trust(who: String) -> int:return int(pilot.data().bonds.get(who,0))
func status(who: String) -> String:
	if pilot.data().get("romance","")==who:return "Partner"
	if trust(who)>=4:return "Close friend"
	if trust(who)>=2:return "Friend"
	if trust(who)<=-2:return "Rival"
	return "Acquaintance"

func show_roster() -> void:
	var phone=pilot.story.phone
	phone.note("New Avalon • Contacts",true)
	phone.note("Meet existing residents where their daily schedules place them. Story meetings take precedence unless you track a contact.")
	phone.action("Return to main objective",clear)
	for who in Book.PEOPLE:
		phone.action("%s • %s • %s (%+d)"%[who,Book.address(who,pilot.story.cam.hour),status(who),trust(who)],track.bind("person",who))

func show_anchors() -> void:
	var phone=pilot.story.phone
	var e:=Endings.state(pilot.data())
	phone.note("Four historical anchors • %d / 4"%e.anchors.size(),true)
	phone.note("Inspect the existing original mystery locations. These evidence visits don't add invented inventory or set native expedition flags.")
	phone.action("Return to main objective",clear)
	for anchor in Endings.ANCHORS:
		if anchor in e.anchors:phone.note(anchor+" • recorded")
		else:phone.action("Track "+anchor,track.bind("anchor",anchor))

func track(kind: String,value: String) -> void:
	if not pilot.foreground() or int(pilot.data().era)==1928 or pilot.story.zone!="" or not pilot.progression.idle():return
	if (kind=="person" and Book.PEOPLE.has(value)) or (kind=="anchor" and value in Endings.ANCHORS):
		pilot.data().tracked_contact={kind:value}
		pilot.story.dirty()
		pilot.story.phone.close()

func clear() -> void:
	pilot.data().erase("tracked_contact")
	pilot.story.dirty()
	pilot.story.phone.open("Story")

func interact() -> bool:
	if not active():return false
	var s=pilot.story
	if not pilot.near():
		s.phone.open("Story")
		return true
	var selected:=selection()
	if selected.has("anchor"):
		var e:=Endings.state(pilot.data())
		if selected.anchor not in e.anchors:e.anchors.append(selected.anchor)
		s.notify(Book.SECRETS[selected.anchor])
		pilot.data().erase("tracked_contact")
		s.dirty(true)
		return true
	var who:=subject()
	if not Book.PEOPLE.has(who):return true
	var d: Dictionary=pilot.data()
	var last: int=int(d.visits.get(who,-1))
	var speech: String=str(Book.PEOPLE[who][4])
	var opts=["Listen and offer support","Tell them you need space"]
	if last==day():
		speech="We've spoken today. I'll be around tomorrow."
		opts=["See you tomorrow"]
	elif d.get("romance","")==who:
		speech+=" I'm glad we get to spend time together. Is this still what you want?"
		opts.append("End the relationship respectfully")
	elif trust(who)>=4 and who in Book.ROMANCE and d.get("romance","")=="":
		speech+=" I'd like to see you outside all this, if you feel the same."
		opts.append("Accept the invitation")
	s.ui.dialogue(who,speech,opts,answer.bind(who,opts.size()))
	return true

func answer(index: int,who: String,count: int) -> void:
	if not pilot.foreground() or subject()!=who or not pilot.near() or index<0 or index>=count:return
	var d: Dictionary=pilot.data()
	if int(d.visits.get(who,-1))!=day():
		if index==2:
			if d.get("romance","")==who:d.erase("romance")
			elif trust(who)>=4 and who in Book.ROMANCE and d.get("romance","")=="":d.romance=who
		else:d.bonds[who]=clampi(trust(who)+(1 if index==0 else -1),-4,10)
		d.visits[who]=day()
	pilot.story.notify(who+" • "+status(who))
	d.erase("tracked_contact")
	pilot.story.dirty(true)
