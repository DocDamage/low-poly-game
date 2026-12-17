extends RefCounted
## The mission list. Each job: id, title, pay, kind, steps. Each step: text, event, filter, place to point at.

const JOBS := {
	"quarry": [
		["haul", "Feed the hopper", 620, "Delivery", [["Get into a haul truck in the pit", "boarded", {"asset": "haul_truck_240t"}, "truck"], ["Fill it under the digger: scoop with Space, empty with C", "loaded", {}, "digger"], ["Tip the ore into the crusher hopper (hold R)", "ore", {}, [-258, -430, 0]]]],
		["road", "Concrete for Bell Street", 540, "Delivery", [["Take an empty dumper or flatbed to a silo chute and fill it", "truck_loaded", {}, [34, -445, 0]], ["Weigh in, and the load goes to New Avalon", "road_delivery", {}, [-110, -322, 0]]]],
		["sort", "Iron for the tram works", 380, "Processing", [["Set the sorter to Iron rich", "recipe", {"name": "Iron rich"}, [-82, -442, 0]], ["Load iron into a wagon at the freight office", "freight_loaded", {"goods": "iron"}, [190, -540, 0]], ["Send the train round", "freight_delivered", {}, [190, -540, 0]]]],
		["blast", "Open face four", 700, "Operations", [["Sign out charges at the explosives store", "charges", {}, [570, 494, 4]], ["Fire the pattern on the pit floor", "blasted", {}, [205, 66, -150]]]],
		["lost", "Two overdue below", 900, "Rescue", [["Find the surveyor in the old timber level", "rescued", {"who": "surveyor"}, [-120, 405, -90]], ["Ride the cage to the deep level and find the miner", "rescued", {"who": "miner_lost"}, [220, 465, -150]]]],
		["tram", "Run the mine train", 300, "Operations", [["Drive the mine train one full lap", "tram_run", {}, "tram"]]],
		["climb", "Check the bolts on the west face", 420, "Climbing", [["Climb the roped route up the pit wall", "climbed", {}, "climb"], ["Rope down again from the top bench", "descended", {}, "rappel"]]],
		["dive", "The 1974 digger", 480, "Diving", [["Hire a tank at the flooded quarry and dive to the sunken excavator", "reached", {"spot": "wreck"}, [-520, 190, -50]]]],
		["repair", "Seventeen happy cylinders", 350, "Maintenance", [["Fix the haul truck outside the garage", "repaired", {"what": "truck"}, "repair"], ["Use a workshop bench", "bench", {}, "bench"]]]],
	"dam": [
		["sync", "Morning toast", 560, "Operations", [["Bring unit 5 or 6 up to 150 rpm and close its breaker in the control room", "synced", {}, "gates"]]],
		["patrol", "Walk the galleries", 420, "Maintenance", [["Take a lift from the crest to level 1", "lift", {"stop": "Level 1"}, "lift"], ["Read three instruments in the galleries", "reading", {}, "reading"], ["Two more readings", "reading", {}, "reading"], ["One more reading", "reading", {}, "reading"]]],
		["outage", "Lights out in Harbor Ward", 820, "Emergency", [["The line has tripped. Reset the breakers at the switchyard", "restored", {}, "restore"]]],
		["leak", "Wet feet on level three", 600, "Emergency", [["Find the burst pipe and clamp it", "patched", {}, "leak"], ["Start a drainage pump in the powerhouse", "pump_turned", {}, "pump"]]],
		["hikers", "Two hikers overdue", 980, "Rescue", [["Take the rescue helicopter from the east plateau", "boarded", {"asset": "rescue_helicopter"}, [330, -100, 180]], ["Hover low over the hikers until they are aboard", "winched", {}, "hikers"], ["Bring them back to the helipad", "landed", {}, [330, -100, 180]]]],
		["rotor", "A very heavy top", 750, "Crane work", [["Operate the main hall crane and grip the rotor in the erection bay", "crane_grip", {"what": "rotor"}, [-101, -103, 15]], ["Set it inside the yellow ring", "crane_set", {"what": "rotor"}, [-15, -92, 15]]]],
		["inspect", "Eyes under water", 520, "Diving", [["Hire diving gear at the marina and inspect an intake tower", "reached", {"spot": "intake"}, "intake"]]],
		["bell", "The bell at St Alder", 640, "Exploration", [["Dive to the drowned church", "reached", {"spot": "church"}, [-460, 744, 128]], ["Collect three village records", "record", {}, [-480, 700, 128]], ["Two to go", "record", {}, [-480, 700, 128]], ["Last one", "record", {}, [-480, 700, 128]]]],
		["lab", "Level thirteen", 1300, "Exploration", [["Find a keycard", "found", {"group": "keycard"}, [-188, -222, 15]], ["Open the door behind the switchyard", "lab_open", {}, "labdoor"], ["Switch on whatever is at the end", "core", {}, "core"]]],
		["climb", "Titan by hand", 700, "Climbing", [["Climb the iron rungs up the face of the dam", "climbed", {}, "climb"], ["Rope back down from the crest", "descended", {}, "rappel"]]]]}
