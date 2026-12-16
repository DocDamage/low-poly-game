extends RefCounted
const FILES = [
# Five • Nia. The family in the stairwell is missing from both sides' figures.
["budget","Room Zero","Nia",
"""Westbrook|Find the woman with the folding chair|Nia|Whenever they photograph this motel they move that chair. It’s where Mrs Soto eats. There are sixty keys. Want to bet how many families?
Grocer|Check the bread orders for Westbrook|Alma|Sixty bagged loaves and one loose heel wrapped in wax paper. I put butter on it myself.
Bakery|Compare the kitchen copies|Pip|The extra order’s addressed to Room 0. So’s the fire inspection. Somebody’s mailing letters to a staircase.|print
Council|Look up Room 0 on the plans|Vale|A linen store. No window. My mother kept her good dress in there when we stayed. Why?
Ironworks|Find the contractor’s bell board|Bo|That little wire goes straight to the laundry. Ring it now and the light comes on at the motel desk.|trace
Westbrook|Try the laundry call button|Nia|Mrs Soto answered. She does the linen for board. No lease means no replacement room under either proposal.
Courtyard|Find a witness who knew her|June|She hems my curtains. Pay her for the work, please. People keep offering her old coats instead.
Stacks|Decide how to enter the claim|Nia|She’s willing to go on record if it helps. Or we could enter just the room and keep her name out of it. I want her housed by Friday.""",
"File her statement","Count the room anonymously",
"She signed in green ink. Asked if the council had to use their real names too.",
"The clerk accepted an occupancy claim for Room 0. No name on the notice."],

["file","A Good Dry Roof","Nia",
"""Council~Print works|Pick up the hearing notice~Collect the anonymous docket|Vale~Lena|Mrs Soto’s letter just stopped a demolition vote. You’ve got one recess to show me another site.~I ran the notice before anyone could pencil in a name. Someone’s marked a vacant sorting hall on the back.
Depot|Inspect the vacant sorting hall|Nia|Good brick. High windows. The floor’s dry because nobody’s turned the taps on in twenty years.
Signal box|Test the old pressure lamps|Otis|There we go. Feed’s good all the way to the road. After that you need the original plumber’s map.|recall
Northfield|Match two generations of water maps|Cal|The north pipe froze every December. That blue line’s a spring. Same temperature all year.|print
Water tower|Separate the hall supply from the depot|Anwar|Both shutoffs were chained together. Now the hall can have water on a day when the depot can’t afford its bill.|trace
Motor Row|Price the boiler conversion|Gus|Salvaged, I can give you heat by Thursday. New one’s quieter. You’d need the grant and another month.
Westbrook|Check on the families at dinner|Nia|A quiet bed in a month or a noisy one this week. The kids voted for the boiler that sounds like a boat. Adults are split.""",
"Fit the salvage boiler","Apply for the quiet unit",
"Gus got it running. Ten kids have already asked to see the engine room.",
"Vale signed a month’s extension while we wait for the grant. We got it in writing."],

["lumber","The Spare Key","Nia",
"""Depot~Exchange|Listen for a boiler knock~Collect a guarantee on the grant|Gus~Ada|A coin was rattling in a vent. They’d taped it there for luck. Here, put it back when you’re done.~The bond cleared. There’s a penny stuck to the bottom of the envelope. For luck, it says.
Ironworks|Check the thickness of the new partitions|Bo|Every divider’s got two layers. You can finally have an argument in private. That’s a civil right, far as I’m concerned.
East Ridge|Check the occupancy rules with Vale|Vale|One household per lock. Every inhabited room needs its own key. No exceptions. I know what you’re about to ask.
Motor Row|Count the locks needed for the hall|Gus|Sixty-one cut. I made the spare a different shape. Nobody’s going to mistake it for a broom cupboard.|ask;Sixty registered households plus the family in Room 0. How many locks?;60;61;62;1;The person who washes the linen needs a door too.
Florist|Make up the last welcome parcel|Mae|Soap, fresh towel, two little pots of mint. She gave me the cuttings years ago. I’ve been waiting to give them back.
Westbrook|Check the departure board with Nia|Nia|Everyone has a number except her. I’d quite like her to go first. Work the board for me?|recall
Depot|Hand over the key to a room with a window|Nia|She put the chair by the window. I can get you a paid handover shift, or help me run the residents’ desk and I’ll put my name behind yours.""",
"Run the residents’ desk","Take the handover shift",
"I signed your nomination on Mrs Soto’s new table. She made us move it twice to catch the sun.",
"The moving fund paid your invoice. She has the key on a ribbon and her chair in the sun."],

# Six • Pearl, the typesetter on the night of the flood.
["dispatch","A Name in Lead","Pearl",
"""Print works|Catch the apprentice emptying the type tray|Pearl|Put your hand out. That’s the last lowercase e in Avalon. Every time we set a passenger’s name it drops out of the page.
Exchange|Check the printer’s bill of sale|Ada|Someone ordered a full second alphabet. Paid in tram tokens. Asked for delivery to an address on the coast.
Beach|Find the letters in the wrack line|Ivo|Those marks looked like little bird tracks till the tide went out. Read them backwards, like type.|print
Wharf|Ask about the crate marked RETURNS|Nell|A lad in a station cap came by. Wanted names for tags to tie on people’s coats. The fog was down to the water.
Signal box|Copy the porter’s signal|Otis|That’s the baggage call. Visitors always think the lamps mean go. Sometimes they mean I’m still here.|recall
Union|Inspect the ticket window|Pearl|Every tag says RETURN TO SENDER. No street. No town. Just a small e where the fare ought to be.
Bell Street|Check the porter’s room|Ruth|He rented the room for his wife. She’s waiting for a train two towns away. He thinks that if he prints her name she’ll arrive.
Print works|Choose a line for the porter|Pearl|I can print a notice for his wife, or make a whole sheet of blank address tags for the platform. We’ve got enough stock for one run.""",
"Print a personal notice","Print blank address tags",
"He pinned the notice inside his cap. His wife’s name is Elsie.",
"The platform’s full of people leaning over each other’s backs to write. Nobody had a desk."],

["plate","Carbon Paper","Pearl",
"""Union~Depot|Read the reply under the porter’s cap~Count the completed tags|Otis~Bo|Elsie answered before we sent it. She says she’s at the lake where they got married.~First sixty tags came back full. The porter’s says Elsie, lake landing. There’s no such stop on my line.
Lake|Tune the landing’s abandoned call box|Pearl|I can hear a woman spelling her name. The echo finishes each letter a little before she does.|tune
Quad|Time the gap between the calls|Ida|Exactly an hour. Ask the right question now and you’ll get an answer she gave an hour ago.
Crossing|Patch the landing through to the station|Otis|I’ve got one pair of wires left. We’ll have to put her through on the crossing bell.|trace
Ferry|Check the last departure slip|Ivo|The launch left the lake at six. Came downriver with one passenger, a woman carrying a hatbox.
Pier|Recover the carbon from the receipt|Ruth|The rain took the top sheet. Under it you can still see where she leaned on the pencil. “To the man in the blue cap.”|print
Print works|Decide how to send the reply|Pearl|I can send the carbon to the porter. Or we can read it out over the bell wire if you think the whole station ought to hear a love letter.""",
"Seal it for the porter","Read it over the wire",
"The porter put it in the lining of his cap. Even I didn’t get to read the last line.",
"Heard a cheer all the way up here. Somebody rang a bicycle bell in reply."],

["bouquet","Stop Press","Pearl",
"""Bell Street~Crossing|Find the porter’s hidden postscript~Follow the answering bicycle bell|Ruth~Otis|He showed me the last line. “Mind the middle span.” I’ve got a plate of the bridge from last week.~Bicycle messenger brought this plate. Says to look at the middle span before you print another word.
East Ridge|Compare the bridge plate with the skyline|Pearl|That dark stripe halfway up the pier is driftwood. Yesterday it was below the landing. Water’s coming up fast.|print
Northfield|Check the upstream gauge|Cal|It’s high enough to float the old mail cart. The ferry steps will be under by the next bell.
Water tower|Wake the flood signal|Anwar|The red lamp’s cracked, but the white ones can still carry a message. Give it the test sequence.|recall
Union|Check the safe side of the tracks|Otis|Keep the crowd up by the clock. Leave the river steps clear. We’ve got folks coming in from the landing.|ask;The ferry steps are going under. Where should the porter gather people?;By the clock;On the steps;On the bridge;0;Otis keeps the crowd on the high side by the station clock.
Print works|Set the directions in large type|Pearl|I’ve got all my letters back. First thing I set was ELSIE. Second thing was KEEP TO THE CLOCK.
Ferry|Give the last bundle to the messenger|Pearl|Tell me who gets the rights. The porters’ association can use our sheets forever, or the ferry will pay us to print directions on every ticket.""",
"Give the porters the type","Take the ferry contract",
"The porters put your name on their charter. It should still carry weight when you get back.",
"Ferry office paid in full. Elsie and the porter came in together to buy the first two tickets."],

# Seven • Cal's forecasts and the cost of getting a warning out.
["name","The Wrong Rain","Cal",
"""Northfield|Meet the man emptying a dry rain gauge|Cal|It’s been sunny for five days. This gauge just recorded a foot of rain. My sister says I need a holiday. I’d like a second opinion.
Lake|Compare the two gauge drums|Ida|Look where the ink runs through the paper. A summer storm, printed on a winter chart. These dates are almost a century apart.|print
Water tower|Tune in the public weather line|Sol|Hear that hiss? Rain. And somebody asking a switchboard for Northfield Hospital. They closed the place when I was in school.|tune
Stacks|Look up the last hospital register|Lena|A maternity annex stayed open on the night shift. Someone kept writing birth weights long after the ink should have dried.
Westbrook|Find the nurse who kept the register|June|My mum’s first job. She could wrap a baby in a towel with one hand and work the switchboard with the other.
Signal box|Trace the maternity extension|Otis|You’re through to the annex. If somebody answers, for heaven’s sake don’t tell them what year it is.|trace
Northfield|Choose who should take the call|Cal|There’s a nurse on the line asking for local conditions. We can send my numbers or put June on. I’m not sure she’s ready to hear her mum.""",
"Give June the receiver","Read the gauge figures",
"June said hello. Then she went out to the car and laughed for ten minutes. Apparently they both swear the same way.",
"The nurse wrote the figures down. I heard her moving the little beds away from the windows."],

["visit","Higher Ground","Cal",
"""Fairhaven~Northfield|Ask June what her mother said~Collect the amended weather chart|June~Cal|She asked me to fetch the orange blankets. I was six when she taught me how to fold one.~She called back about a draft. The glass in that ward goes before the river comes over the sill. They need blankets.
Ironworks|Find the annex laundry trolley|Bo|Rolls like a shopping cart with one bad wheel. I’ve replaced that wheel three times. Starting to think it likes the attention.
Motor Row|Test the trolley’s old call light|Gus|See that little glow when you squeeze the handle? An orderly could signal ahead without waking a baby.|recall
Row houses|Collect the orange blankets|Tess|My boy sleeps with one of those. We’ve got five. I’ve washed four. You can negotiate with him yourself for the last one.
Quad|Read the evacuation diagram|Ida|The east stairs go down to the boiler. West stairs go up to the music room. We’re going to need a ramp.|print
Depot|Pick a route for the trolley|Anwar|West ramp’s been under the stage for years. We loan it to the school when they bring out the piano.|ask;Which path gets the trolley to the music room?;Boiler steps;River lift;West ramp;2;The west stairs are the ones leading up.
Lyric|Mark out a shelter with Cal|Cal|The auditorium can hold the whole ward. Or the rehearsal rooms can give each family a door. Harder to hear a call behind a closed door.""",
"Open the auditorium","Wire the private rooms",
"They’ve rolled the grand piano to the side. I can fit the whole night shift in the front row.",
"The rooms are ready. Each crib has a bell, and I’m the one wearing the receiver."],

["interview","The All-Clear","Cal",
"""Lyric~Record shop|Test the auditorium’s public address~Tune the nursery receiver|Bea~Sol|You’ve got the whole hall. That little voice in the back is coming from the speaker itself.~Every crib’s quiet except one. Listen to the counting under the crackle.|tune
Beach|Meet the oldest survivor on the sand|Nell|My aunt remembers a nurse counting backwards. Ten, nine, eight. She thought that was how you counted until she got to school.
Ferry|Check the launch register|Ivo|Ten babies on the list. Nine orange blankets. The tenth had a great big black coat with brass buttons.
Union|Find out who lent the coat|Vale|Dad had a spare. He’d give it to me after my bath and I’d drag the sleeves all the way down the hall.
East Ridge|Compare the cuff and a family picture|Cal|That’s his patch. Someone just left the coat on the doorstep. The pockets are full of tiny name bands.|print
Council|Match the bands to the evacuation list|Nia|Ten names. Ten people. We can finally close the annex without declaring anybody missing.
Northfield|Decide who owns the warning network|Cal|I can train volunteers to run it. They’ll back you at Council. Or the county can pay you to finish the install and keep it running themselves.""",
"Train the volunteers","Take the county contract",
"Ten families signed on for the first watch. My sister took Sunday. She still thinks I need a holiday.",
"County sent your fee and a new gauge. This one’s got the year stamped on the lid."],

# Eight • access to the ballot. The radio callers change who gets heard.
["canvass","Dead Air","Bea",
"""Lyric|Take the spare headset from Bea|Bea|Ninety seconds before air, the red light came on by itself. We transmitted an empty chair for half an hour. Best ratings all season.
Record shop|Find the frequency carrying the empty chair|Dex|You hear the scrape every twelve seconds? That’s a folding chair on a tile floor. No tiles at the Lyric.|tune
Westbrook|Compare the scrape with the motel hall|Nia|That chair went with Mrs Soto. But we left the microphone behind. I thought you people picked it up.
Depot|Check the residents’ meeting minutes|Nia|They asked for an open line at every hearing. Clerk wrote down “open late.” We got an extra hour of parking.
Council|Pull the original request|Vale|I remember this one. The line went in. Nobody ever sent an operator. I’ll show you where it ends.|print
Signal box|Connect the abandoned public line|Anwar|This thing’s been live for years. All it needed was a listener. I’m suddenly very glad I don’t sing at work.|trace
Bandstand|Pick the first outside broadcast|Bea|I’ve got a dock crew who can only call on break and a night clerk who sleeps through every debate. Who gets first crack at us?""",
"Open with the dock crew","Wake up the night shift",
"Wharf got the first spot. They asked me to pronounce every name before we go live.",
"Alma’s got the line. She’s writing a question on the back of a receipt."],

["vote2","Right of Reply","Bea",
"""Wharf~Grocer|Collect the dock crew’s question~Take Alma’s handwritten question|Sal~Alma|Ask who pays when a road floods and I can’t get to work. I’m paid by the hour. Water isn’t.~Ask who’s buying the milk when the night bus stops. People think groceries just appear.
Cab rank|Price a ride home after the last bus|Frankie|Twenty-three dollars. Take two people and I’ll knock a dollar off. Don’t tell Tess I said that.
Motor Row|Read the service chart for the night bus|Gus|Nothing wrong with it. They took the seats out for a parade. Somebody forgot to ask for them back.
Neon Mile|Follow the parade lights to the last float|Mira|All sixteen seats are here. We’ve been using the front pair as thrones. Can I keep the cardboard crowns?|recall
Depot|Check the seating plan|Bo|Eight doubles. Two bolts per side. I’ll have the last row fitted before the kettle boils.|ask;Eight pairs of seats came back. How many riders can sit?;8;12;16;2;Two seats per pair.
East Ridge|Test reception on the last uphill stop|Dex|Just enough signal for a call. I can bring a second microphone if we can borrow a driver.|tune
Lyric|Decide who shares the microphone|Bea|We’ve got room for a driver to explain the route or a rider to explain what it costs to miss the bus. Pick a seat.""",
"Interview the driver","Ride with a passenger",
"Tess agreed on condition I leave in the bit where she gets lost on her own route.",
"Mrs Soto’s coming on. She asked to bring her chair. I said it deserved a credit."],

["vote3","The Extra Minute","Bea",
"""Cab rank~Depot|Collect Tess’s route sheet~Set up beside Mrs Soto’s chair|Tess~Nia|I got lost once because a whole street disappeared. I stand by that version of events.~She wants to know when she can speak. She’s been putting her hand up since they opened the doors.
Water tower|Check the delay to the live feed|Sol|A minute late. Funny thing, though. There’s already a minute on the end of the reel. Someone saved it for us.|tune
Print works|Read the back of the reel box|Pearl|My handwriting. “One minute for anyone who couldn’t get here.” I’d forgotten that promise.|print
Northfield|Ask the night watch for a weather window|Cal|Wind’s dropping. Good time for a clear signal. I’ll hold the channel until you’ve heard every voice.
Signal box|Bring the remote lines into the studio|Anwar|There. You’ve got the docks, the night shift, the motel and the back row of the bus. Nobody has to shout.|trace
Green|Check the crowd’s return feed|Wren|Everyone stopped talking when they heard the bus engine. Now they’re laughing. The driver’s just asked the mayor for exact change.
Lyric|Choose where the spare minute goes|Bea|The callers could have that minute every week. I’ll back you if you help me make it happen. Or take the station fee and put the lot in the public archive.""",
"Give callers a weekly slot","Produce the paid archive",
"They’re calling it The Extra Minute. I put my name beside yours. We go live on Friday.",
"The station paid up. Anyone can hear every word now, right down to the squeak of the chair."]
]
