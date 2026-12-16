extends RefCounted
## A saved activity contains only its ID. No physical state from a stunt or a
## half-played cabinet is ever applied to the street avatar after a load.
const SITES={
	"plane":["Runway Nine","Regional airport","Pilot a prop plane through the gates above Avalon.",110],
	"dive":["Open Sky","Regional airport","Jump, deploy the canopy and flare over the landing target.",95],
	"ski":["Harbor Blast","Jetty","Ride the buoy course and throw tricks off the wake.",85],
	"bungee":["Quay Drop","Jump tower","Time poses and somersaults on the rebound.",65],
	"parkour":["Ironworks Roof Run","Roof course","Sprint, vault rails and climb over rooftop ledges.",80],
	"climb":["East Ridge Ascent","Climbing wall","Read the holds, manage your grip and reach the summit.",75],
	"arcade":["Afterglow Arcade","High Street arcade","Eight original cabinets. Each keeps its own high score.",25]
}
const GAMES={
	"flux":preload("res://scripts/arcade/flux.gd"),
	"maze":preload("res://scripts/arcade/maze.gd"),
	"crossing":preload("res://scripts/arcade/crossing.gd"),
	"tiles":preload("res://scripts/arcade/tiles.gd"),
	"swarm":preload("res://scripts/arcade/swarm.gd"),
	"ascent":preload("res://scripts/arcade/ascent.gd"),
	"prism":preload("res://scripts/arcade/prism.gd"),
	"sprint":preload("res://scripts/arcade/sprint.gd")
}
const AIR=preload("res://scripts/leisure/aviation.gd")
const WATER=preload("res://scripts/leisure/watersports.gd")
const HEIGHTS=preload("res://scripts/leisure/vertical.gd")
const RENTALS={"fly":"Free flight","cruise":"Jet ski","launch":"Powerboat"}
const SPORTS={"plane":AIR,"dive":AIR,"ski":WATER,"bungee":WATER,"parkour":HEIGHTS,"climb":HEIGHTS}

static func title(id:String) -> String:
	if RENTALS.has(id):return RENTALS[id]
	return GAMES[id].TITLE if GAMES.has(id) else SITES[id][0]
