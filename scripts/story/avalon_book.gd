extends RefCounted
const Cases=preload("res://scripts/story/avalon_cases.gd")
## Stable locations are sidewalk / platform positions, independent of mesh origins.
const TITLES = ["A Stranger at Home","The Man in the Photograph","The Missing Hour","Beneath Avalon","The Price of Tomorrow","Yesterday’s City","Somewhere Between","The Last Train"]
const SCORE = [0.,577.,1550.,1370.,244.,957.,1115.,1731.]
const HOME = "avalon_1708"
const SHOP = "pier_fern"
const ROOMS = {"Fairhaven":HOME, "Eddie’s":"pier_sushi", "Stacks":"avalon_Stacks", "Union":"avalon_GrandTerminal", "Exchange":"avalon_Market", "Council":"avalon_Capitol","Fern":SHOP}
const MAP = {
 "Regional airport":Vector3(344,0,-292), "Jetty":Vector3(-66,0,107), "Jump tower":Vector3(78,0,109),
 "Roof course":Vector3(1436,0,705), "Climbing wall":Vector3(1504,0,-995), "High Street arcade":Vector3(382.5,0,-159),
 "East Turn":Vector3(-1278,0,-10), "East Bend":Vector3(-1278,0,118),
 "West Bend":Vector3(-1662,0,118), "West Turn":Vector3(-1662,0,-10),
 "Fairhaven":Vector3(-1492,0,-3), "Grocer":Vector3(-1421,0,-2), "Row houses":Vector3(-1519,0,113),
 "Courtyard":Vector3(-1450,0,58), "Cab rank":Vector3(-1476,0,-4), "Wharf":Vector3(-110,0,107),
 "Eddie’s":Vector3(-19,0,102), "Pier":Vector3(-38,0,109), "Ferry":Vector3(40,0,106),
 "Fern":Vector3(210,0,-106), "Record shop":Vector3(194,0,-98), "Water tower":Vector3(30,0,-8),
 "Stacks":Vector3(88,0,-1005), "Quad":Vector3(-107,0,-1005), "Westbrook":Vector3(-1470,0,-1005),
 "Old Town":Vector3(-1504,0,-485), "Exchange":Vector3(-1371,0,-535), "Florist":Vector3(-1519,0,-522),
 "Bakery":Vector3(-1450,0,-410), "Bell Street":Vector3(-1410,0,-461), "Print works":Vector3(-1532,0,-466),
 "Green":Vector3(-16,0,-548), "Bandstand":Vector3(16,0,-539), "Council":Vector3(-85,0,-535),
 "Lyric":Vector3(85,0,-535), "Union":Vector3(-786,0,-306), "Crossing":Vector3(-698,0,-253),
 "Signal box":Vector3(-740,0,-244), "Depot":Vector3(-820,0,-240), "Ironworks":Vector3(1470,0,695),
 "Lake":Vector3(0,0,-1504), "Beach":Vector3(-1470,0,905), "Neon Mile":Vector3(1470,0,-535),
 "Motor Row":Vector3(1470,0,-6), "Northfield":Vector3(1470,0,-1505), "East Ridge":Vector3(1470,0,-1004),
 "Concourse":Vector3(0,650,0), "Relay":Vector3(-2,650,-42), "Sump":Vector3(2,650,-103),
 "Platform 7":Vector3(0,650,-176), "Bell lobby":Vector3(0,720,0)
}
# Home, work, evening haunt, occupation, personal problem, errand, task and memory.
const PEOPLE = {
 "June":["Fairhaven","Row houses","Courtyard","landlady","I put out two cups each morning. I live alone. My sister went out to buy tea in 1928.","Bakery","Find the tea tin with two initials","You brought Ruth’s tea home. I can set the table again."],
 "Frankie":["Row houses","Cab rank","Union","cab driver","I remember every passenger. My daughter thinks I invented the lady who tips in stamps.","Print works","Match the passenger’s stamp to a postmark","My kid framed the envelope. Now she wants to be a detective."],
 "Eddie":["Grocer","Eddie’s","Pier","chef","The bank owns the kitchen. All I own is Dad’s terrible handwriting.","Wharf","Ask the net menders to read a flour-stained recipe","It says fennel. We’ve been putting funnel cake in the soup."],
 "Lena":["Old Town","Stacks","Exchange","historian","A page vanishes every time I catalogue a timetable. I’m afraid to open the last one.","Signal box","Make a rubbing of the brass schedule","Your rubbing stayed put. Tonight I can sleep."],
 "Vale":["East Ridge","Council","Green","developer","I grew up in a motel after the washout. I still keep the key. There are sixty families there tonight.","Westbrook","Survey the temporary family rooms","You counted the cots. Most people just count the windows."],
 "Ruth":["Bell Street","Print works","Pier","press photographer","June thinks I left her. I’ve spent ninety-eight years trying to get home before the tea goes cold.","Fairhaven","Leave a warm cup on June’s step","There was steam in my darkroom this morning."],
 "Kit":["Courtyard","Fern","Lyric","window dresser","I change the mannequin every night. Yesterday it was wearing my wedding suit. I haven’t proposed.","Florist","Pick out a buttonhole and a spare","We both said yes at once. The dummy kept the jacket."],
 "Sol":["Bakery","Record shop","Bandstand","radio engineer","I keep broadcasting my mother singing. She never recorded a note.","Water tower","Trace a pirate aerial to a music box","Mum remembered winding it for me when I was small."],
 "Nell":["Row houses","Wharf","Beach","salvage diver","There’s a waterproof suitcase on my mooring. I’m afraid it’s the one I lost with my rent in it.","Ferry","Check the lost luggage ledger","The ferry kept my cash dry. I bought better rope."],
 "Otis":["Westbrook","Depot","Crossing","signalman","I run a choir of crossing bells. The alto has been missing since the last train.","Ironworks","Collect a cast bronze clapper","You gave me back middle C."],
 "Mira":["East Ridge","Lyric","Neon Mile","understudy","I’m understudying myself. Someone with my face takes the evening bow.","Record shop","Compare the matinee record with the evening take","My double sings flat. We’re doing a duet."],
 "Pip":["Grocer","Bakery","Quad","baker","The Route Six goat keeps turning up with bakery receipts tied to its horns.","Northfield","Follow the goat’s tab to the dairy","Turns out he’s our milkman."],
 "Ida":["Westbrook","Quad","Lake","astronomer","One night the stars ran backwards. I need a witness who wasn’t looking through my telescope.","Beach","Ask the lighthouse keeper about the dawn","You saw the pencil marks. We’ve had two Thursdays."],
 "Bo":["Fairhaven","Ironworks","Motor Row","welder","I build little trains for kids. One came back full size. The wheels don’t fit in my shed.","Depot","Measure a suspiciously small siding","You found a home for my accidental locomotive."],
 "Ada":["Florist","Exchange","Green","auctioneer","Someone bid a year of their life for a cracked watch. I’m afraid I sold it to them.","Union","Return the watch to the clock room","The second hand started moving. My bidder just turned thirty again."],
 "Gus":["Cab rank","Motor Row","Wharf","mechanic","I fix taxis. Frankie’s came in with a nest of paper cranes where the engine goes.","Stacks","Find the folding instructions","We unfolded an entire street map."],
 "Wren":["Courtyard","Green","Ferry","gardener","I planted a seed at breakfast and spent lunch in its shade. Now the roots are under the station.","Lake","Find a cutting of the original willow","We can move the tree and keep all its years."],
 "Mae":["Bakery","Florist","Bandstand","florist","I deliver a wreath every Friday to a man who insists he’s still alive.","Council","Correct a very premature death certificate","He sent me flowers for a change."],
 "Ivo":["East Ridge","Ferry","Eddie’s","ferryman","I hear knocks from the dry dock at low tide. They spell my old dog’s name.","Pier","Listen beneath the loose planks","A collar! That old retriever learned to swim right here."],
 "Alma":["Row houses","Grocer","Old Town","night clerk","An account from 1928 pays itself every morning. I want to send a thank-you.","Bell Street","Slip a receipt through the old mail slot","Tomorrow’s balance says ‘you’re welcome’."],
 "Tess":["Row houses","Cab rank","Record shop","cab dispatcher","My son sleeps through sirens. Without the soft hiss of my dispatch radio he’s up all night.","Water tower","Record thirty seconds of quiet from the relay","He fell asleep before the tape finished. So did I."],
 "Sal":["Beach","Wharf","Ironworks","harbor inspector","I can tell you the safe load of any pier. I can’t tell my dad I sold his boat.","Ferry","Ask the new owner for a ride on Sunday","Dad’s bringing two sandwiches. He knows. Always did."],
 "Dex":["Neon Mile","Lyric","Water tower","field recordist","I’m collecting sounds Avalon is about to lose. Nobody lets me near the old lift.","Exchange","Ask the night guard for one last ride","Floor three squeaks like a gull. That lift deserves a credit."],
 "Anwar":["Old Town","Depot","Bakery","traction electrician","I write down every fault. My girl wants a page of things that worked.","Bandstand","Test the lights for the school concert","Every bulb, first try. She stuck the page on our fridge."],
 "Nia":["Westbrook","Council","Courtyard","housing advocate","I can recite 63 clauses of the housing code. My own window’s been stuck since May.","Motor Row","Find a sash weight that fits Nia’s window","First good breeze in months. Blew my case notes all over the courtyard."],
 "Pearl":["Bell Street","Print works","Florist","typesetter","Every time I spell my name in lead I lose the P. Earl gets all my mail.","Stacks","Check the spelling on a library card","They fixed it. Earl wants me to know he liked my aunt’s postcards."],
 "Cal":["Northfield","Lake","Quad","weather observer","My sister says the rain gauge is a terrible anniversary gift. She hasn’t seen the engraving.","Ironworks","Pick up the engraved brass sleeve","Every storm since our wedding. She remembered the big one too."],
 "Bea":["East Ridge","Lyric","Green","debate producer","I have thirty seconds of dead air to fill and one very shy poet.","Record shop","Borrow a microphone with a long cable","He read from the hallway. Whole place stood up for him."]
}
const ROMANCE = ["Lena","Frankie","Kit","Mira","Gus","Nell","Wren"]
const SECRETS = {"Lake":"A reflection without a shore • the lake clock reads 06:60.","Print works":"Negative 7 • two exposures share one frame.","Depot":"A return punch • its teeth fit both dates.","Beach":"A glass insulator • it hums when the clocks agree."}
# Each row is a unique encounter. Routes can omit or substitute field work.
# id | place | objective | speaker | discovery | optional response pair
const CHAPTERS = [
"""keys|Fairhaven|Ask June about the second key|June|You paid your deposit with a ten that went out of circulation before I was born. I kept it. Call me sentimental.|Keep my secret|You owe me the truth
grocer|Grocer|Check the milk delivery book|Alma|Two bottles, same flat. One signed for at seven. The other at seven again. I’m charging you for one.
yard|Courtyard|Trace the chalk arrows through Fairhaven|Kit|That’s my drawing of the neighborhood. That missing square? Every time I draw it someone erases a whole street.
row|Row houses|Find the door with a brass seven|June|The brass was off a train. Someone left it on my step the day I lost my sister.
cab|Cab rank|Read Frankie’s passenger log|Frankie|You’re listed under lost property. Don’t take it personally. I’m in there too, twice.
job|*|Accept an offer and finish a paid shift via Jobs|Frankie|First paycheck! Spend it carefully. They don’t give refunds on yesterday.
stub|Union|Compare the pay stub to a ticket punch|Otis|Your employer uses a railway punch. See the missing tooth? That’s how I know it’s mine.
firstprint|Print works|Develop the edge of the photograph|Ruth|Don’t touch the emulsion. Look at the edge. Number seven in a roll of six.
ferry|Ferry|Match the silhouettes across the harbor|Ivo|That shed blew away in the storm. I was nine. I watched it sail past with my lunch inside.
firstpier|Pier|Stand where the stranger stood|Frankie|Same railing. Same face. Same scar on the rail. You can stop pretending it’s your granddad now.
supper|Eddie’s|Ask who owned the pier in 1928|Eddie|My family rented it. The owner’s name is in the deed box, under a stack of bills I’d rather not look at.""",
"""stock|Wharf|Check Eddie’s supply line|Nell|No fish on credit until Friday. But that restaurant fed my dad when the docks closed. I won’t see it go.
partner|Eddie’s|Offer to help Eddie|Eddie|I need hands at the counter or someone who knows these waters. Pick your poison. The soup is safe now.|Work the counter|Fish for Eddie
service|Eddie’s|Serve three orders or sell Eddie two fresh catches|Eddie|The woman at table seven asked me to tell you the train waited. She called you by name.
stranger|Pier|Catch the customer before she leaves|Ruth|You’re early. You haven’t even signed it yet. Don’t worry about the ink. It comes off eventually.|Offer her a seat|Ask for proof
bank|Exchange|Find the mortgage number|Ada|Lot seven. The bank can take the kitchen but the land belongs to a trust. It needs two signatures.
seal|Florist|Identify the flower in the seal|Mae|Marsh marigold. Try the low ground. Before the railway we called it the Green.
plat|Green|Read the surveyor’s stone|Wren|The old boundary runs right under this tree to the pier. Somebody gave away a fortune.
case|Wharf|Land a catch here with R or trace the employee case through freight|Nell|A railway employee’s dispatch case. Wax seal, still dry. Inside, a deed key and a strip of film.
lock|Eddie’s|Open the deed box|Eddie|My grandmother signed here. And right underneath, in ink as blue as the day it dried… {you}. That’s you.|Make the deed public|Keep Eddie safe
verify|Stacks|Search the local newspaper index for your name|Lena|AVALON RECORD • 7 JULY 1928. {you} and a dockside cook buy the pier for one dollar. The next column is blank.
lens|Quad|Put the deed under ultraviolet light|Ida|Someone scrubbed a clause. “Until the last train carries its last passenger.” There’s a second date underneath.
wake|Fairhaven|Tell June who signed the deed|June|Get up early. Listen to the city when the clock strikes seven. And please, if you see Ruth, tell her I kept the kettle.""",
"""aerial|Record shop|Help Sol isolate the interference|Sol|At seven the dial slides left by itself. Every station, same announcer. I’m recording it on a wire spool.
radio|*|Hear Union wireless at 07:00|Sol|I’ve got it. July seventh, 1928. Number seven is an hour late. The interference is the sound of two clocks disagreeing.
relay|Water tower|Take a bearing on the old transmitter|Sol|It’s bouncing off the water. The station isn’t up here. It’s under our feet.
passenger|Cab rank|Collect Frankie’s night passenger|Frankie|Mrs Bell asks for 7 Bell Street. They tore that address down decades ago. Take my cab. Don’t let her pay in stamps.
taxi|Bell Street|Drive Mrs Bell to the demolished address and stop|Alma|She gave you the fare, didn’t she? That brass token bought a bed at the Bell Hotel.
witness|Bakery|Ask who saw the hotel fall|Pip|Mum kept the hotel register. Same name signed in every July seventh. Never signed out.
missing|Bell Street|Enter the lost hotel during the overlap|Ruth|My darkroom’s upstairs. They knocked it down with me still inside. For a few minutes every morning I can open the door.
ledger|Bell lobby|Check room seven’s pigeonhole|June|That’s my handwriting on the envelope. “Come home, Ruth. I’ll leave the light on.” I never got it back.
transcript|Stacks|Compare the two front pages|Lena|Morning edition, train missing. Evening edition, no railway at all. Which one survived in your pocket?
bells|Crossing|Watch the crossing at 07:00|Otis|Seven chimes and then a gap. The crossing thinks a train is coming. It’s been waiting my entire career.
signal|Signal box|Decode the call sign|Lena|The hotel phone rings the same pattern. Short, short, long. A request to enter a closed section.
meet|Union|Bring Lena the dispatch case|Lena|I found a door they forgot to erase. Hold the light. If we hear my voice ahead of us, keep walking.""",
"""descent|Union|Descend with Lena|Lena|I used to come here with my father. He drew this passage from memory and lost his job for it.
wire|Relay|Trace the copper line|Lena|Two circuits. One turns on the lamps. The other winds every clock in town back an hour.
pump|Sump|Start the drainage pump|Otis|The float is stuck. Bleed the air before the motor kicks in.
fuse|Relay|Reconnect the platform lights|Lena|Look at the names in the tiles. Every one of them was on the missing train.
sealed|Platform 7|Unseal the platform gate|Lena|That’s my dad’s lunch pail. The apple is still warm from his pocket.
clock|Concourse|Read the stationmaster’s instructions|Otis|Route power through the Green, not the hotel. The earth under the roots is the only thing keeping both clocks steady.
parts|Ironworks|Collect an insulated rail joint|Bo|I cast it from the old pattern. Somebody already paid in full. Initials V.V.
tool|Motor Row|Fit the missing brake handle|Gus|The red notch is for platforms. Stop with the white line under the cab. Don’t make me tow you.
track|Depot|Lay the missing section of the line|Otis|That click is the sound of the line joining up again. The city forgot to cancel our insurance.
switch|Signal box|Set the old route to Platform 7|Lena|I’ll watch the signal. You take the controls. Stop twice and let the line breathe.
train|Union|Operate the first train through the tunnel|Otis|First arrival in ninety-eight years. One ticket sticking out of the machine. Paid for by Vale.
inquiry|Council|Demand the railway accounts|Vale|I bought the debt. You want to know why? Come look at the rooms I grew up in.""",
"""motel|Westbrook|Visit the temporary housing wing|Vale|My mother slept upright so we could share the bed. Tonight sixty families will do the same. The Green could house them.|Show me the numbers|There must be another site
budget|Council|Audit the redevelopment budget|Vale|Sell the Green, clear the railway bonds, build homes above the shops. Keep it, and the city owes a fortune on Friday.
tenants|Fern|Meet Kit beneath the closure notice|Kit|If the lease lapses they get the whole row. We have the stock but nobody left to guarantee the rent.
lease|Fern|Protect Fern through ownership or a tenants’ petition|Kit|They can’t serve the notice now. I kept the original. Look who signed for the land beneath the shop.
file|Stacks|Find Vale’s name in the bond register|Lena|Victor Vale Senior. Night engineer. He borrowed against the land to bring the train back. His son inherited every penny of it.
father|East Ridge|Return the engineer’s badge|Vale|He went to work with a packed lunch and didn’t come back. I built a company to buy one train, and I still can’t find him.
protest|Bandstand|Hear the market traders’ objections|Ada|Take our square away and the station loses its ground. Keep it and somebody has to pay those families’ rent.
survey|Old Town|Inspect the historic frontage|Wren|The little arcade is gone. Salvage the timber and the lamps and we can prove restoration pays for itself.
lumber|Northfield|Select reclaimed timber|Bo|The initials on these beams match the pier. Reuse them and you keep a piece of every shop that stood there.
build|Old Town|Rebuild three bays of the historic arcade|Wren|People stopped to watch and stayed to shop. First day’s rent goes straight to the housing fund.
deal|Green|Answer Vale’s offer|Vale|I could use a partner who knows what it costs to keep a promise. Or an opponent who can read a balance sheet.|Negotiate with Vale|Organize the traders
departure|Union|Wind the station clock back to 1928|Lena|Hold your ticket against the glass. The hands will stop at seven. When they move again, so will you.""",
"""arrival|Union|Find the night engineer in 1928|Otis|You’re the relief? Your badge looks a little odd. Never mind. Number seven has been standing here an hour.
dispatch|Depot|Check the train consist|Bo|One mail van, two coaches, sixty people and a photographer riding for free. They won’t let her off with the negatives.
telegraph|Signal box|Send the all-clear to the pier|Ruth|I’ve got a camera and exactly one plate. Meet me at the hotel before we lose the light.
hotel|Bell Street|Visit Ruth’s darkroom in 1928|Ruth|You’re the one who hired me. Said you’d need a picture to prove you had ever been here.
plate|Bell lobby|Load the glass plate|Ruth|Don’t lift the shutter until the tide line touches the seventh nail. I wrote it on the sleeve for you.
paper|Print works|Set the missing newspaper column|Alma|We can print the warning or the names. Only one will fit before the press runs.|Print the warning|Print all sixty names
market|Exchange|Raise a dollar for the trust|Ada|I’ll buy the last seat on the train for a dollar. Promise it to whoever has the farthest to go.
bouquet|Florist|Carry marigolds down to the waterfront|Mae|These are for the lady opening a kitchen. I think she’s nervous. Tell her everybody is on her side.
cook|Eddie’s|Meet the first owner of the kitchen|Nell|My boy says one day we’ll own this whole pier. I’d settle for not getting moved along every time the weather turns.
sign|Pier|Sign the original deed beside the cook|Ruth|Your hand knows the shape of it. One dollar and a promise to keep the platform open. Now stand by the seventh nail.
exposure|Pier|Stand for Ruth’s photograph|Ruth|There. You can stop holding your breath. You look like you’ve just seen a ghost. Funny thing is, you’re the ghost.
letter|Ferry|Send the print to Frankie|Ivo|I’ll put it in the back seat. What do you mean, which cab? There’s only ever been one yellow cab in this town.
return|Union|Ride back to the present|Lena|You were gone for a second. You came back with wet shoes and a newspaper that wasn’t in the stacks this morning.""",
"""print|Stacks|Read the column you printed|Lena|The blank column is full now. You didn’t just visit the past. You made the paper I learned to read from.
name|Quad|Compare the passenger lists|Ida|Every passenger has a return time except one. You got on at an ordinary stop, in a city you used to call home.
home|Fairhaven|Open the suitcase under your bed|June|You knew about the flood. You bought a ticket to warn the passengers. The price of crossing was the memory of why.
memory|Lake|Listen to the submerged station bell|Sol|That’s your voice on the wire. “Hold the seven. The bridge is under water.” You saved sixty lives. The hour got stuck instead.
visit|Cab rank|Ask Frankie about the previous attempts|Frankie|Every loop you give me the print. Every loop you swear you’ve never met me. I’ve run out of ways to make it funny.
test|Union|Travel deliberately to 1928|Lena|This time take your name with you. Write it on the inside of your wrist if you have to.
rescue|Platform 7|Release the stranded passengers in 1928|Ruth|One by one, down the platform. Your voice is the last one they hear before the clocks catch up.
engineer|Concourse|Find Vale’s father|Otis|He held the switch open with his own hands. Here’s the note he left. “Vic, build something they can afford to live in.”
now|Union|Bring the note back to the present|Vale|I used to think he chose the railway over me. He was holding the door for everybody else.|Hand him the note|Ask him to read it aloud
interview|Record shop|Record the survivors’ testimony|Sol|They remember your voice. They remember the flowers. One of them remembers the way home.
trust|Eddie’s|Read the last clause with Eddie|Eddie|The last passenger is you. When you choose where to get off, the land goes to the city. We get a vote.
forum|Lyric|Open the public debate|Mira|Tonight we give each side the same time. Yes, even the goat. We have rules now.""",
"""canvass|Green|Launch the campaign for the Green|Wren|People need a kitchen, a roof and a place to meet. If you want their vote, go and hear which one they’re missing.
vote1|Grocer|Canvass the Fairhaven families|Alma|We can’t eat a statue. Who pays for our groceries when the rent goes up?|Guarantee market stalls|Offer rent relief
vote2|Wharf|Talk to the waterfront workers|Nell|The water comes up higher every winter. I need to know what happens when it reaches the kitchen.|Reinforce the pier|Move the kitchen inland
vote3|Westbrook|Visit the motel voters|Vale|My old neighbors have heard a lot of speeches. Which roof can you put them under this winter?|Convert empty offices|Build above the Green
poll|Council|File your ballot in Election|Lena|Polling closes when you sign. You can back the trust, take Vale’s plan or run the works yourself if you have the votes.
future|Green|Ratify the city’s future|Vale|The land is yours to give back. Whatever you sign, someone will have to live with it.
farewell|Fairhaven|Tell June the train is leaving|June|I’ve stopped charging you for the missing hour. I’m still charging for the tea. Tell my sister I love her.
lastmeal|Eddie’s|Share a last meal on the waterfront|Eddie|My grandmother kept a place set for the person who gave us the pier. I thought it was a tradition. It was a reservation.
lastcab|Cab rank|Return the photograph to Frankie|Frankie|Keep it. For once I’d like to meet you tomorrow and have you remember my name.
lastbell|Crossing|Listen for the last signal|Otis|Two short, one long. Permission to enter. No signal for goodbye.
belong|Union|Choose where you belong|Lena|The city made its choice. This one’s yours. Where do you want to wake up tomorrow?"""
]
static func script_for(index:int) -> Array:
	var beats=[]
	for row in CHAPTERS[index].split("\n",false):
		var f=row.split("|")
		beats.append({"id":f[0],"place":f[1],"task":f[2],"who":f[3],"line":f[4],"options":Array(f.slice(5))})
	return Cases.expand(beats)

static func address(person:String,hour:float) -> String:
	var entry=PEOPLE[person]
	var start=7+PEOPLE.keys().find(person)%4
	return entry[1] if hour>=start and hour<start+9 else (entry[2] if hour>=start+9 and hour<22 else entry[0])

