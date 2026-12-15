extends Node3D
const Street=preload("res://scripts/world/high_street.gd")
const STORES=preload("res://scripts/world/broadcast.gd").STORES
var counters:=[]
var trade
var site_id:String
var choice:=0

func build(walk,life):
	site_id=walk.site.uid
	trade=life.trade
	for i in STORES.size():
		var kind:String=STORES[i][0]
		var brand:String=STORES[i][1]
		var uid:=site_id+"/counter/"+str(i)
		var side:=1 if i%2 else -1
		var stall:=Node3D.new()
		add_child(stall)
		stall.position=Vector3(side*9,0,[52,28,12,-12,-28,-52][i])
		stall.rotation.y=-side*PI*.5
		var colors:=Street.palette(kind,brand)
		Street.panel(stall,Vector3(0,1.98,-1.48),Vector3(7.5,3.96,.16),colors[0].darkened(.54))
		Street.panel(stall,Vector3(0,4,.1),Vector3(7.6,.17,3.4),colors[0])
		Street.menu(stall,Vector3(0,2.9,-1.32),kind,brand)
		Street.fascia(stall,Vector3(0,3.97,1.88),7.5,kind,brand)
		for s in [-1,1]:
			Street.panel(stall,Vector3(3.64*s,1.96,0),Vector3(.15,3.92,3.05),colors[0])
			Street.panel(stall,Vector3(3.64*s,1.96,1.56),Vector3(.12,3.92,.09),colors[1])
			var endcap:=Node3D.new()
			stall.add_child(endcap)
			endcap.position=Vector3(3.73*s,1.92,0)
			endcap.rotation.y=s*PI*.5
			Street.panel(endcap,Vector3.ZERO,Vector3(2.82,3.48,.045),colors[0].darkened(.28))
			Street.print_sign(endcap,Vector3(0,.5,.05),Street.artwork(kind,brand),2.74,1.27)
			Street.print_sign(endcap,Vector3(0,-.81,.05),Street.artwork(kind,""),2.74,.9)
		life._box(stall,Vector3(6.97,.97,.85),Vector3(0,.485,1.),colors[0])
		life._box(stall,Vector3(7.08,.1,1.),Vector3(0,1.,1.),Color("ffe3ad"))
		var fit=preload("res://scripts/world/interiors.gd").new()
		fit.room=stall
		fit.life=life
		fit.lamp(0,3.04,.86,Color("ffe3ba"),2.,5.)
		fit.prop(23,1.2,1.06,1.,155.,1.2)
		for j in 3:
			fit.prop([312,280,27,312,"Fab/Books_1",323][i],-2.5+.74*j,1.06,1.)
			if i in [0,3,5]:
				life.decorate(stall,["Zone_ (32)::Vung32_Item_031","Zone_ (32)::Vung32_Item_007","bread_pack::_806_1217"][[0,3,5].find(i)],Vector3(-2.5+.74*j,1.13,1.),.52)
		walk.block(stall.position.x,stall.position.z,3.2,7.55)
		# Keep each seating nook within the gap between two banks of benches.
		var nook:=Vector3(side*5.9,0,[56.3,30.35,9.1,-9.1,-30.35,-56.3][i])
		if kind in Street.FOOD:
			Street.part(self,"CafeTable",nook)
			walk.block(nook.x,nook.z,1.22,1.22)
			for direction in [-1,1]:
				var chair:Vector3=nook+Vector3.RIGHT*direction*1.08
				Street.part(self,"Chair",chair,direction*PI*.5)
				walk.block(chair.x,chair.z,.65,.65)
		else:
			Street.part(self,"Planter",nook)
			walk.block(nook.x,nook.z,1.28,1.28)
		var point:=stall.position+stall.basis.z*1.5
		counters.append({"pos":point,"kind":kind,"brand":brand,"uid":uid})
		var clerk=life._person(i+140,false,{},"chef" if kind in Street.FOOD else "")
		add_child(clerk)
		clerk.position=stall.position
		var locals=get_parent().get_node("Locals")
		locals.assign(clerk,stall.position+stall.basis.x*2.,kind,i+140,stall.rotation.y+PI)
		counters[-1].clerk=locals.crew[-1]

func nearby(at:Vector3)->Dictionary:
	for shop in counters:
		if absf(at.z-shop.pos.z)<3.7 and absf(at.x-shop.pos.x)<2.45:return shop
	return {}

func prompt(shop:Dictionary)->String:
	return "%s   •   1–3 select   E buy %s $%d   •   Wallet $%d"%[shop.brand,Street.items(shop.kind,shop.brand)[choice],trade.price(shop.uid,choice,shop.kind),trade.player().cash]

func buy(cam,shop:Dictionary):
	var wallet:Dictionary=trade.player()
	var amount:int=trade.price(shop.uid,choice,shop.kind)
	if wallet.cash<amount:
		cam.room_action="Insufficient funds"
		return
	var item:String=Street.items(shop.kind,shop.brand)[choice]
	wallet.cash-=amount
	var bag:Dictionary=wallet.get_or_add("inventory",{})
	bag[item]=bag.get(item,0)+1
	# Concessions source their own stock independently of the street delivery network.
	var book:Dictionary=trade.book(shop.uid)
	book.sales+=1
	book.revenue+=amount
	book.gross+=amount
	var state:Dictionary=cam.main.management.state()
	if state.get("active",false):state.sales_tax=state.get("sales_tax",0)+roundi(amount*.12)
	trade.log_event("Bought %s at %s • $%d"%[item,shop.brand,amount],site_id)
	cam.main.soundscape.play("Interiors_Cash_Register",cam.current)
	cam.room_action=item+" added to inventory"
	cam.ed.history.mark_dirty()
