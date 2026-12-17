extends RefCounted
## Authored interactions at existing destinations. Textual reviews are explicitly
## labeled; evidence from a live activity is recorded separately from a review.
const SCENES = {
	"M06_O01":["Wharf","Sal","This dock has had enough accidents. Four loads safely in the stack, or get Eddie his fish. Then we talk. If the foreman starts screaming, that's normal.",["Open crane or Jobs"],-1,["SAFE_LOAD"]],
	"M06_O02":["Pier","Ivo","The claim says the rail was repaired last Tuesday. Look at the public pier: the older waterline on the comparison sheet crosses the supposedly new section. Which detail needs investigation?",["The continuous old waterline","The boat's paint","The inspector's lunch"],0,["REPAIR_COMPARISON"]],
	"M06_O03":["Eddie’s","Eddie","Supplier slip: lot 07. Repair invoice: lot 07. Both paid for the same timber twice. That doesn't make every worker a thief.",["Keep the duplicate supplier record"],0,["PROOF_PHYSICAL_1"]],
	"X03_O01":["Billa Billa","Cal","Billa keeps three shore logs: outer reef, sheltered inlet, beach gauge. All certified. The numbers should agree with the municipal records. If they don’t, I’ll buy you the least overpriced drink in this damn resort.",["Review all three certified readings"],0,["SHORE_REVIEW"]],
	"X03_O02":["Tern Point","Wren","From this public viewing area, note the tidal reach. Don't approach nesting birds. The field trip offers optional wildlife observation.",["Log the coastline observation"],0,["COAST_OBSERVATION"]],
	"X03_O03":["Lake","Cal","Billa's gauge reads 07:12. The municipal sheet says 06:12 for the same mark. Difference?",["One hour","Twelve hours","No difference"],0,["INDEPENDENT_TIDE"]],
	"M07_O01":["Council","Nia","Holt's signed audit authorizes the repair record. Choose your source before you file; you're not locked into your original affiliation.",["File the signed audit"],0,["ROUTE_PROCUREMENT"]],
	"M07_O02":["Exchange","Ada","The worker has given us permission to verify the account. Naming them in public needs separate permission. They are willing to sign or stay anonymous.",["Use private verification","Request approved attribution"],-1,["WORKER_CONSENT"]],
	"M07_O03":["Council","Nia","The owner numbers differ, but both documents carry the identical lot 07 signature. Which supports an independent investigation?",["The duplicate lot signature","A hunch about the mayor","The worker's home address"],0,["PROCUREMENT","R2"]],
	"X04_O01":["Wharf","Sal","We have two dispatch receipts for lot 07. Complete a real paid delivery shift, then we'll keep the wage receipt and compare the duplicate documents.",["Open Jobs"],-1,["DELIVERY_RECEIPTS"]],
	"X04_O02":["Eddie’s","Eddie","They keep calling it an accounting error. Funny how their errors always come out of somebody else's paycheck. Recommend paying the workers directly or restoring the crew fund. Either way, your wages are yours.",["Recommend worker reimbursement","Recommend crew aid fund"],-1,["CREW_REMEDY"]],
	"X04_O03":["Motor Row","Gus","The service slip ends in 309 — same code on the duplicate dispatch record. Iris left an invitation through the historian; she doesn't want her address published.",["Keep the source invitation private"],0,["REPEATED_DELIVERY","EXTRA_PROCUREMENT_SOURCE"]],
	"M08_O01":["Green","Lena","The wet postbag is part of Dead Letters. Open the actual postbag by the bandstand, or revisit your recovered record in Expeditions.",["Open Expeditions"],-1,["POSTBAG"]],
	"M08_O02":["Wintergreen Shore","Nell","The recovered brass postmark has two drops and a bell. Dive through Dead Letters if you wish, or review the authorized shore survey here. A reviewed copy is not a recovered artifact.",["Review certified shore copy","Use my recovered postmark"],-1,["POSTMARK_REVIEW"]],
	"M08_O03":["Pier","Ivo","The two drops and bell on the postmark comparison also mark the pier survey boundary. Which symbol agrees?",["Two drops and a bell","A crown","An anchor alone"],0,["POSTMARK","POSTMARK_PROVENANCE"]],
	"M09_O01":["Regent Grand Hotel","Lena","Iris sent this authorized statement for a public handoff, not a guest-register search. Room 309 was a duplicate client account. Her actual location stays confidential.",["Accept the authorized statement"],0,["ROOM309"]],
	"M09_O02":["Neon Mile","Dex","Her check-in came through on a second line. Three words: I am safe. She made me swear I wouldn’t repeat the rest. We’re investigators, not bloody paparazzi.",["Confirm the check-in message"],0,["SOURCE_CHECKIN"]],
	"M09_O03":["Stacks","Lena","Iris permits an anonymous record or a signed statement with her explicit approval. Both preserve the map. Neither reveals the safe location.",["Seal the source identity","Request approved signed disclosure"],-1,["SOURCE_CONTACT","SOURCE_MAP"]],
	"M10_O01":["Eddie’s","Eddie","Read the authorized transcript. My grandmother and an investigator bought the pier for a dollar. One. The bank’s charging me eighteen bucks to obtain a copy of my own damn history.",["Review the authorized deed transcript"],0,["DEED_TRANSCRIPT"]],
	"M10_O02":["Quad","Ida","The technician held the deed under UV. Something surfaced under the scratched ink: Until the last train carries its last passenger. Somebody spent a fortune making those words disappear. Which line was removed?",["Until the last train carries its last passenger","Paid in full","No further conditions"],0,["TRUST_CLAUSE"]],
	"M10_O03":["Stacks","Lena","The signature and erased clause agree with the records. Eddie deserves a say in what becomes public. We can seal his copy or release a permitted redacted transcription.",["Keep the copy sealed","Release the approved redacted transcript"],-1,["PROOF_DEED"]]
}
const STREET = ["Wharf","Sal","Complete a paid fisheries delivery through Jobs. A genuine receipt and freight arrival are required; an offer alone counts for nothing.",["Open Jobs"],-1,["ROUTE_PROCUREMENT"]]
const INDEPENDENT = ["Exchange","Ada","Public repair filings put lot 07 on two owner accounts. The names of the workers aren't part of the public filing.",["Keep the public record copy"],0,["ROUTE_PROCUREMENT"]]

static func row(id: String, route: String) -> Array:
	if id=="M07_O01":
		if route=="street":return STREET
		if route=="independent":return INDEPENDENT
	return SCENES.get(id,[])
