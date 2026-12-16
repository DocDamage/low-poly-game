extends RefCounted
# One actor per record. Doors and floor assignments use the same IDs as the map.
const HALLS=[[8,0],[3,1],[19,0],[7,0],[4,1],[2,1]]
const LABS=[[15,1],[16,0],[17,0],[21,0],[21,1],[15,0]]
const HOME=[[3,0],[6,0],[7,1],[8,1],[10,1],[13,1]]
const LUNCH=[[9,1],[10,0],[11,0],[2,0],[13,0],[14,0]]
const COURSES=["Optics","Natural history","Astronomy","Ecology","Fluid dynamics","Acoustics"]
const TOPICS=["A prism separates light by wavelength.","A fossil records the environment it formed in.","A spectrum reveals the elements in a star.","Salinity affects which species thrive.","Flow accelerates in a narrow channel.","A shorter string produces a higher pitch."]
const LAST=["Park","Reed","Ahmed","Doyle","Ito","Evans"]
const FIRST=["Alex","Parker","Morgan","Ali","Ash","Jess"]
const OFFICES=["Registrar","Bursar","Adviser"]
const BLOCKS=[0,390,450,540,615,690,750,835,920,1000,1080,1160,1260,1350]
var g
var members=[]
var total=0.
var slot=-1
var open=false
var chosen=0
var work=0
var count={}
var routes={}
var log=[]
var current_note=""
var follow=-1
var service_open=false
var files={}
var seed_day=-1
var caption=""
var saved
var day=0

func setup(game):
	g=game
	init_roster(g.life.record,city_minutes())
	for index in members.size():
		var p=members[index]
		p.body=g.tour.person(1200+index,{} if p.seat<6 else {"outfit":1,"style":p.group+1,"Coat":"425a76" if p.seat==6 else "7f3349"})
		p.body.hide()
		p.body.set_process(false)
		p.prop=g.tour.part("SampleVial" if p.seat!=7 else "CourseNotes",Vector3(0,-.27,-.045),p.body.elbows[1])
		p.prop.hide()
	schedule(true)
	g.campus.show()

func init_roster(record,minutes):
	saved=record
	work=int(saved.get("admin",0))
	files=saved.get("files",{})
	log=saved.get("reports",[])
	seed_day=int(saved.get("records_day",-1))
	total=minutes
	day=int(total/1440)
	for group in 6:
		for i in 7:add(group,i,"Professor" if i==6 else "Student")
	for i in 3:add(i,7,OFFICES[i])

func add(group,i,role):
	var name=FIRST[i]+" "+LAST[group] if i<6 else ("Prof. "+LAST[group] if i==6 else ["Mara Lane","Dev Hill","Toni West"][group])
	members.append({"role":role,"name":name,"group":group,"seat":i,"at":-1,"floor":0,"activity":"","route":PackedVector2Array(),"progress":0,"wait":0.,"work":0.,"stage":0,"tasks":0,"inside":false})

# Settle elapsed quarter hours without loading meshes or a viewport. Use the
# same class assignments, instructor checks and office queue as live play.
func settle(record,first,last):
	if last<=first:return
	if members.is_empty():init_roster(record,first)
	for quarter in range(floori(first/15)+1,floori(last/15)+1):
		total=quarter*15.
		update_period()
		for p in members:
			var d=plan(p,slot)
			p.at=d[0][0]
			p.floor=d[0][1]
			p.activity=d[1]
			p.inside=true
		if fmod(total,1440.)-BLOCKS[slot]>=15:
			for p in members:complete_task(p)
	remember()

func time_text():
	var minutes=int(total)%1440
	return "%02d:%02d"%[int(minutes/60),minutes%60]

