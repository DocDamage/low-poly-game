extends RefCounted
const SCENES = {
	"M11_O01":["Record shop","Sol","On my recorded comparison, the station tone is steady until two short pulses interrupt one long tone. Identify the interference so we can compare it with the clock.",["Short, short, long","Long, long, short","Three equal pulses"],0,["SIGNAL_COMPARISON"]],
	"M11_O02":["Water tower","Sol","On overlap days, the live overlap is between 07:00 and 07:45. If you aren't here then, the archived recording is a separate source. We must label which source you actually used.",["Review archived recording","Verify the active overlap window"],-1,["OVERLAP_LESSON"]],
	"M11_O03":["Record shop","Sol","The recording announces July seventh, 1928. The clock punch also carries seven, but the station identification is the independent fact.",["July 7, 1928 station call","A random high note","The speaker cabinet colour"],0,["PROOF_SIGNAL_1"]],
	"X05_O01":["Neon Mile","Dex","Remy’s technician printed these cues after the show. Right here, the lights jumped backwards while the instruments kept playing. If the promoter calls it an effect, ask him what it cost.",["Review the printed cue sheet"],0,["SHOW_CUE_REVIEW"]],
	"X05_O02":["Lyric","Mira","Frame seven repeats exactly at the same point as the long pulse. Which independent reference agrees?",["Frame seven and the long pulse","The singer's costume","The ticket price"],0,["VISUAL_REPEAT"]],
	"X05_O03":["Neon Mile","Dex","The crew confirmed the guests cleared normally; Remy permits the timestamp and wants the guest list kept private.",["Debrief without guest names"],0,["REMY_TRUST"]],
	"M12_O01":["Lyric","Mira","Holt arranged a signed soundcheck record. Same recurring pulse, independent equipment and technician. File it through the route you choose.",["File the approved soundcheck record"],0,["ROUTE_SIGNAL"]],
	"M12_O02":["Record shop","Sol","Same phrase on the technician’s cue sheet as on Sol’s tape: two short calls, then one held. The music changes, the signal doesn’t. Which pattern is it?",["Short, short, long","Short, long, short","Long, short, short"],0,["PHRASE_MATCH"]],
	"M12_O03":["Lyric","Bea","The venue confirms a normal guest exit. The tech permits a redacted log or a signed technical statement. No audience identities need to be recorded.",["Retain the redacted technical log","Request approved signed technical log"],-1,["PROOF_SIGNAL_2","R3"]],
	"M13_O01":["Cab rank","Frankie","Mrs Bell needs to get to Bell Street. Book the real story taxi here and stop at the genuine destination marker. Her actual fare must complete before the token comparison.",["Book the fare"],-1,["BELL_FARE"]],
	"M13_O02":["Bell Street","Alma","The brass token has two short notches and one long. It's the same request as the dispatch recording. Which pattern opens the route?",["Short, short, long","Long, short, long","Three short"],0,["BELL_ACCESS"]],
	"M13_O03":["Bell Street","Ruth","Not yet. There are doors in that hotel that don’t lead anywhere good. Take my permission for when we come back. Tell June I haven’t forgotten her. Not for a single morning.",["Keep permission to return"],0,["FARE_TOKEN","RUTH_PERMISSION"]],
	"X06_O01":["Print works","Pearl","Two volunteered portraits show the same person decades apart. They permit comparison, not a public copy with a name attached.",["Retain anonymized portrait comparison"],0,["PORTRAIT_COMPARISON"]],
	"X06_O02":["Fairhaven","June","Ruth used to leave a tea tin on the table. Its two initials match the picture. I'd like you to keep that memory private.",["Listen and promise privacy"],0,["JUNE_TRUST","WITNESS_CONTINUITY"]],
	"X06_O03":["Cab rank","Frankie","I had another passenger who remembered a day I never lived. Record my account if you like, but please keep my daughter out of it.",["Keep the consented memory"],0,["FRANKIE_TRUST"]],
	"M14_O01":["Westbrook","Nia","The room is occupied, the work notice says vacant, and the archive statement describes a family still living here. Which fact contradicts the declaration?",["The occupied dwelling and archive testimony","The colour of the door","A rumor about the family"],0,["OCCUPANCY_COMPARISON"]],
	"M14_O02":["Row houses","June","The resident permits the exterior comparison and either an anonymous record or approved signed testimony. No interior photos without permission.",["Keep the witness anonymous","Request approved signed statement"],-1,["HOUSING_CONSENT"]],
	"M14_O03":["Council","Nia","Ward's public statement says every affected room was vacant. The comparison shows otherwise. We can request a review without evicting or naming anyone.",["File the documented discrepancy"],0,["PROOF_HOUSING_1"]],
	"M15_O01":["Crossing","Otis","The crossing's recorded sequence is seven chimes and a gap. The gap is the missing train, not a number to guess.",["Seven chimes then a gap","Six even chimes","One continuous bell"],0,["SEVEN_CHIMES"]],
	"M15_O02":["Signal box","Otis","Morning: 'train missing'. Evening: the railway vanishes. Restore the real switchboard in Activities to corroborate the two editions.",["Open switchboard"],-1,["PROOF_ARCHIVE"]],
	"M15_O03":["Union","Lena","There’s a door beneath Union that isn’t on any railway plan. It’s been locked from the wrong side for almost a century. Keep close. If you hear me calling from ahead, don’t answer.",["Descend to the Concourse"],0,["CONCOURSE_OPEN"]]
}
const STREET = ["Wharf","Sal","The crew can supply an independent gear receipt after a genuinely paid Delivery shift. Use Jobs; your wage stays yours.",["Open Jobs"],-1,["ROUTE_SIGNAL"]]
const INDEPENDENT = ["Neon Mile","Dex","Remy's approved technical cue sheet records the same independent pulse. No guest register or backstage trespass is necessary.",["File the technician's copy"],0,["ROUTE_SIGNAL"]]

static func row(id: String, route: String) -> Array:
	if id=="M12_O01":
		if route=="street":return STREET
		if route=="independent":return INDEPENDENT
	return SCENES.get(id,[])
