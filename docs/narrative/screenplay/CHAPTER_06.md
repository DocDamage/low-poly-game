# Chapter 6 — YESTERDAY'S CITY: Screenplay

P means customized protagonist. Use full stage directions and route conditions; do not record bracketed directions. Additional objective lines use stable IDs below each scene. Human performance only.

## M26 — Number Seven (30m)
**EXT. UNION — 1928.** Otis's historical counterpart and Bo's period crew are at the station, confused by the player's clothing and badge. Ruth is alive in the original moment. Victor Vale Sr. is a modern engineer arrived before P, holding a failing isolation route. His role fits the earlier historical bond entry.

OTIS (1928): You're the relief? Seven's held an hour.
P: Nobody crosses that bridge.
VICTOR SR.: You're the investigator. You found my note.
P: I don't remember it.
VICTOR SR.: Then write this down. My son needs to know I didn't choose to stay.

**Play:** operate station dispatch, verify two coaches/mail van/sixty passengers, help move people to platform. Ask passenger permission to collect names. No time-limit on player accessibility.
**State:** PASSENGER_ROSTER, VALE_SR_SEEN. No rescue finished yet.

**Gameplay cues — play only when objective starts:**
- `M26_O01_L001` **Victor Sr.:** The route is closed for a reason. Don't change that.
- `M26_O02_L001` **Otis:** Let them wait inside the safe markers.
- `M26_O03_L001` **P:** We keep the people before the paperwork.

## X11 — Four Seats on Number Seven (45m, after M26)
**Purpose:** create memories of specific passengers before they become a sixty-person rescue counter. New support names are fictional and require dialogue voices/wardrobe, not distinct high-poly meshes.
**INT. 1928 PLATFORM / WATERFRONT — DAY.** P meets schoolteacher Margaret Finch, cook's assistant Sam Ortiz, apprentice conductor Elsie Webb and retired carpenter Arthur Bell. They represent four small groups on the existing manifest, not four additional passenger counts.
MARGARET: My class is expecting me Monday. I need to know which Monday.
ELSIE: I only wanted to finish my first run.
ARTHUR: The house isn't finished. Nobody knows where I left the key.
SAM: The cook's saved me a chair, if she'll remember.
P: I can't promise when. I can promise we won't forget the people who were on that train.
**Play:** restore four consented manifest entries, collect a drawing of a house key from station log, deliver legitimate supplies through period market, test a safe waiting-room route. Keep all four groups present in M35 or mention their recorded arrival if actors not simultaneously streamed.
**State:** PASSENGER_STORIES, four callbacks, roster context.

**Gameplay cues — play only when objective starts:**
- `X11_O01_L001` **Margaret:** I can wait. I just need to know someone knows I'm here.
- `X11_O02_L001` **Sam:** If you see the cook, tell her I'm keeping my seat.
- `X11_O03_L001` **P:** I'll remember your names when the clock doesn't.

## M27 — A Name in Lead (35m, R6)
**INT. PRINT WORKS / SIGNAL BOX — 1928.** Pearl has one press slot. Ruth helps reconstruct the telegram.

PEARL: Morning edition's set. Evening edition has an empty column.
P: Print the warning or print the passengers?
PEARL: We haven't ink enough for both on the page. We can keep the other in a packet.
RUTH: Make the ink count.

**Play:** align typeset impressions and signal warning. Choose public warning or all sixty names; other information goes into sealed mail record, so core rescue never depends on wrong choice. The printed choice changes present-day public awareness and testimony availability. Alternate version: if Dead Letters is already resolved, its sealed packet physically connects to this moment. Put the names in the same order used by roster.
**State:** PRINT_CHOICE warning/names, archival consequence. Pearl case.

**Gameplay cues — play only when objective starts:**
- `M27_O01_L001` **Pearl:** The warning's correct. The names are correct. Choose the space on the page.
- `M27_O02_L001` **Ruth:** What doesn't get printed can still be preserved.
- `M27_O03_L001` **P:** We'll need both versions when we get back.

