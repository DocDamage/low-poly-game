extends SceneTree
const INK:=Color("242234")
const IVORY:=Color("fff4da")

var skin:Color
var hair:Color
var coat:Color
var pants:Color
var trim:Color
var style:int
var outfit:int
var glasses:bool
var kid:bool
var beard:bool
var role:String
var identity:int

var data:={}
var faces:=[]
func capture(key:String,draw:Callable):
	faces=[]
	draw.call()
	data[key]=faces

func _initialize():
	skin=Color.RED
	hair=Color.GREEN
	coat=Color.BLUE
	pants=Color.MAGENTA
	trim=Color.CYAN
	for i in 9:
		style=i%8 if i<8 else 3
		role="chef" if i==8 else ""
		for j in 4:
			glasses=j%2==1
			beard=j>=2
			capture("Head%d%d"%[i,j],head_mesh)
	for i in 7:
		outfit=i if i<6 else 1
		role="chef" if i==6 else ""
		for j in 2:
			kid=j==1
			capture("Body%d%d"%[i,j],torso_mesh)
	for i in 2:
		outfit=i
		capture("Arm%d"%i,arm_mesh)
		capture("Left%d"%i,hand_mesh.bind(-1))
		capture("Right%d"%i,hand_mesh.bind(1))
	capture("Thigh",thigh_mesh)
	capture("Boot",calf_mesh)
	var file:=FileAccess.open("res://tools/blender/StreetSource/cast.json",FileAccess.WRITE)
	file.store_string(JSON.stringify(data))
	file.close()
	quit()

func tri(a:Vector3,b:Vector3,c:Vector3,col:Color) -> void:
	var mask:=0
	var shade:=1.0
	if col.r>.1 and col.g==0 and col.b==0:
		mask=1
		shade=col.r
	elif col.g>.1 and col.r==col.b and col.g>col.r:
		mask=2
		shade=col.g+col.r
	elif col.b>.1 and col.r==0 and col.g==0:
		mask=3
		shade=col.b
	elif col.r==col.b and col.g<col.r:
		mask=4
		shade=col.r+col.g
	elif col==trim:mask=5
	elif col==skin.darkened(0.57).lerp(Color("702e27"),0.42):col=Color("873d38")
	elif col==skin.lerp(Color("d56853"),0.38):col=Color("c47058")
	faces.append([[a.x,a.z,a.y],[b.x,b.z,b.y],[c.x,c.z,c.y], [mask/10.0,shade,0.0,0.0] if mask else [col.r,col.g,col.b,1.0]])

# Horizontal cross sections contain height, two radii and optional depth offset.
func rings(rows:Array,col:Color,n:=10,origin:=Vector3.ZERO,rot:=Basis.IDENTITY) -> void:
	var prev:=PackedVector3Array()
	for row in rows:
		var rim:=PackedVector3Array()
		for i in n:
			var t:float=TAU*(i+0.5)/n
			rim.append(origin+rot*Vector3(sin(t)*row[1],row[0],-cos(t)*row[2]+(row[3] if row.size()>3 else 0)))
		if not prev.is_empty():
			for i in n:
				var j:=(i+1)%n
				tri(prev[i],prev[j],rim[j],col)
				tri(prev[i],rim[j],rim[i],col)
		else:
			for i in range(1,n-1):tri(rim[0],rim[i+1],rim[i],col)
		prev=rim
	for i in range(1,n-1):tri(prev[0],prev[i],prev[i+1],col)

func oval(x:float,y:float,z:float,w:float,h:float,d:float,col:Color,tilt:=0.0,n:=8) -> void:
	rings([[-h,w*0.21,d*0.21],[-h*0.61,w*0.81,d*0.81],[0,w,d],[h*0.64,w*0.79,d*0.79],[h,w*0.21,d*0.21]],col,n,Vector3(x,y,z),Basis(Vector3.BACK,tilt))

func bar(a:Vector3,b:Vector3,r:float,color:Color) -> void:
	var delta:=b-a
	rings([[0,r,r],[delta.length(),r,r]],color,6,a,Basis(Quaternion(Vector3.UP,delta.normalized())))