func plan(p,k):
	var j=p.group
	var student=p.seat<6
	var office=p.seat==7
	var home=HOME[j] if student else [[6,1],[10,2],[3,2]][j%3]
	if k==0 or k==13:return [home,"Sleep"]
	if k==1:return [LUNCH[j],"Breakfast"]
	if k==5:return [LUNCH[j],"Lunch"]
	if k==10:return [LUNCH[j],"Dinner"]
	if k==12:return [home,"Wind down"]
	if office:
		if k==11:return [[20,0],"Choir practice"]
		if k==9:return [[4,0],"Staff briefing"]
		return [[22,0],["Process enrollment","Reconcile fees","Review study plans"][j]]
	var seminar=[HALLS[j],"Lecture"]
	var lab=[LABS[j],"Practical"]
	if k==2:return [HALLS[j],"Class prep" if not student else "Study group"]
	if k==3:return seminar if (j+day)%2==0 else lab
	if k==4:return lab if (j+day)%2==0 else seminar
	if k==6:return lab if (j+day)%2==0 else seminar
	if k==7:return seminar if (j+day)%2==0 else lab
	if k==8:
		if student and p.seat==day%6:return [[22,0],"Enrollment"]
		return [HALLS[j],"Office hours"]
	if k==9:return [[18,0] if j<2 else [12,0] if j<4 else [23,0],"Studio" if student else "Mark assignments"]
	if k==11:return [[5 if j==1 else 9 if j==3 else 20,0] if j%2 else [0 if j==0 else 1 if j==2 else 19,1 if j==4 else 0],"Choir practice" if j%2 else "Reading"]
	return [home,"Wind down"]

func update_period():
	day=int(total/1440.)
	if day!=seed_day:
		files={}
		work=0
		log=[]
		seed_day=day
	slot=0
	for i in BLOCKS.size():
		if fmod(total,1440.)>=BLOCKS[i]:slot=i

func schedule(jump=false):
	update_period()
	count.clear()
	for p in members:
		var next=plan(p,slot)
		var dest=next[0][0]
		var departure=p.at
		p.at=dest
		p.floor=next[0][1]
		p.activity=next[1]
		p.work=0.
		p.stage=0
		p.body.seated=false
		p.body.eating=false
		p.body.rotation=Vector3.ZERO
		p.body.scale=Vector3.ONE
		p.body.hide()
		p.prop.hide()
		p.route=PackedVector2Array()
		p.progress=0
		p.wait=.42*p.seat
		if not jump and departure!=dest:
			var key=departure*100+dest
			if not routes.has(key):routes[key]=g.chart.route(g.chart.flat(g.door(departure)),g.chart.flat(g.door(dest)))
			p.route=routes[key]
			p.body.position=g.door(departure)
		p.inside=p.route.is_empty()
		if p.inside:arrive(p)
	arrange()
	if follow>=0:g.chart.set_goal(members[follow].at)
	remember()

func remember():
	saved.minute=total
	saved.admin=work
	saved.files=files
	saved.reports=log
	saved.records_day=day
	if g:g.life.save()

func arrive(p):
	p.inside=true
	p.body.visible=false
	count[p.at]=count.get(p.at,0)+1
	if p.at==g.here and p.floor==g.floor_id:place(p)

func live(i):return count.get(i,0)>0

func place(p):
	var a=p.body
	var i=p.seat
	var group=p.group
	var kind=g.room_kind
	a.show()
	p.prop.visible=kind in ["Laboratory","Administration"] and (i==7 or kind=="Laboratory")
	a.rotation=Vector3.ZERO
	a.seated=false
	a.eating=false
	var side=-1 if i%2==0 else 1
	var index=i
	if kind=="Administration":
		var desk=group%3
		a.position=Vector3((-1 if desk%2==0 else 1)*(3.5 if group<3 else 5.5),0,-4.5+3*desk+(.95 if i==7 else -.94))
		if i!=7:a.rotation.y=PI
		else:a.sit()
	elif kind=="Dorm":
		index=i if i<6 else int(group/3)+ (2 if i==7 else 0)
		a.position=Vector3((-1 if index%2==0 else 1)*4.5,1.24,-4.5+int(index/2)%4*3.)
		a.rotation.z=PI*.5*(-1 if index%2==0 else 1)
		if p.activity!="Sleep":
			a.rotation.z=0.
			a.position.x=(-1 if index%2==0 else 1)*1.65
			a.position.y=0.
	elif kind=="Library":
		a.position=Vector3(side*(3.35+group*.42),0,-5.48+3*int(i/2))
		a.rotation.y=PI
	elif i==6 and kind in ["Seminar","Laboratory"]:
		a.position=Vector3(0,0,-6.55)
		a.rotation.y=PI
	else:
		if kind in ["Chapel","Studio"]:index=(i if i<7 else 8+group) if kind=="Chapel" else i+7*(group%2)
		a.position=Vector3((-1 if index%2==0 else 1)*(3.5+2*(int(index/2)%2)),0,-3.55+3*int(index/4))
		if kind not in ["Laboratory","Studio"]:a.sit(kind=="Commons")

