extends RefCounted
const PORT=Vector2(1400,926)
const BASE=Vector2(0,-2570)
const BOATS=["Skua","Petrel","Fulmar","Gannet","Albatross","Kittiwake","Cormorant","Needle"]
const AIR=["Shrike","Falconet","Eclipse","Arrowhead","Puffin","Condor","Sentry","Pelican","Tempest","Kite"]
const ROAD=["Marten","Dingo","Oryx","Bison","Beacon","Cedar","Badger","Mammoth","Torrent","Viaduct","Pioneer","SummitLink"]
const JETS=["Shrike","Falconet","Eclipse","Arrowhead"]
static func berth(i:int)->Vector2:
	return PORT+Vector2(12*i-42,16)
static func deck(p:Vector2)->bool:
	var v=p-PORT
	return (absf(v.x)<49 and v.y>=-37.5 and v.y<=1.5) or (absf(v.x)<49 and v.y>=0 and v.y<23 and absf(wrapf(v.x,-6.,6.))<1.18)
static func launch_clear(p:Vector2)->bool:
	var v=p-PORT
	return absf(v.x)>51 or v.y>25 or v.y< -38 or (v.y>4 and absf(wrapf(v.x,-6.,6.))>3.15)
static func enabled(world)->bool:
	return world.city.get("avalon",false) and world.world_rect().has_point(PORT) and world.water.has_water_cell(PORT+Vector2(0,16))
static func military(key):
	return key in ROAD or key in AIR or key in BOATS
