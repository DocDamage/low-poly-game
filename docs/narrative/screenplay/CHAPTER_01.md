# Chapter 1 — A STRANGER AT HOME: Screenplay

P means customized protagonist. Use full stage directions and route conditions; do not record bracketed directions. Additional objective lines use stable IDs below each scene. Human performance only.

## M01 — The Other Key (20m)
**EXT. FAIRHAVEN — MORNING.** Opening end; June reaches into a coat pocket and produces the second key. Frankie is leaning against his taxi.

JUNE: Coffee first. Existential crisis second. The kettle's older than you look.
P: Who rented this place?
JUNE: You did. You paid with a note the bank wouldn't touch.
FRANKIE: And before you ask, yes, that's you. No, I don't know why you're dressed like my grandfather.
P: I don't remember getting here.
FRANKIE: Then start with where you are. Fairhaven. You're outside your own front door.

**Play:** inspect the photograph, apartment/suitcase and delivery ledger at Grocer; choose whether to tell June everything or keep the photo private. Learn walking, phone, map, simple climb only if useful. At the row houses, the brass 7 triggers a fleeting overlap. No forced long tutorials.

**Exit scene:** June puts out two cups. P notices one unused.
JUNE: I have a sister who never learnt to knock.
P: Where is she?
JUNE: That's a stupidly good question.

**State:** evidence PHOTO, CASE7; trust_June via honesty, never required to complete.

**Gameplay cues — play only when objective starts:**
- `M01_O01_L001` **June:** Keep the key. You live here until you decide otherwise.
- `M01_O02_L001` **Alma:** Two deliveries, one account. That's all the book says.
- `M01_O03_L001` **June:** You don't have to tell me everything to have somewhere to sleep.

## M02 — An Honest Day (25m)
**EXT. CAB RANK / WORKPLACE — DAY.** Tess answers dispatch while Frankie introduces two means to make rent.

TESS: You want a job? Congratulations. The city has seventeen thousand things that need doing and absolutely no parking.
FRANKIE: Take a shift. Taxi, store, delivery, whatever pays.
P: What if I've already got a job and forgotten it?
TESS: Then you're management.

**Play:** choose one actual paid shift: taxi via Fairhaven Circuit, delivery/grocery, or restaurant work. Complete the existing shift; earn pay and an identical physical time punch. A customer asks to be taken to a nonexistent address. Compare punch at Union with Otis. If player already has a job, first completed shift qualifies.

OTIS: That tooth's been broken since before anyone here drew breath.
P: So my pay stub is a century old?
OTIS: Your pay's bad, not your calendar. Somebody stamped it on our punch.

**State:** CLOCK_PUNCH; legitimate_job tag; no lifestyle lock. First earned money is not gated behind success on a timed bonus.

**Gameplay cues — play only when objective starts:**
- `M02_O01_L001` **Tess:** Choose something you can finish. We can worry about a career tomorrow.
- `M02_O02_L001` **Frankie:** That's work. You turned up and somebody got what they needed.
- `M02_O03_L001` **Otis:** That missing tooth's older than the timetable.

## X01 — The First Saturday (35m, after M02)
**Purpose:** give Frankie/Tess a life outside the mystery; establish why the player's new relationships are worth protecting.
**EXT. DIZZY WORLD / HARBOR PARK — AFTERNOON.** Tess's son has a day off. Frankie long ago promised to spend time with his own family rather than every shift. The player chooses a full recreational outing (existing Dizzy World guide and 16 rides/mascots, Harbor Park casual basketball, or Kickturn spectator route if the player's accessibility needs favor one). No required victory or ride.
TESS: He knows the dispatch board better than his multiplication table.
FRANKIE: My girl used to count the taxicabs by color. Now she counts the hours I'm late.
P: What if we shut up about work for an afternoon?
FRANKIE: Absolutely revolutionary.
**Play:** pick destination, buy or earn basic concession through supplied outing budget, meet the family, try one activity or watch. A lost-and-found worker recognizes P's admission receipt from a date P cannot remember. Staff return it with consent, linking a mundane visit before opening to a payment record. On exit Frankie admits he sometimes sees the exact same ride queue twice.
**State:** FIRST_SATURDAY_RECEIPT, found-family bond, destination memory. Later M34 references chosen venue.

**Gameplay cues — play only when objective starts:**
- `X01_O01_L001` **Tess:** A day off is still a day if we don't win anything.
- `X01_O02_L001` **Worker:** I've got the date on the stub, not a name on the queue.
- `X01_O03_L001` **Frankie:** Nobody wants their good afternoon to be a recording.

## M03 — Cab Zero (25m)
**EXT. COURTYARD / CAB RANK — AFTERNOON.** This combines Tess's existing Cab Zero, Four Minutes Late and later transport case beats without removing their optional detail. Kit shows the chalk map of a missing square.

KIT: I draw the block every morning. Every morning, something goes missing.
P: Ever tried a bigger pencil?
KIT: Ever tried renting here?
TESS: There's a dispatch request for a cab stand we closed years ago.

**Play:** trace the four Fairhaven corners, repeat lamps on the post, identify overlapping night-cleaner trips. Choose public ride board or private dispatch; both save the ride. Legitimate proof comes from permission and records; no spying on uninvolved residents required. Stop a runaway cab by following its safe route and arriving first, not driving into pedestrians.

