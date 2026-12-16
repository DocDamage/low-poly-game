extends RefCounted
const FILES = [
	# Tess • the night shift’s unofficial cab service
	["yard", "Cab Zero", "Tess", """Cab rank|Ask Tess who erased the square|Tess|Guilty. Kit drew a cab stand there. We closed it years ago. Then my board lit up. Cab Zero has a fare waiting right where I rubbed it out.
Fairhaven|Isolate the open cab channel|June|Hear that little wheeze behind the caller? It’s the bellows on my neighbor’s door. Listen for the second wheeze. He always forgets his lunch.|tune
West Turn|Look for the man with two lunches|Frankie|He’s got one lunch for his wife. She’s coming off nights, he’s going on days. They get ten minutes together on the corner if the bus behaves.
West Bend|Match Kit’s chalk plan to the street map|Kit|There. The cab stand was halfway round the bend. All that’s left is a row of four buttons on a post. One for each corner of the estate.|print
East Bend|Repeat the flashes on the call post|Gus|Still works. Each press puts a light on at the next corner. Come the end of a shift you could see it all the way down the block.|recall
East Turn|Check the initials cut into the post|Alma|I carved those. We’d put a zero on the fare slip when a driver going home could take us along for free. Only worked if we knew who was going where.
Grocer|Find out who still books Zero|Pip|Tess’s little boy came in for a pencil. He’s drawn up a list of people whose breakfasts go cold. His mum’s on top.
Courtyard|Pick a way to take bookings|Tess|I kept telling him I’d be home for breakfast as soon as the board went quiet. He’s trying to cut my workload. Do we put up a ride board or let people ring me in private?""",
		"Post a public ride board", "Keep bookings by phone",
		"Kit painted the board. Someone’s already drawn a tiny plate and fork next to my name.",
		"Calls come straight to my headset. Three people asked for the same lift without knowing it."],

	["job", "Four Minutes Late", "Tess", """Grocer~Row houses|Compare the cards on the board~Pick out the three callers|Alma~Tess|Hold those cards up to the light. Different handwriting, same little boot stamp. The boot belongs to the night cleaners.~I played the calls back with permission. That squeak under all three voices is a cleaner’s cart with a bad wheel.|print~tune
Cab rank~Courtyard|Ask Frankie why he left alone~Hear the cleaners’ side|Frankie~Kit|I wait till six forty. All three cleaners are still upstairs at the market then. After that I’ve got a train to meet.~I finish the windows before they do the floors. They stand at the glass watching Frankie pull away. He’s halfway to Union before they get downstairs.
Bakery|Check the time on the bread van’s ticket|Pip|I sign out the first tray when the cleaners lock up. Six forty-four on the dot. That’s four minutes after Frankie leaves.
Bell Street|Rebuild the cab route on the dispatch board|Tess|There’s a cut through the old carriage yard. Use it and Frankie can leave four minutes late and still beat the train. If the gate opens.|trace
Old Town|Identify the gatekeeper|Mae|I keep the key with the ribbons. Frankie can have a copy. Mind you, his cab has room for three passengers and my niece just joined the cleaning crew.
Exchange|Count the people left on the curb|Tess|Exactly. We’d be asking four women to pick one to walk. Let’s see what else rolls through here before sunrise.|ask;If the whole cleaning crew comes, how many still need a lift after Frankie fills his cab?;Nobody;One person;Two people;1;Mae’s niece brings the crew up to four. There are three seats.
Union|Find the empty vehicles on the return sheet|Otis|The market van has a second row of seats. The ferry runs a minibus up here for the early train. Both drivers go home with nothing but the radio for company.
Depot|Choose a second driver for Zero|Tess|The van can take the whole crew, except on market holidays. The ferry can spare one seat every day if Frankie keeps his three. Whose keys shall I sign out?""",
		"Book the market van", "Split the run with the ferry",
		"Four cleaners in one van, arguing about who gets the window. I’ll handle holidays.",
		"The ferry driver offered the front seat to Mae’s niece. She gets to call the stops."],

	["firstprint", "Breakfast at Seven", "Tess", """Exchange~Bell Street|Inspect the van’s holiday roster~Meet Frankie at the carriage gate|Ada~Frankie|The drivers voted to cover holidays. Then the accountant found this clause about passengers. He’s circled it hard enough to tear the paper.~The minibus has kept every booking. Now the ferry office wants to know who’s paying for the extra miles. Take this sheet. I’ve worn through it with my thumb.
Old Town~Bakery|Overlay the two permit pages~Match the mileage slips|Pearl~Pip|See the line under the fold? We’ve had permission to carry passengers since the city started a fund for night workers.~Two sets of miles with the same receipt number. There’s a city fund for the extra run. They’ve been billing it as an empty trip.|print
Green|Find the fund’s old collection box|Wren|The plaque used to say ‘A ride home for the last one out.’ For years we sent the coins to an office that kept sending them back.
Council|Trace the payments to a live account|Nia|The account’s still open. They’ll cover the fuel and drivers’ time if someone takes responsibility for dispatch. Guess whose name they put down.|trace
Bandstand|Ask Tess about the new shift|Tess|Mine. Six till eight, seven mornings a week. I told my boy the good news and he asked if we could start having breakfast at night.
Water tower|Tune in to the relief desk|Sol|That’s the harbor dispatch desk checking in with the first boat. They’ve got a spare headset. And a kettle so old it gets its own safety inspection.|tune
Wharf|Hear the harbor offer|Sal|We can take the morning calls. Or the drivers can share a rota and keep control of their own runs. Our office pays for training if you set up the desk.
Pier|Decide who will answer Cab Zero|Tess|Either way I get to eat with my boy. Train the drivers for free and I’ll put my name behind you. The harbor’s offering $150 to train their staff. Who gets the headset?""",
		"Train the drivers for free", "Train harbor staff • $150",
		"The drivers have the board. You’ve got my endorsement. My son made toast and drew a zero in the butter.",
		"Your $150 came through. The harbor took the first call before I’d cracked an egg. My boy asked me to stay for two."],

	# Sal • two blue boxes at the fish auction
	["stock", "The Weight of Water", "Sal", """Pier|Read the hold tally with Sal|Sal|The Small Mercy landed twelve boxes. Only ten came up for sale. That was my dad’s boat until I sold it. I’d very much like a dull explanation.
Eddie’s|Count the lids in Eddie’s delivery photo|Eddie|Ten silver lids. I remember because the buyer made me put them in pairs. Said it looked better for the bank.
Ferry|Line up the two views of the landing|Ivo|There are your other two. Blue lids, under the gangway. Look how low the man’s carrying them. There’s weight in those boxes.|print
Wharf|Test the scale’s indicator lamps|Nell|The scale’s fine. Both blue boxes crossed it full. When I saw them again there was enough ice left to chill a drink and a little heap of parsley.|recall
Water tower|Ask who buys parsley by the armful|Pip|The relief kitchen. They make fish pies on Thursdays. The pastry’s mine. I put a tiny tail on each one so the cooks know which end to start from.
Record shop|Recover the end of the auction call|Sol|Hear him after the hammer? ‘Ten to market, two to the table.’ Then a second voice reads out twelve lots for the auction fee.|tune
Fern|Work out how many lots were overcharged|Kit|I do the kitchen’s books. We get the blue boxes as gifts. No sale, no fee. Someone’s been charging every boat for the privilege of feeding us.|ask;The auction charges once per box sold. How many fees should the boat have paid?;Two;Ten;Twelve;1;Listen to the auctioneer’s split. Only the market boxes went under the hammer.
Lyric|Choose how Sal should challenge the bill|Sal|Dad started the blue box run. If I call a public weigh-in, every skipper can bring a bill. If we check his ledgers first, we can keep the kitchen out of the papers. Which way?""",
		"Call a public weigh-in", "Audit Dad’s books privately",
		"The skippers lined up before the scales were even uncovered. Bring a clip for all this paper.",
		"Dad kept the books in a biscuit tin. I’m taking it to the ferry office before the tide turns."],

	["stranger", "A Line Through the Table", "Sal", """Wharf~Ferry|Compare the skippers’ fee slips~Restore the faded ledger page|Nell~Ivo|Six boats, six identical bills. The charges all started the week a new form came down from City Hall.~Your biscuit tin leaks. Hold the carbon against the lid. There’s the date they brought in a new city form.|print
Water tower~Record shop|Hear the weighmaster’s statement~Clean up Dad’s recorded minutes|Sal~Dex|The weighmaster read the form to his boss over the radio. Listen to the reply. ‘Put everything in one column.’~That little cough is Sal’s dad leaning over my recorder. ‘They’ve put everything in one column.’ Then the whole room’s up on its feet.|tune
Bandstand|Find the market’s old notice board|Wren|I used to pin the rules up here. Two headings. Sold by weight on the left, given by the box on the right. Guess which half they left off the reprint.
Green|Ask the kitchen who gets the pies|Kit|Night crews. People between jobs. Lately a few of the skippers who give us the fish. They eat out back where the younger hands can’t see.
Council|Follow the fees through the accounts|Nia|Every extra dollar went into a fund for replacing broken fish boxes. The box maker closed down eleven years ago. Nobody’s touched the money.|trace
Union|Check the box maker’s final consignment|Otis|The firm shut, yes. The last load’s still here, paid for and waiting on a forwarding address. Blue lids right up to the rafters.
Bell Street|Find the petition under the old letterhead|Pearl|Sal’s father got every crew to sign for a refund. On the back he’s written ‘Ask them again when they see the state of the boxes.’
Old Town|Settle the claim with Sal|Sal|The crews agreed we could take cash back now or use it to fit out those spare boxes and cover ice for a year. Dad left the deciding vote to the next inspector. That’s me. Help?""",
		"Refund the crews now", "Fund boxes and ice",
		"Checks issued. The smallest crew bought back a net they’d pawned. We still need a way to get the pies up the hill.",
		"The new boxes hold ice till supper. The skippers put the first two aside for deliveries up the hill."],

	["lock", "The Last Fish Pie", "Sal", """Wharf~Ferry|Check the basket latches~Test the lid lamps on the new boxes|Nell~Ivo|See those old baskets? We paid a net mender to sling them on our carts. Watch for the green light when both clips catch.~Green for cold, amber for a loose lid. Beautiful. I could take a box to the far end of the line and bring you back the same lump of ice.|recall
Pier~Water tower|Count the baskets on the carts~Read the labels at the ice house|Sal~Sal|Every basket has a name on it except this last one. The card says ‘For whoever’s left on duty.’ In Dad’s unmistakable scrawl.~There’s one box here I didn’t order. ‘For whoever’s left on duty.’ I’d know Dad’s capital F anywhere. Looks like a bent anchor.
Fern|Match the kitchen tickets to the labels|Kit|See the sliver of blue at the bottom? We’ve always kept one pie for the person who locks up. Our delivery drivers keep passing it on.|print
Lyric|Catch the usher before closing time|Mira|I took a bite once. Then I got to thinking about the person who’d still be awake when I got home. Now I bring it to the night gardener.
Green|Follow the pie to the next shift|Wren|I sent it on to the library cleaners. This morning it came back with a fork and a note saying ‘Please, somebody eat this.’ It’s a very well-traveled pie.
Council|Plot the last delivery on the route board|Tess|Look at that loop. Every single person sends the last meal to the next shift. We could break it by giving the box a permanent address.|trace
Bandstand|Find a table where shifts overlap|Pip|This bench seats six. Split one of my big pies here at changeover and there’ll be a face at the other end of every slice. I’ll bring plates.
Quad|Agree on a supper plan with Sal|Sal|The students want a free supper club on the bandstand. The university will pay you $150 to set up a regular night canteen here instead. I’ll back your campaign if you organize the club. Where do we eat?""",
		"Start the supper club", "Open the canteen • $150",
		"You have my endorsement. Six at the first table, including Dad. He went straight for the pastry tail.",
		"The night canteen paid your $150. Dad came by at closing and asked if he could take a slice to the harbor."],

	# Dex • a cinema audience you can hear but never see
	["relay", "An Empty House", "Dex", """Record shop|Find the handclaps on Dex’s spool|Dex|There. Applause, clear as day. I recorded it in the Lyric with the doors locked and the seats up. I even checked under the piano.|tune
Fern|Inspect the window display for the Lyric|Kit|I dressed those mannequins myself. If any of them have learned to clap we can double the ticket price. Try the girl who does the curtain calls.
Lyric|Repeat Mira’s curtain cues|Mira|That’s when the house lights come up. Listen again. The clapping starts before I take my bow and stops dead when I step on the loose board.|recall
Bandstand|Compare the sound of a hollow stage|Dex|Put a heel down here and the whole box sings. At the Lyric someone under the stage could feel Mira’s foot land. What would they be waiting for?
Green|Ask who worked below the stage|Bea|The old picture show had a crew in the pit. A sheet of tin for thunder, a pair of boots for a chase. The audience never saw their faces.
Council|Align the building plans from both theaters|Lena|The Lyric bought the Bell Hotel’s old picture organ. Look where the builders ran the pipes. One end of that instrument is still over in Old Town.|print
Union|Check what arrived with the organ|Otis|An enormous crate of left shoes. The porter said the right ones went to the hotel. I assumed he was winding me up.
Depot|Choose which half of the act to follow|Dex|There’s a luggage tag on one heel and a woman counting under the claps. I can follow her voice or find out who packed the shoes. Which lead do we take?""",
		"Follow the counting voice", "Trace the shoe crate",
		"Isolated the count. She clears her throat before every take. Mira thinks she knows the voice.",
		"The heel tag says Bell Laundry. Apparently they took in shoes as well as sheets."],

	["witness", "A Pair of Left Feet", "Dex", """Bell Street~Exchange|Tune in to the woman counting~Match the laundry tags to the invoice|Mira~Ada|My great-aunt Vi. She used to count us in for skipping rope just like that. She ran the effects crew at the Bell.~A dozen left shoes, ordered by Violet Pike. Vi to her friends. She ran the effects crew at the Bell. I auctioned her props when it closed.|tune~print
Florist~Old Town|Ask about Vi’s skipping games~Find the buyer of Vi’s shoes|Mae~Kit|Vi made us walk in pairs. One child in a hard shoe, the other in a slipper. Close your eyes and a whole crowd came round the corner.~I bid on a pair for the shop window. I got one boot and one slipper. Vi put a note in the box. ‘There,’ she said. ‘A leading man and his landlady.’
Print works|Put Vi’s cue sheet back in order|Pearl|Each line sits under a different frame of film. It’s a comedy. A man’s trying to sneak upstairs with a goat and the landlady’s still awake.|print
Bakery|Test the effect of two wooden spoons|Pip|There’s your goat on the stairs. Played it for the one on Route Six. He took it as a personal insult.
Grocer|Identify the two sets of footsteps|Alma|That slow slipper is the landlady. Vi used to tell me the trick was to leave a long silence after the last hoof. Let the crowd see the look on her face.
Courtyard|Put the actors on their marks|Dex|Right. He gets to the landing, she steps out, and the picture cuts to black. If that clapping’s the audience, why does it stop on the very next footstep?|ask;The man wears the hard shoe and the landlady wears the slipper. Which sound means she’s caught him?;Two spoons;A boot heel;A soft shuffle;2;Listen for the one person in the house who was ready for bed.
Row houses|Repeat the projectionist’s lamp cues|Mira|Those flashes mean rain. Vi made a storm by tapping her palms, one finger at a time. The old pipes carry it here. My loose board pinches one shut.|recall
Fairhaven|Decide how to end Vi’s lost comedy|Dex|The last strip is gone. We could ask the neighborhood to act out an ending, or sit with the people who saw it and record what they remember. How do we finish Vi’s film?""",
		"Stage a new ending", "Record the witnesses",
		"Kit’s building a staircase. Pip gets to be the goat. There was a brief but spirited audition.",
		"Three witnesses booked. One swears the goat was innocent. The other two asked to see a lawyer."],

	["transcript", "Rain by Hand", "Dex", """Quad~Lake|Hear the cast’s new ending~Isolate the oldest witness’s voice|Pip~Ida|Hear my hooves? I go back down to fetch the landlady’s umbrella. She lets me stay and throws the man out in the rain.~I saw it on an outdoor screen when I was tiny. The goat took his umbrella back downstairs. That was the first time I heard a whole audience laugh together.|tune
Lyric~Stacks|Fit the new ending to Vi’s timing marks~Lay the witnesses’ sketches over the still|Mira~Lena|The umbrella opens on exactly the frame where Vi wrote ‘start the rain.’ Our goat’s got better instincts than half the actors here.~Three different staircases, three different goats. Same umbrella. And right under the handle, the initials V.P. on the edge of the print.|print
Bandstand|Read the screening credits|Bea|They credit the man, the goat, the umbrella company and the fellow who rented them a staircase. I can’t find Vi anywhere.
Green|Ask who kept the crew list|Wren|Vi planted a rose for everyone who worked in the pit. Those brass tags have their names on one side and their jobs on the other. Here, take a rubbing.
Council|Look up the last name on the rubbing|Dex|D. Pike, rain assistant. My granddad. He’d drum one finger on the window when it was time to come in for tea. I thought he was being polite.
Water tower|Patch the booth through to the square|Sol|Now the projectionist can cue the effects crew from across the Green. Take a breath before you start. A little weather goes a long way.|trace
Record shop|Rehearse the storm under the cue lights|Dex|I started with one finger. Mira came in, then Pip, then everyone in the shop. We kept going till somebody opened the door to see if it was raining.|recall
Depot|Choose a home for the finished reel|Dex|The library wants to lend prints and teach the effects for free. The Lyric offers $150 for a live run with the crew credited every night. I’ll endorse you if you take the library job. Which booking?""",
		"Teach at the library", "Book the Lyric • $150",
		"You’ve got my endorsement. The kids made a storm in the reading room. The librarian made thunder with a dictionary.",
		"The Lyric paid your $150. When Vi’s name went up we finally caught the sound of real applause."],

	# Anwar • the return circuit and a page of things that worked
	["clock", "The Thirteenth Lamp", "Anwar", """Signal box|Check Anwar’s list of faults|Anwar|I’ve tested twelve indicator lamps on a board with twelve sockets. My meter says thirteen are burning. My daughter says I should put the extra one in the book under miracles.
Crossing|Repeat the lamp test in order|Otis|All twelve go out on cue. Look across the tracks when you press the last button. See the little amber square in the depot window?|recall
Depot|Trace the spare wire on the test board|Anwar|That’s a return line from a passenger display. Someone ran it out through the parcels hatch. Whoever did it had to stand on a very wobbly stool.|trace
Union|Look behind the old departures board|Lena|There was a second board for the families of railway staff. A light beside a name meant that person had finished work. It saved a long wait in the cold.
Council|Find the work order for the family board|Nia|They scrapped it when the names became a way of checking who came off shift early. Someone paid to save one little bulb. The receipt has a leaf pressed into it.
Green|Identify the tree on the receipt|Wren|A bandstand lime. Look, you can still see a pinhole in the stem. The railway kids pinned leaves to their coats on concert nights to get in free.
Bandstand|Align the concert photo with the wiring plan|Bea|The amber square is right there under the conductor’s elbow. My notes say ‘Wait for the light.’ Everyone assumed it meant the workers had clocked out.|print
Lyric|Choose where to look for the return line|Anwar|My girl plays here on Fridays. I’ve missed every opening so far. That lamp’s still drawing power. Shall we follow the cable or find a kid who played under it?""",
		"Follow the old cable", "Find a former performer",
		"The cable runs east under the boulevard. I’ve marked the first junction on the back of my fault sheet.",
		"Mira found an old school photo. The smallest player is holding a triangle big enough to stand in."],

	["tool", "The Occupied Chair", "Anwar", """Neon Mile~East Ridge|Reconnect the survey leads~Match the school photo to the roll|Gus~Mira|That return line ends at a folding chair factory. Yes, I checked twice. Apparently they once made a seat that could answer the phone.~The little one with the triangle is my old teacher. She remembers the factory making a special chair for the concerts. Her dad had to test it.|trace~print
East Ridge~Neon Mile|Find the factory’s demonstration chair~Recover the teacher’s interview|Bo~Dex|Sit. Hear that? A little click when the seat goes down. It closes a switch that used to light a lamp on the stage.~‘Dad sat down first to show us how it worked. His seat went down and the light came on. My sister was still tuning up.’ That laugh at the end’s mine.
Northfield|Confirm what a lit lamp actually proves|Anwar|Right. I’ve been reading it backwards. The concert waited for somebody to sit down. A worker could clock out on time and still miss the first act.|ask;A worker signs out at six and reaches the special chair at six twenty. When does its switch close?;At six;At six ten;At six twenty;2;The switch is under the seat, a long way from the time clock.
Lake|Ask why the chair left the theater|Ida|They brought it here for summer concerts. When the rain came, we carried it into a coach shelter and bolted it down to stop it blowing into the lake.
Stacks|Compare the shelter inventories|Lena|There’s our seat. They moved the whole shelter to the university, bolts and all. A student took a rubbing of the maker’s plate before they painted it.
Quad|Test the switch beneath the seat|Anwar|Somebody’s left a stack of timetables on it. Lift them. Look at that. Otis says the depot lamp just went dark for the first time in years.|recall
Westbrook|Talk to the coach passengers|Nia|People depend on that chair. It’s the only one with arms at the stop. If you take it back for the show, I want a proper replacement here before it goes.
Old Town|Decide what to do with the chair|Anwar|Bo can build another one. We can leave this one at the shelter and copy its switch, or put a new seat here and take the original home. Where should the old one stay?""",
		"Keep it at the shelter", "Restore it for the show",
		"The old chair stayed put. Bo’s making a copy of the switch for rehearsal. I’m keeping my timetables in a drawer.",
		"New shelter chair fitted, arms and all. The old one’s coming back to the stage with its number still on it."],

	["track", "Save Me a Seat", "Anwar", """Union~Crossing|Test Bo’s copy on the bench~Read the chair’s hidden inscription|Bo~Otis|The copy lights up beautifully. I stamped a line on the underside like the one on the old chair. ‘For the one who waits.’~Never saw this before we turned the chair over. ‘For the one who waits.’ My dad sanded that seat every spring and never told me there was writing on it.
Depot~Signal box|Patch the new switch into the rehearsal board~Reconnect the old chair to the rehearsal board|Anwar|There’s a second contact. Sit down and you light the stage lamp. Stand up and a bell rings over at the depot. Why would anyone need to know when you left?|trace
Bakery|Ask about the bell at closing time|Pip|My gran called it the encore bell. When she heard it, she put the kettle back on. The late shift would come pouring through here with their coats half buttoned.
Bell Street|Find the late shift in the cast photograph|Ruth|Line up the two pictures. Same children on stage, different people in the seats. Look at the girl in the front row. Her plaits have come undone in the second one.|print
Print works|Compare the times on the two programs|Pearl|First curtain at seven. Second at nine. Same performers, same bill. Nobody ever printed the second one unless the depot rang back.
Old Town|Work out who the encore was for|Anwar|The late shift got its own show. All this time I was trying to get to the front row by seven. I never once asked my girl if she’d play again.|ask;The depot crew clocks out at eight. Which curtain could they make?;The second;The first;Neither;0;The same children performed again at nine.
Exchange|Hear the answer on the depot receiver|Anwar|She says yes, provided I do the announcements. Apparently I have to introduce her as ‘the world’s most patient daughter.’ I’ve written it down word for word.|tune
Crossing~Depot|Choose how to put on the late show|Anwar|The families will run a free encore if you volunteer to call the cues. I’ll endorse you for that. Or the railway will pay you $150 to put it on the staff calendar. Who runs the show?""",
		"Call cues for the families", "Join the rail crew • $150",
		"I’m backing you. My daughter added a line to my book of things that worked. ‘Dad, on the second try.’",
		"The railway paid your $150. My girl put my name on the program. First time I’ve seen it anywhere except a repair slip."]
]
