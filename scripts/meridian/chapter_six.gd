extends RefCounted
## Location-bound authored scenes, including explicitly documented review alternatives.
const SCENES = {
	"M26_O01": ["Union", "Otis", "Number Seven is held on the platform. Victor Senior's signed instruction is in the period dispatch log. It is not time to send that train anywhere.", ["Confirm Victor Senior's instruction"], 0, ["VALE_SR_SEEN"]],
	"M26_O02": ["Depot", "Otis", "The coach manifest and mail-van register are separate. The passenger total is sixty, not sixty-one with the mail car.", ["Sixty passengers", "Sixty-one passengers", "Seven passengers"], 0, ["PASSENGER_ROSTER"]],
	"M26_O03": ["Union", "Lena", "The waiting plan protects the roster. Count the groups, and keep names only on the permitted sealed copy.", ["Approve private manifest", "Approve consented roster extract"], -1, ["MANIFEST_PROTECTED"]],
	"X11_O01": ["Union", "Otis", "Margaret, Elsie, Arthur and Sam volunteered these four stories. Their entries are part of the sixty, not four more passengers.", ["Review four volunteered roster entries"], 0, ["FOUR_SEATS"]],
	"X11_O02": ["Pier", "Ivo", "The kitchen's delivery sheet records the food and the station plan marks the waiting area. The passengers already have a place to wait.", ["Review supplies and waiting route"], 0, ["PASSENGER_SUPPLY"]],
	"X11_O03": ["Print works", "Ruth", "Four lives, not four newspaper headlines. Save their volunteered stories without changing the count.", ["Preserve the four approved accounts"], 0, ["PASSENGER_STORIES"]],
	"M27_O01": ["Print works", "Pearl", "The type plate and warning telegram match the date. We can issue a warning or publish names with permission. The other record stays sealed.", ["Verify the dated packet"], 0, ["PRINT_PACKET"]],
	"M27_O02": ["Print works", "Pearl", "A warning might stop an accident; a name might stop somebody from disappearing from history. Which permitted version goes to press?", ["Print the warning", "Print the consented names"], -1, ["PRINT_CHOICE"]],
	"M27_O03": ["Old Town", "Pearl", "The alternate packet is sealed in the archive. Somebody may change the newspaper; they don't get to change this record.", ["Seal the alternate packet"], 0, ["HISTORIC_DUPLICATE"]],
	"M28_O01": ["Pier", "Ivo", "The kitchen opening sheet lists flowers and provisions. The dockside cook has everything on the authorized list. File the historical receipt.", ["Review the kitchen supplier record"], 0, ["KITCHEN_SUPPORT"]],
	"M28_O02": ["Pier", "Ruth", "The boundary runs from the pier to the old Green, and the seal carries a marsh marigold. Which sign agrees with the later deed?", ["Marsh marigold and the survey boundary", "Rose and hotel entrance", "A ship silhouette"], 0, ["TRUST_BOUNDARY"]],
	"M28_O03": ["Old Town", "Ada", "The original witness record states that the pier and kitchen belong to a one-dollar trust. Sign the reconstructed commitment to the verified boundary. No present-day deed or property is transferred.", ["Sign verified trust record"], 0, ["ORIGINAL_TRUST_SIGNED", "ADA_FARE"]],
	"M29_O01": ["Print works", "Ruth", "June wrote on the back of an envelope. The plate date is July seventh, nineteen twenty-eight. The camera won't care what name you chose, but history will.", ["Read letter and check the plate date"], 0, ["PLATE_READY"]],
	"M29_O02": ["Pier", "Ruth", "Stand at the same public railing. Your customized appearance belongs in the existing photograph comparison. Notice the rail scar and the angle of the ferry.", ["Compare the existing seven plate"], 0, ["PHOTO_CREATED"]],
	"M29_O03": ["Print works", "Ruth", "Leave June a message, or keep the plate as the record. She deserves a future that nobody can bargain away.", ["Leave June a message", "Preserve the plate without a message"], -1, ["RUTH_ANCHOR"]],
	"X12_O01": ["Old Town", "Pearl", "Prepare one sealed archive and copies for willing families. Names stay out of the public packet unless their owners say otherwise.", ["Approve sealed origin record"], 0, ["LETTER_ORIGIN"]],
	"X12_O02": ["Union", "Otis", "The original rail office accepts the period mail packet. Keep its acceptance record separate from the present-day Dead Letters investigation.", ["Confirm the period mail receipt"], 0, ["PERIOD_LETTER_RECEIPT"]],
	"X12_O03": ["Print works", "Ruth", "A public summary can prove what happened without listing everyone. Or keep the copies entirely private. Their stories belong to them.", ["Approved public summary", "Private copies only"], -1, ["LETTER_PREFERENCE"]],
	"M30_O01": ["Crossing", "Otis", "The signal repeats because the route is unstable, not because the bridge moved. Compare the archived safe passage with the repeating clock.", ["Use the documented safe platform route", "Follow the repeating pulse", "Cross the unverified bridge"], 0, ["STABILITY_KNOWLEDGE"]],
	"M30_O02": ["Union", "Lena", "We have the route and the group plan. We'll return through the verified station crossing; this visit doesn't certify a rescue that hasn't happened yet.", ["Return to present-day Union"], 0, ["HISTORY_VISITED"]],
	"M30_O03": ["Stacks", "Lena", "The printed edition and your memory agree on the warning. The alternate packet is still intact. Now we know what was changed.", ["File the corroborated historic reading"], 0, ["HISTORIC_READING"]]
}

static func row(id: String) -> Array:
	return SCENES.get(id,[])