TESS: Four minutes. People lose entire breakfasts over four minutes.
P: Then let's give them five.
TESS: You're not wrong. I hate that in a friend.

**State:** RIDE_NETWORK public/private; optional original Tess case advances if conditions match, no double reward.

**Gameplay cues — play only when objective starts:**
- `M03_O01_L001` **Kit:** This square wasn't empty yesterday. I drew the door myself.
- `M03_O02_L001` **Tess:** Two short pickups and a long wait. That's my morning.
- `M03_O03_L001` **Frankie:** Four minutes late is still too late for breakfast.

## M04 — The Missing Frame (25m)
**INT. PRINT WORKS / STERLING SILVER MEMORIAL LIBRARY — LATE DAY.** Lena and Pearl examine the seventh exposure. Ruth is first a reflection, never a reliable ghost jump scare.

LENA: Seven frames on a roll of six. I checked the catalog three times.
P: Could be a fake.
PEARL: A fake would try harder to look ordinary.
LENA: The scar on the pier is in both images. We'll test it outside.

**Play:** use Ruth's postcard camera, match the pier rail and angle, compare 1928 catalog entry at Stacks or one of Fail University's library rooms. Investigate the pier/ferry. Ivo recalls the shed swept away by a storm. Photograph the contradiction.

IVO: There was a shed there once. It took my lunch with it.
P: That was in 1928?
IVO: The story was. The lunch was mine. It gets complicated.
LENA: That's not a good answer, but it's a very good lead.

**State:** PHOTO_AUTH, PIER_MATCH. Optional B-Sides photography integrates, not required.

**Gameplay cues — play only when objective starts:**
- `M04_O01_L001` **Pearl:** Count the holes, not the story someone wrote on the envelope.
- `M04_O02_L001` **Ivo:** The rail's still there. The shed and my lunch are not.
- `M04_O03_L001` **Lena:** Two objects agree. Now we can ask why.

## X02 — A Job With Your Name On It (40m, after M04)
**Purpose:** establish protagonist's fixed professional past before full memory reveal.
**INT. REGENT GRAND HOTEL / MOTOR ROW — EVENING.** Hotel staff have an unpaid travel invoice from an independent adjuster. The car mechanic recognizes the powder-blue coupe from the cinematic; P's signature appears on a repair slip, client hidden behind an account code.
GUS: You asked if a car could be in two places at once. I said not at my labor rate.
P: Did I tell you where I was staying?
GUS: Regent had your invoice. Paradise had your keys. Maybe bill your past self.
**Play:** compare legitimate travel receipt, vehicle repair order, public insurer directory in Stacks or a verified business terminal; choose foot/transit or borrowed car. Confirm professional role without identifying Ward yet. Inspect the coupe from existing opening art in temporary mechanic set; gameplay vehicle optional if runtime rig not available.
**Exit:** P writes chosen name and remembered occupation on a card.
P: Investigator. I know what I used to do. I don't know what I found.
LENA: That's enough for tonight.
**State:** INVESTIGATOR_BACKGROUND_CONFIRMED, CLIENT_CODE (not full evidence).

**Gameplay cues — play only when objective starts:**
- `X02_O01_L001` **Concierge:** The guest signed the repair slip. I can show you your own record.
- `X02_O02_L001` **Gus:** I remember the coupe because you complained about a perfectly good brake.
- `X02_O03_L001` **Lena:** Being an investigator is something you know. What you found is a different question.

## M05 — A Place at Table Seven (25m)
**INT. EDDIE'S — NIGHT.** Player eats a meal earned through shift. The woman at table seven (Ruth in a short overlap) offers a warning. Holt has a public inquiry into reconstruction fraud; Mercer offers an alternative line.

EDDIE: Table seven is waiting. Nobody's sat there all night.
RUTH: You're early. The ink isn't dry on the land yet.
P: Who are you?
RUTH: A photographer. Don't trust anyone who offers to buy your negative.
EDDIE: Great. I finally get a restaurant critic and she's dead, or something.

**Choice R1 (professional affiliation):**
HOLT: I can give you a temporary investigator's contract. Legitimate access. Actual receipts. I can't promise it'll be exciting.
MERCER (at Side B, alternate meeting): I can give you a freight job that doesn't ask your past. Information moves faster than paperwork.
P [law]: I'll work with records, not threats.
P [street]: I'll hear your people out. Don't mistake a favor for ownership.
P [independent]: I'll freelance. Both of you can call me when you have something I can verify.

**Play:** restaurant service/fishing and optional Side B visit; accept R1 (LAW/STREET/INDEPENDENT). First encounter with Meridian sign at the waterfront; someone is photographing the same rail.

**State:** ROUTE_R1; first career board; optional branch menu opens; no forced violent act.

**Gameplay cues — play only when objective starts:**
- `M05_O01_L001` **Eddie:** Perfect. A meal people can eat, and a question I can answer.
- `M05_O02_L001` **Ruth:** Keep the negative somewhere somebody else can't buy.
- `M05_O03_L001` **P:** I'll decide who I work with. Not who owns me.