func head_mesh() -> void:
	rings([[0,0.066,0.074,-0.046],[0.036,0.128,0.128,-0.023],[0.103,0.174,0.163,-0.013],[0.178,0.185,0.183],[0.275,0.184,0.177,0.008],[0.35,0.145,0.147],[0.395,0.088,0.095]],skin,16)
	var brow:=hair.darkened(0.32)
	var lip:=skin.darkened(0.57).lerp(Color("702e27"),0.42)
	for s in [-1,1]:
		oval(0.177*s,0.143,0.002,0.031,0.052,0.026,skin)
		oval(0.19*s,0.143,-0.015,0.012,0.028,0.011,skin.darkened(0.15))
		oval(0.07*s,0.16,-0.166,0.031,0.032,0.015,IVORY)
		oval(0.068*s,0.16,-0.178,0.019,0.026,0.009,INK)
		oval(0.068*s-0.005,0.171,-0.187,0.0065,0.007,0.003,Color.WHITE,0,6)
		oval(0.073*s,0.215,-0.167,0.041,0.01,0.008,brow,-0.11*s)
		oval(0.105*s,0.119,-0.144,0.028,0.012,0.007,skin.lerp(Color("d56853"),0.38))
		bar(Vector3(0,0.064,-0.162),Vector3(0.042*s,0.074,-0.155),0.005,lip)
		if glasses:
			for i in 12:
				var t:=i*TAU/12
				var u:=(i+1)*TAU/12
				bar(Vector3(0.071*s+0.054*cos(t),0.16+0.046*sin(t),-0.198),Vector3(0.071*s+0.054*cos(u),0.16+0.046*sin(u),-0.198),0.0055,INK)
			bar(Vector3(0.126*s,0.17,-0.197),Vector3(0.19*s,0.175,0.006),0.0055,INK)
			bar(Vector3.ZERO+Vector3(0,0.17,-0.198),Vector3(0.02*s,0.17,-0.198),0.006,INK)
	oval(0,0.122,-0.181,0.019,0.024,0.023,skin.darkened(0.05))
	if beard:
		rings([[-0.023,0.065,0.072,-0.056],[0.024,0.135,0.138,-0.026],[0.052,0.151,0.15,-0.018]],brow,14)
		for s in [-1,1]:
			oval(0.127*s,0.08,-0.096,0.033,0.068,0.039,brow,-s*0.53)
			oval(0.032*s,0.091,-0.17,0.035,0.009,0.01,brow,-s*0.2)
	# A fitted cap under the locks keeps the scalp covered in every view.
	oval(0,0.219,0.078,0.19,0.19,0.131,hair)
	rings([[0.262,0.195,0.188],[0.335,0.197,0.186],[0.398,0.142,0.15],[0.423,0.073,0.079]],hair,14)
	for s in [-1,1]:
		oval(s*0.174,0.233,-0.054,0.022,0.075,0.039,hair)
	match style:
		1:
			for i in 12:
				var t:=TAU*i/12
				oval(0.151*sin(t),0.325+0.022*cos(3*t),0.147*cos(t),0.083,0.095,0.079,hair.lightened((i%3)*0.023))
			oval(0,0.406,0,0.153,0.086,0.15,hair)
		2,4,6:
			oval(-0.068,0.322,-0.143,0.133,0.069,0.058,hair,0.41)
			oval(0.116,0.303,-0.119,0.085,0.079,0.062,hair,-0.65)
			if style==2:
				oval(0,0.433,0.092,0.116,0.117,0.109,hair)
				oval(0,0.399,0.097,0.12,0.022,0.11,trim)
			elif style==4:
				oval(0,0.205,0.237,0.081,0.188,0.086,hair)
				oval(0,0.27,0.225,0.095,0.026,0.091,trim)
			else:
				for s in [-1,1]:
					oval(s*0.17,0.169,0.008,0.057,0.193,0.142,hair,0.08*s)
				oval(0,0.146,0.129,0.19,0.174,0.098,hair)
		5:
			rings([[0.262,0.21,0.209],[0.363,0.203,0.199],[0.429,0.132,0.136],[0.445,0.036,0.04]],coat,14)
			oval(0,0.268,-0.167,0.19,0.014,0.139,coat.darkened(0.15))
			oval(0,0.342,-0.204,0.041,0.039,0.009,trim)
		3:
			oval(0,0.292,-0.13,0.14,0.047,0.057,hair)
		_:
			for i in 4:
				oval(-0.08+i*0.043,0.317+i*0.027,-0.141+i*0.015,0.127,0.06,0.073,hair.lightened(i*0.021),0.35 if style==0 else 0.62)
			if style==7:oval(0,0.411,-0.103,0.13,0.064,0.096,hair,-0.18)
	if role=="chef":
		rings([[0.293,0.213,0.209],[0.41,0.214,0.21]],IVORY)
		for i in 6:oval(0.125*sin(i*TAU/6),0.449,0.121*cos(i*TAU/6),0.12,0.093,0.119,Color.WHITE)