func arrange():
	caption=""
	for p in members:
		p.body.hide()
		p.prop.hide()
		if p.inside and p.at==g.here and p.floor==g.floor_id:place(p)

func complete_task(p):
	if p.role=="Student" and p.activity in ["Lecture","Practical"]:
		var teacher=members[p.group*7+6]
		if not teacher.inside or teacher.at!=p.at or teacher.floor!=p.floor:return
		var report=files.get_or_add(p.name,{})
		report[p.activity+str(slot)]=COURSES[p.group]
		if p.activity=="Practical":report.sample=8+(p.at+p.floor)%9
	elif p.seat==7 and p.at==22:
		# Work through one roster, with in-person visitors first.
		var batch=members.filter(func(s):return s.role=="Student")
		if saved.has("application"):
			var file=saved.application
			if not file.has(p.role) and (p.group==0 or file.has(OFFICES[p.group-1])):
				file[p.role]=time_text()
				work+=1
				log.push_front(p.role+"   •   Your "+file.course+" application")
				if log.size()>3:log.pop_back()
				remember()
				return
		batch=batch.filter(func(s):return s.at==22 and s.inside)+batch.filter(func(s):return s.at!=22 or not s.inside)
		for student in batch:
			var report=files.get_or_add(student.name,{})
			if report.has(p.role):continue
			if p.group>0 and not report.has(OFFICES[p.group-1]):continue
			report[p.role]=time_text()
			work+=1
			log.push_front(p.role+"   •   "+student.name+"   •   "+["Enrolled","Fees posted","Plan approved"][p.group])
			if log.size()>3:log.pop_back()
			break

func city_minutes():
	var main=g.tour.phone.main
	return int(main.editor.world.city.get("day",0))*1440.+main.cinema.hour*60.

func sync_clock():
	var now=city_minutes()
	if now<total-.01 or now-total>5.:
		total=now
		schedule(true)
	else:total=now

func tick(dt):
	if int(total/1440.)!=day or slot+1<BLOCKS.size() and fmod(total,1440.)>=BLOCKS[slot+1]:schedule()
	caption="Office closed" if g.room_kind=="Administration" else ""
	for p in members:
		var a=p.body
		if not p.inside:
			p.wait-=dt
			if p.wait>0:continue
			a.visible=g.here<0
			var budget=dt*(2.36+p.seat*.07)*g.tour.phone.main.management.speed
			while budget>0. and not p.inside:
				var dest=p.route[p.progress]
				var next=Vector3(dest.x,.035,dest.y)
				var diff=next-a.position
				if diff.length()>.01:a.rotation.y=atan2(-diff.x,-diff.z)
				a.position=a.position.move_toward(next,budget)
				budget-=diff.length()
				if next.distance_to(a.position)<.01:
					p.progress+=1
					if p.progress>=p.route.size():arrive(p)
			if a.visible and not p.inside:a.pose(total*24+p.seat,.96)
			continue
		p.work+=dt
		if p.work>=6.:
			p.work=0.
			p.stage=(p.stage+1)%3
			if p.stage==0:
				p.tasks+=1
				complete_task(p)
		if not a.visible:continue
		a.pose(0,0)
		var t=p.work
		if p.activity=="Sleep":continue
		if g.room_kind=="Administration":
			caption="Student services    /    "+str(work)+" files processed today"
		if p.seat==6 and g.room_kind in ["Laboratory","Seminar"]:
			var lab=g.room_kind=="Laboratory"
			caption=COURSES[p.group]+"   /   "+p.activity+"\n"+(["Collect sample","Measure the volume","Record your result"][p.stage] if lab else TOPICS[p.group])
			a.position.x=sin((p.stage*6.+t)*TAU/18.)*1.29
			a.rotation.y=PI+cos(t)*.37
			a.arms[1].rotation.x=1.19+.44*sin(t*2)
			a.elbows[1].rotation.x=.56+.43*cos(t*2)
		else:
			var hands=p.stage!=1 or g.room_kind in ["Laboratory","Administration"]
			a.chest.rotation.x=-.16 if hands else 0.
			a.head.rotation.x=-.25 if hands else .03
			a.arms[1].rotation.x=.93+.19*sin(t*3) if hands else .32
			a.elbows[1].rotation.x=.7+.21*cos(t*4)
			if a.eating:a.elbows[1].rotation.x+=maxf(0.,sin(t*2.))
			if g.room_kind=="Laboratory":a.arms[0].rotation.x=.76+.32*sin(t*1.3)
	caption=caption.replace("\n"," • ")
	if open:display()

