extends RefCounted
## Location-bound authored scenes, including explicitly documented review alternatives.
const SCENES = {
	"M36_O01": ["Council", "Nia", "Submit the categories you can defend. Separate historic records, physical and signal corroboration, procurement, and human impact. Proof requires more than a rumor.", ["Review and select evidence in the case file"], 0, ["HEARING_REVIEW"]],
	"M36_O02": ["Stacks", "Lena", "We can submit willing approved testimony or an anonymized independent comparison. No one needs to trade their safety for a hearing.", ["Use anonymized corroboration", "Use approved testimony"], -1, ["HEARING_CONSENT"]],
	"M36_O03": ["Council", "Vale", "Ward denies that the program caused the losses. The documented review may be strong or limited; don't announce a conviction before due process.", ["Record the evidence rating and response"], 0, ["EVIDENCE_RATING"]],
	"X15_O01": ["Stacks", "Lena", "Review the obligations we accepted along the way. Make sure each source has permitted their record. No witness is an asset you own.", ["Review witness permission and obligations"], 0, ["WITNESS_REVIEW"]],
	"X15_O02": ["Wharf", "Sal", "Mercer's agreement can remain, you can leave it and lose its leverage, or you can choose independent oversight. The original record remains on file.", ["Keep existing Mercer agreement", "Exit agreement", "Choose independent oversight"], -1, ["ALLIANCE_REVIEW"]],
	"X15_O03": ["Council", "Nia", "Reviewable categories and witness consent determine what can be ratified. Your route choices don't decide whether a document is true.", ["Recalculate the evidence review"], 0, ["WITNESS_REVIEW_COMPLETE"]],
	"M37_O01": ["Green", "Nia", "The commons, accountable development, public administration, freight influence and emergency trusteeship are separate proposals. Every one preserves the common safety obligations.", ["Review eligibility and proposals"], 0, ["CIVIC_PLANS"]],
	"M37_O02": ["Council", "Nia", "A provisional decision is not a blank cheque. Choose an eligible plan or emergency trusteeship. We won't ratify anything until the passengers and the station are safe.", ["Choose civic proposal in Story"], 0, ["PROVISIONAL_GOVERNANCE"]],
	"M37_O03": ["Council", "Nia", "The notice is provisional. No lot changes, no ownership grants, no unlimited funds. We still have to shut off the private system.", ["Confirm provisional notice"], 0, ["PROVISIONAL_NOTICE"]],
	"M38_O01": ["Council", "Nia", "The program needs a witnessed closure, not another secret operator. Choose a route to the existing Relay. All routes leave the passenger corridor protected.", ["File witnessed independent isolation plan"], 0, ["CLOSURE_PERMISSION"]],
	"M38_O02": ["Relay", "Lena", "The fictional diagram marks the private Meridian relay separately from the station lamp. Isolate the private branch and preserve the illuminated public passage.", ["Isolate private branch, preserve public lamp", "Switch off every route", "Leave the private branch connected"], 0, ["MERIDIAN_OFF", "STABILITY"]],
	"M38_O03": ["Union", "Lena", "Choose public referral of permitted evidence, a documented independent oversight review, or retain the duplicate leverage under your alliance. Nobody keeps unilateral control of that machine.", ["Refer reviewable evidence", "Independent oversight", "Retain permitted duplicate leverage"], -1, ["WARD_DISPOSITION"]],
	"X16_O01": ["Union", "Otis", "The sixty confirmations still agree with the original manifest. The four volunteered stories are on the same roster. Count them once.", ["Verify the arrival reports"], 0, ["PASSENGER_CLOSURE"]],
	"X16_O02": ["Council", "Vale", "My father is safe. I can't undo every decision I made. You don't have to forgive me to recognize the truth.", ["Accept reconciliation", "Keep a professional distance"], -1, ["VALE_RECONCILIATION"]],
	"X16_O03": ["Westbrook", "Nia", "The ordinary service reports are back. The city doesn't need a new temporal crisis. Keep private arrival reports sealed and file the public totals.", ["File ordinary status and closure report"], 0, ["ALL_CLEAR"]],
	"M39_O01": ["Eddie’s", "Eddie", "The kitchen is open. I have an extra plate, and for once the receipt only has one date. You can share the meal or make a quiet farewell.", ["Attend the shared meal", "Make a quiet farewell"], -1, ["RELATIONSHIP_CLOSURE"]],
	"M39_O02": ["Pier", "Ruth", "You can keep the photo or leave a duplicate with June. The evidence survives either way. Some things can be memories without being a case file.", ["Keep the photograph", "Leave an approved duplicate"], -1, ["PHOTO_KEEPSAKE"]],
	"M39_O03": ["Union", "Otis", "Two short calls and one long. The last gate is open. No one is chasing another missing hour.", ["Proceed to final station decision"], 0, ["FINAL_GATE"]],
	"M40_O01": ["Union", "Lena", "Verify the sixty, the private shutdown, and the eligible civic plan. A bridge requires the four original historical anchors and willing relationships. No hidden vote today.", ["Review final transaction eligibility"], 0, ["FINAL_READY"]],
	"M40_O02": ["Union", "Lena", "Choose your home and reconfirm the civic decision. The plan and residence must commit together. There is no going back to replace what happened.", ["Choose residence and ratify plan"], 0, ["PERSONAL_DECISION"]],
	"M40_O03": ["Union", "June", "Whatever you choose, there's a place at the table. The city has tomorrow now. And this time, so do you.", ["Finish the epilogue"], 0, ["ENDING_COMPLETE"]]
}

static func row(id: String) -> Array:
	return SCENES.get(id,[])
