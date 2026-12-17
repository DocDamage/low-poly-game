extends RefCounted
## Single source for storyboard, subtitle/recording cues and edit clock.
## City shots use existing Book anchors or a verified placed landmark.
const LENGTH=347.60
const VERSION=2
const RADIO="98.7 FM"
const SHORT=[
	{"id":"lens","seconds":5.0,"place":"Pier Seven • 7 July 1928","who":"Ruth","line":"Hold still. If the records change, this has to survive.","take":"meridian_ruth_01"},
	{"id":"signal","seconds":4.0,"place":"Union crossing • present day"},
	{"id":"shore","seconds":5.0,"place":"New Avalon • the waterfront","who":RADIO,"line":"Good morning, Avalon. The waterfront is open, and the city has another new promise.","take":"meridian_radio_01"},
	{"id":"city","anchor":"Council","seconds":6.0,"place":"The civic district","who":RADIO,"line":"Meridian promises safer homes and better flood protection. The council votes soon.","take":"meridian_radio_02"},
	{"id":"brake","seconds":3.0,"place":"Route Six"},
	{"id":"goat","seconds":4.0,"who":RADIO,"line":"Also, a goat's holding up traffic. Our most honest public official.","take":"meridian_radio_03"},
	{"id":"rent","seconds":6.0,"place":"Fairhaven • 07:00","who":"June","line":"Morning. The rent receipt has your name on it. The key's yours.","take":"meridian_june_01"},
	{"id":"cake","seconds":3.0,"who":"June","line":"I take cash. Occasionally cake.","take":"meridian_june_02"},
	{"id":"lost","seconds":6.0,"who":"{you}","line":"I know how to read a claims file. I don't remember this address.","take":"meridian_player_01"},
	{"id":"wheel","seconds":2.0},
	{"id":"curb","seconds":3.0,"place":"Fairhaven • outside the apartment"},
	{"id":"driver","seconds":6.0,"who":"Frankie","line":"You asked me to bring this back if you didn't remember the ride.","take":"meridian_frankie_01"},
	{"id":"handoff","seconds":2.0},
	{"id":"denial","seconds":4.0,"who":"{you}","line":"Why would I ask you that? I don't even know you.","take":"meridian_player_02"},
	{"id":"again","seconds":5.0,"who":"Frankie","line":"You said I'd know when you asked that. Here. Look at the date.","take":"meridian_frankie_02"},
	{"id":"print","seconds":5.0,"who":"{you}","line":"That's my face. Pier Seven.","take":"meridian_player_03"},
	{"id":"exposure","seconds":4.0,"place":"The photograph • 7 July 1928","who":"{you}","line":"Nineteen twenty-eight. That's impossible.","take":"meridian_player_04"},
	{"id":"title","seconds":6.0}
]

# Music edit uses actual original asset/anchor views, the same opening story
# beats, and a non-diegetic city montage. It never implies the player already
# completed a job, quest, romance or stunt. At-values are absolute seconds.
const CAMEOS={
	"Grocer":["Alma","reach"],
	"Cab rank":["Tess","wave"],
	"Wharf":["Sal","fish"],
	"Lyric":["Bea","reach"],
	"Stacks":["Lena","photo"],
	"Print works":["Pearl","reach"],
	"Council":["Nia","wave"]
}
const LONG=[
	[0.0,"lens"],[5.0,"signal"],[9.0,"shore"],[15.0,"city","Council"],[21.0,"brake"],[24.0,"goat"],
	[30.30,"rent"],[37.35,"cake"],[41.20,"lost"],
	[47.80,"city","Fairhaven"],[55.88,"city","Grocer"],[61.50,"city","Courtyard"],
	[68.10,"city","East Bend"],[75.10,"city","Cab rank"],[82.12,"city","Motor Row"],
	[89.06,"city","Union"],[95.90,"signal"],[102.50,"city","Neon Mile","Pearl"],[106.05,"city","Neon Mile","Mile"],
	[109.75,"city","Neon Mile","Flush"],[113.00,"city","Neon Mile","Cactus"],[116.25,"city","Neon Mile","Dice"],[119.50,"city","Lyric","Lyric"],
	[127.20,"city","Exchange"],[138.20,"skim"],[147.95,"city","Wharf"],
	[158.48,"city","Ferry"],[168.58,"city","Jetty"],[178.80,"city","Regional airport"],
	[189.60,"city","East Ridge"],[196.42,"city","Westbrook"],[206.26,"city","Lake"],
	[216.52,"city","Beach"],[226.78,"city","Green","Bowl"],[236.95,"city","Ferry","Lagoon"],
	[247.85,"city","Stacks"],[258.05,"city","Print works"],[268.35,"signal"],
	[278.50,"city","Council"],[288.64,"city","Pier"],[298.85,"city","Fairhaven"],
	[306.0,"wheel"],[310.0,"curb"],[315.0,"driver"],[322.0,"handoff"],
	[324.0,"denial"],[328.3,"again"],[333.7,"print"],[338.0,"exposure"],[342.0,"title"]
]
static func short_cut() -> Array:
	return SHORT.duplicate(true)

static func template(id: String) -> Dictionary:
	for row in SHORT:
		if row.id==id:return row.duplicate(true)
	return {"id":id}

static func long_cut() -> Array:
	var result: Array=[]
	for i in LONG.size():
		var cue: Array=LONG[i]
		var next: float=LONG[i+1][0] if i+1<LONG.size() else LENGTH
		var row:=template(cue[1])
		row.at=cue[0]
		row.seconds=next-float(cue[0])
		if cue.size()>2:
			row.anchor=cue[2]
			if cue[2]!="Council" or i>3:
				# The montage is editorial, not additional narrative evidence.
				row.erase("line");row.erase("who");row.erase("take")
				row.place=cue[2]+" • New Avalon"
		if cue.size()>3:row.landmark=cue[3]
		if float(cue[0])>=55.88 and float(cue[0])<306.0 and cue.size()>2 and CAMEOS.has(cue[2]) and cue.size()==3:row.cameo=CAMEOS[cue[2]]
		if float(cue[0])>=55.88 and float(cue[0])<306.0:
			row.erase("line");row.erase("who");row.erase("take")
		result.append(row)
	return result

static func duration(cuts: Array) -> float:
	var total:=0.0
	for row in cuts:total+=float(row.seconds)
	return total

static func voice_windows(cuts: Array) -> Dictionary:
	var windows: Dictionary={}
	for row in cuts:
		if row.has("take"):windows[row.take]=[row.take,row.seconds]
	return windows