func teaching():
	for p in members:
		if p.seat==6 and p.at==g.here and p.floor==g.floor_id and p.inside and p.activity in ["Lecture","Practical"]:return p.group
	return -1

func service():
	var rows=["FACULTY UNCOMMONS    /    Student services",""]
	var file=saved.get("application",{})
	if file.is_empty():
		rows.append("Select an auditing course. There is no tuition fee.")
		for i in COURSES.size():rows.append((" ▶  " if i==chosen else "     ")+COURSES[i])
	else:
		rows.append(file.course+"   •   Application submitted at "+file.at)
		for job in OFFICES:rows.append(job+"    /    "+file.get(job,"Waiting"))
		rows.append("Credits earned   "+str(saved.get("credits",[]).size()))
		rows.append("Follow your professor to the next class.")
	if members[42].at!=22 or not members[42].inside:rows.append("Staff away. Requests are queued for their next office shift.")
	else:rows.append("Processing student records   •   "+str(work)+" complete")
	for entry in log:rows.append(entry)
	g.board.text="\n".join(rows)
	g.board.show()
	g.tour.hud("STUDENT SERVICES","↑ ↓ choose    •    E / X apply or track professor    •    B / F back")

func display():
	if service_open:
		service()
		return
	var p=members[chosen]
	var data=["CAMPUS DIRECTORY   /   Day %d   •   %s"%[day+1,time_text()],"%s   /   %s     (%d / %d)"%[p.name,p.role,chosen+1,members.size()],""]
	for i in range(-1,4):
		var k=posmod(slot+i,BLOCKS.size())
		var d=plan(p,k)
		data.append(("%s  %02d:%02d    "%["▶" if i==0 else "  ",int(BLOCKS[k]/60),BLOCKS[k]%60])+d[1]+"    /    "+g.MAP[d[0][0]][0]+"    L"+str(d[0][1]+1))
	data.append("At destination" if p.inside else "Walking to "+g.MAP[p.at][0])
	var file=files.get(p.name,{})
	if p.seat<6:
		data.append("Today   •   "+str(file.keys().filter(func(k):return k.begins_with("Lecture") or k.begins_with("Practical")).size())+" sessions attended     "+("Sample %d ml"%file.sample if file.has("sample") else ""))
		data.append("   ".join(OFFICES.filter(func(job):return file.has(job))))
	else:data.append("Administration   /   Faculty Uncommons, ground floor")
	for entry in log:data.append(entry)
	g.board.text="\n".join(data)
	g.board.show()
	g.tour.hud("STUDENT & STAFF DIRECTORY","↑ ↓ person   •   ← → group   •   X / E route   •   Y / R advance city to next period   •   B / F back")

func button(k):
	if k==KEY_F:
		open=false
		service_open=false
		return
	if service_open:
		if k in [KEY_UP,KEY_DOWN]:chosen=posmod(chosen+(1 if k==KEY_DOWN else -1),COURSES.size())
		if k in [KEY_E,KEY_SPACE]:
			if saved.has("application"):
				chosen=COURSES.find(saved.application.course)*7+6
				follow=chosen
				g.chart.set_goal(members[chosen].at)
				service_open=false
				open=false
			else:
				saved.application={"course":COURSES[chosen],"at":time_text()}
				remember()
		return
	if k in [KEY_UP,KEY_DOWN,KEY_LEFT,KEY_RIGHT]:
		chosen=posmod(chosen+{KEY_UP:-1,KEY_DOWN:1,KEY_LEFT:-7,KEY_RIGHT:7}[k],members.size())
	if k in [KEY_E,KEY_SPACE]:
		follow=chosen
		g.chart.set_goal(members[chosen].at)
		open=false
	if k==KEY_R and g.life.relay<0:
		var target=day*1440+(BLOCKS[slot+1] if slot+1<BLOCKS.size() else 1440)
		var main=g.tour.phone.main
		var batch=get_script().new()
		remember()
		batch.settle(saved,city_minutes(),target)
		work=saved.admin
		files=saved.files
		log=saved.reports
		seed_day=saved.records_day
		preload("res://scripts/world/citizen_life.gd").advance(main,maxf(0.,target-city_minutes())/60.)
		main.cinema.lighting()
		total=city_minutes()+.00001
		schedule(true)