func torso_mesh() -> void:
	rings([[0.42,0.081,0.081],[0.61,0.069,0.07]],skin)
	rings([[-0.04,0.173,0.122],[0.036,0.195,0.135],[0.19,0.172,0.122],[0.382,0.215,0.145],[0.456,0.208,0.123],[0.504,0.096,0.081]],coat,12)
	rings([[-0.041,0.18,0.128],[0.018,0.197,0.14]],coat.darkened(0.25),12)
	rings([[0.484,0.12,0.104],[0.517,0.089,0.088]],trim)
	if outfit in [0,2,4]:
		for s in [-1,1]:
			tri(Vector3(0,0.485,-0.107),Vector3(0.102*s,0.47,-0.102),Vector3(0,0.29,-0.149),IVORY)
			bar(Vector3(0,0.31,-0.145),Vector3(0.102*s,0.473,-0.11),0.019,coat.darkened(0.17))
			bar(Vector3(0.066*s,0.112,-0.124),Vector3(0.143*s,0.153,-0.085),0.009,coat.darkened(0.3))
		if outfit==0:
			bar(Vector3(0,0.015,-0.14),Vector3(0,0.473,-0.152),0.005,trim)
			oval(0,0.409,-0.158,0.012,0.025,0.006,IVORY)
			rings([[0.04,0.2,0.14],[0.068,0.197,0.143]],trim,12)
		else:
			bar(Vector3(0,0.015,-0.14),Vector3(0,0.32,-0.146),0.006,INK)
			for i in 4:oval(0,0.08+i*0.066,-0.15,0.009,0.009,0.006,trim)
			if outfit==4:
				for s in [-1,1]:
					var flap:=Vector3(s*0.103,0.333,-0.126)
					tri(flap+Vector3(-0.052,0,0),flap+Vector3(0.052,0,0),flap+Vector3(0,-0.052,0),coat.darkened(0.34))
					oval(flap.x,0.312,-0.134,0.009,0.009,0.008,IVORY)
				rings([[0.44,0.218,0.136],[0.516,0.125,0.102]],coat.darkened(0.15),12)
	elif outfit==1:
		for s in [-1,1]:
			tri(Vector3(0,0.475,-0.115),Vector3(0.104*s,0.488,-0.089),Vector3(0.073*s,0.391,-0.147),IVORY)
		oval(0.119,0.337,-0.118,0.026,0.023,0.014,trim)
	elif outfit==3:
		oval(0,0.433,0.108,0.195,0.112,0.108,coat.darkened(0.13))
		for s in [-1,1]:bar(Vector3(0.056*s,0.467,-0.117),Vector3(0.061*s,0.295,-0.15),0.006,IVORY)
	else:
		for i in 3:
			var y:=0.205+i*0.063
			rings([[y,0.185+i*0.014,0.133+0.008*i],[y+0.028,0.192+i*0.014,0.138+0.008*i]],IVORY,12)
	if kid or identity%7==4:
		for s in [-1,1]:bar(Vector3(s*0.129,0.458,-0.108),Vector3(s*0.135,0.08,-0.105),0.018,pants)
		oval(0,0.269,0.159,0.192,0.224,0.113,pants)
		oval(0,0.189,0.232,0.141,0.107,0.067,trim)
	if role=="chef":
		rings([[-0.083,0.203,0.151],[0.161,0.194,0.138]],INK)
		bar(Vector3(-0.126,0.48,-0.121),Vector3(0.086,0.25,-0.153),0.023,Color("bf3928"))

func thigh_mesh() -> void:
	rings([[-0.385,0.075,0.079],[-0.304,0.079,0.089],[-0.09,0.097,0.115],[0.039,0.091,0.101]],pants)

func calf_mesh() -> void:
	rings([[-0.345,0.059,0.063],[-0.14,0.078,0.083,0.012],[-0.018,0.074,0.077],[0.045,0.065,0.063]],pants)
	rings([[-0.344,0.064,0.068],[-0.297,0.067,0.074]],pants.lightened(0.12))
	rings([[-0.438,0.082,0.137,-0.042],[-0.403,0.087,0.146,-0.042]],IVORY)
	rings([[-0.403,0.086,0.145,-0.042],[-0.366,0.083,0.136,-0.042],[-0.314,0.066,0.084]],coat.darkened(0.37))
	for i in 2:bar(Vector3(-0.041,-0.351+i*0.013,-0.111+i*0.016),Vector3(0.041,-0.351+i*0.013,-0.111+i*0.016),0.007,IVORY)

func arm_mesh() -> void:
	rings([[-0.283,0.062,0.067],[-0.107,0.072,0.082],[-0.028,0.081,0.088],[0.036,0.062,0.071],[0.054,0.039,0.046]],coat)
	if outfit in [1,5]:
		rings([[-0.3,0.065,0.069],[-0.239,0.068,0.075]],trim)

func hand_mesh(s:int) -> void:
	rings([[-0.233,0.043,0.051],[-0.098,0.062,0.071],[0.015,0.056,0.061]],skin if outfit in [1,5] else coat)
	rings([[-0.237,0.049,0.053],[-0.197,0.053,0.059]],pants if s>0 else coat.darkened(0.16))
	oval(0,-0.281,0,0.05,0.08,0.059,skin)
	oval(-s*0.032,-0.267,-0.043,0.026,0.046,0.032,skin)

