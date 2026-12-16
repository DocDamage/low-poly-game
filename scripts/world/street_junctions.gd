extends RefCounted
## Mesh the pre-split, at-grade streets of New Avalon. The traffic line still
## reaches the node center. Only the marked approach stops at the kerb return.
var nodes={}
var street

func node_at(p:Vector3):
	var key=Vector2(p.x,p.z).snapped(Vector2(.01,.01))
	return nodes.get_or_add(key,{"at":p,"arms":[],"cut":6.,"tile":false})

func register(r,end:int):
	var line=r.line
	var center=line[end]
	var node=node_at(center)
	var dir=line[1 if end==0 else -2]-center
	dir.y=0.
	dir=dir.normalized()
	node.arms.append({"dir":dir,"angle":atan2(dir.z,dir.x),"half":r.width*.5,"bike":1.5 if r.options.bike else 0.,"median":r.options.median,"walk":1.8 if r.options.walks else 0.})
	node.cut=maxf(node.cut,r.width*.5+2.4)

func build(avenues,draw_surface:=true):
	street=avenues
	for r in street.routes:
		if r.options.kind==3:
			# A short straight through the approach keeps the two kerbs tangent.
			var center=street.unpack(r.options.points[0])
			var radius=center.distance_to(street.unpack(r.options.points[1]))
			var west=Vector3(center.x-radius,r.line[0].y,center.y)
			var ring=PackedVector3Array([west])
			for side in [-1,1]:
				for i in 33:
					var angle=PI*i/32.
					ring.append(Vector3(center.x+side*radius*cos(angle),west.y,center.y+side*(10.+radius*sin(angle))))
			ring.append(west)
			r.line=ring
			r.terrain.resize(ring.size())
		register(r,0)
		register(r,-1)
	for obj in street.w.objects.values():
		if obj.layer!="road":continue
		var key=street._snap_tile(obj).snapped(Vector2(.01,.01))
		if nodes.has(key):
			nodes[key].tile=true
			nodes[key].cut=6.
	for r in street.routes:
		var a=node_at(r.line[0])
		var b=node_at(r.line[-1])
		var line=r.line
		var wet={}
		for i in line.size():
			# The harbor has water almost at a tile edge. Use a low causeway
			# where there is too little run for a full-height bridge.
			var p=line[i]
			var base=r.terrain[i]+.16
			var approach=minf(Vector2(p.x-a.at.x,p.z-a.at.z).length()-a.cut,Vector2(p.x-b.at.x,p.z-b.at.z).length()-b.cut)
			p.y=minf(p.y,base+maxf(0.,approach)*r.options.grade)
			if i==0:a.at=p
			if i==line.size()-1:b.at=p
			line[i]=p
			if r.wet.has(i) and approach>1.:wet[i]=true
		r.line=line
		r.wet=wet
		if not draw_surface:continue
		var start=1
		var finish=line.size()-2
		while start<finish and line[start].distance_to(line[0])<=a.cut:start+=1
		while finish>start and line[finish].distance_to(line[-1])<=b.cut:finish-=1
		var clip=r.duplicate()
		clip.line=line.slice(start-1,finish+2)
		for end in [0,-1]:
			var center=line[end]
			var dir=(line[1 if end==0 else -2]-center)
			dir.y=0
			clip.line[end]=center+dir.normalized()*(a.cut if end==0 else b.cut)
		clip.wet={}
		for i in wet:
			if i>=start and i<=finish:clip.wet[i-start+1]=true
		clip.terrain=r.terrain.slice(start-1,finish+2)
		street._build(clip)
	for node in nodes.values():
		if node.tile:continue
		node.arms.sort_custom(func(a,b):return a.angle<b.angle)
		street.junctions.append(node.at)
		if not draw_surface:continue
		if node.arms.size()==2:bend(node,node.arms[0],node.arms[1])
		for i in node.arms.size():
			var arm=node.arms[i]
			var next=node.arms[(i+1)%node.arms.size()]
			corner(node,arm,next)
			if node.arms.size()>=3:crosswalk(node,arm)

func right(dir):return Vector3(-dir.z,0,dir.x)

# Use the same tangents on both kerbs, the cycle lanes and the lane paint.
func curve(node,a,b,offset_a,offset_b):
	var start=node.at+a.dir*node.cut+right(a.dir)*offset_a
	var end=node.at+b.dir*node.cut-right(b.dir)*offset_b
	var delta=fposmod(b.angle-a.angle,TAU)
	var turn=1 if delta<PI*.75 else (-1 if delta>PI*1.25 else 0)
	var control1=start-a.dir*(node.cut-turn*offset_b)*.68
	var control2=end-b.dir*(node.cut-turn*offset_a)*.68
	var points=PackedVector3Array()
	for i in 11:points.append(start.bezier_interpolate(control1,control2,end,i/10.))
	return points

func stripe(node,a,b,x,y,w1,w2,height,color):
	var left=curve(node,a,b,x-w1*.5,y-w2*.5)
	var right_edge=curve(node,a,b,x+w1*.5,y+w2*.5)
	var up=Vector3.UP*height
	for i in 10:
		street._quad(left[i]+up,left[i+1]+up,right_edge[i+1]+up,right_edge[i]+up,color)

func bend(node,a,b):
	if a.median and b.median:
		stripe(node,a,b,0.,0.,.85,.85,.08,Color("8da266"))
	else:
		stripe(node,a,b,0.,0.,.14,.14,.035,street.GOLD)
	for side in [-1.,1.]:
		if a.bike+b.bike>0:
			stripe(node,a,b,side*(a.half-a.bike*.5),side*(b.half-b.bike*.5),a.bike,b.bike,.04,Color("47a49a"))
		stripe(node,a,b,side*(a.half-a.bike-.25),side*(b.half-b.bike-.25),.1,.1,.055,Color.WHITE)

func corner(node,a,b):
	var center=node.at
	var kerb=curve(node,a,b,a.half,b.half)
	var pavement=curve(node,a,b,a.half+a.walk,b.half+b.walk)
	var start=kerb[0]
	var outside=pavement[0]
	# Center fan across the approach, followed by the curved return.
	triangle(center,start-right(a.dir)*a.half*2,start)
	var previous=start
	var edge=outside
	var up=Vector3.UP*.18
	for step in range(1,11):
		var here=kerb[step]
		var next=pavement[step]
		triangle(center,previous,here)
		street._quad(previous,here,here+up,previous+up,street.CONCRETE)
		street._quad(previous+up,here+up,next+up,edge+up,street.CONCRETE)
		street._quad(edge+up,next+up,next-Vector3.UP*.3,edge-Vector3.UP*.3,street.CONCRETE)
		previous=here
		edge=next

func triangle(c,a,b):
	street.builder.set_color(street.ASPHALT)
	for point in [c,a,b]:street.builder.add_vertex(point)

func crosswalk(node,arm):
	var dir=arm.dir
	var side=right(dir)
	var at=node.at+dir*(node.cut-1.93)+Vector3.UP*.021
	var count=floori((arm.half-.5)/.79)
	for j in range(-count,count+1):
		var p=at+side*(j*.79-.21)
		street._quad(p,p+dir*1.55,p+dir*1.55+side*.42,p+side*.42,Color("fff4da"))