## M28 — The Kitchen Before Eddie (40m)
**EXT. 1928 MARKET / FLORIST / WATERFRONT.** Ada buys final fare for one dollar; Mae gives marsh marigolds to the cook (Nell's era counterpart). Do not imply every modern counterpart is literally immortal; period names may be ancestral counterparts, named on-screen as such if needed.

ADA (1928): I will pay a dollar for the last seat. Use it for whoever has the farthest to go.
COOK: I just want to stop being moved along whenever the tide comes in.
P: Then the pier needs to belong to something harder to evict than one person.
RUTH: You've been talking like that since the first time I met you.

**Play:** carry supplies and flowers, settle market order, trace survey stone; build legal trust through deed signature using original sign puzzle. Give kitchen practical operating supplies; not a forced period job grind.
**State:** ORIGINAL_TRUST_SIGNED, ADA_FARE, market future anchors. Present Eddie inherits promise.

**Gameplay cues — play only when objective starts:**
- `M28_O01_L001` **Cook:** I can make a home for a table if I can keep the door.
- `M28_O02_L001` **Ada:** One dollar. A small price for a long obligation.
- `M28_O03_L001` **P:** It belongs to the people who have to live here.

## M29 — Exposure Seven (35m)
**INT. BELL DARKROOM / EXT. PIER — 1928.** Ruth positions camera; P recalls the image from opening. June's undelivered letter is there.

RUTH: You said you needed proof that you were here.
P: Did I tell you why?
RUTH: You said the city might forget you. The paper wouldn't.
P: June keeps the kettle on.
RUTH (pause): She still does?
P: Every morning.
RUTH: Tell her I took the long way home.

**Play:** load glass plate, wait safely for tide line at seventh nail (wait/assist available), match existing photograph composition, press release. Ivo carries print toward Frankie via existing temporal handoff. Choose add written message to June or preserve plate only: both maintain identity anchor, relationship differs.
**State:** PHOTO_CREATED, RUTH_ANCHOR, June/Ruth trust.

**Gameplay cues — play only when objective starts:**
- `M29_O01_L001` **Ruth:** Keep your hand steady. It's a photograph, not a confession.
- `M29_O02_L001` **P:** I know this picture. Now I know why I'm in it.
- `M29_O03_L001` **Ruth:** Tell her I didn't forget the address.

## X12 — Letters for Tomorrow (45m, after M29)
**Purpose:** explain Dead Letters without cannibalizing its optional resolution.
**INT. 1928 PRINT WORKS / MAIL VAN — DUSK.** Pearl and Ruth place future housing promises in sealed envelopes. The names are the passengers' consented records, with beneficiary addresses independently anchored to future lots. Read selected example letters without exposing private cases.
PEARL: Some of the houses on these addresses haven't been built.
P: The promises can arrive early. The houses will have to catch up.
RUTH: Write one copy for the family, one for the archive. If either disappears, the other still has a chance.
**Play:** use existing print alignment and sealed packet props, route by ferry/terminal in period corridor, preserve record or publish a non-sensitive statement (not replacing existing Dead Letters public/private final choice). If optional investigation completed, recognize the exact postbag and explain its physical survival. Present-day Wooster Square outcome remains where originally resolved, not teleported into an era lacking map support.
**State:** LETTER_ORIGIN, PUBLIC_SUMMARY_OR_PRIVATE_COPY; proof bonus only.

**Gameplay cues — play only when objective starts:**
- `X12_O01_L001` **Pearl:** One copy for the door. One for the future.
- `X12_O02_L001` **Ruth:** Keep the names sealed unless they asked otherwise.
- `X12_O03_L001` **P:** The promises survive even when the names stay private.

## M30 — The Broken Bridge (40m)
**INT. UNION / PLATFORM 7 — 1928.** Rescue route is prepared but not yet stable. The flood outside is not caused deliberately by the player. Ward's modern interference sends a second pulse through the anchor. The original warning comes through in P's voice, but P cannot yet place the recording.

VICTOR SR.: The other end is trying to open the clock circuit again.
P: If we leave it, the platform repeats.
VICTOR SR.: If you stay, you repeat with it. Get me a stable earth path in the present.
RUTH: Take the newspaper. Take your name. Leave the hero speech.

**Play:** isolate fictional lamp circuit with existing puzzle, hold historical passengers safely behind markers, run train to return transition. P returns to modern Union with both dates on newspaper. A single anchored artifact remembers. No passenger abandoned in immediate danger; the actual exit will be stabilized in Ch7.
**Exit scene:**
LENA: You were gone one second.
P: I lived enough of it to need a shower.
LENA: The newspaper's new.
P: No. It's finally complete.

**State:** HISTORY_VISITED, STABILITY_KNOWLEDGE, new print reading, full return. Ending still ahead.

**Gameplay cues — play only when objective starts:**
- `M30_O01_L001` **Victor Sr.:** Keep the lamps on. The other circuit can wait.
- `M30_O02_L001` **Ruth:** Take the paper. We'll be here when you have the route.
- `M30_O03_L001` **Lena:** It arrived wet, but the date's still legible.
