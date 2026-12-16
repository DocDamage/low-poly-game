extends SceneTree
## godot --headless --path . --script res://tests/test_arcade_a.gd
## Play full cabinet runs through the host interface. No game state overrides.

const DT := 1.0 / 30.0
const GAMES := ["flux", "swarm", "crossing", "prism"]

var errors := 0
var calls := 0
var won := false
var final_score := -1
var last_stats := ""
var hud_ok := true

func _initialize() -> void:
	_run.call_deferred()

func text(hint: String, stats: String) -> void:
	hud_ok = hud_ok and hint.length() in range(1, 61) and stats.length() in range(1, 66)
	last_stats = stats

func result(points: int, summary: String, success: bool) -> void:
	calls += 1
	won = success
	final_score = points
	hud_ok = hud_ok and not summary.is_empty() and last_stats.begins_with("%06d" % points)

func _check(ok: bool, label: String) -> void:
	print("PASS " if ok else "FAIL ", label)
	if not ok:
		errors += 1

func _run() -> void:
	for id in GAMES:
		var cabinet = load("res://scripts/arcade/%s.gd" % id).new()
		cabinet.size = Vector2(720, 480)
		root.add_child(cabinet)
		calls = 0
		cabinet.setup(self)
		var initial := last_stats
		for frame in 360:
			cabinet.step(DT, Vector2.ZERO, false, false, false)
		_check(calls == 0 and initial == last_stats, cabinet.TITLE + " waits for a player")
		await process_frame
		for clear in [true, false]:
			calls = 0
			final_score = -1
			cabinet.setup(self)
			_check(cabinet.score == 0 and initial == last_stats, cabinet.TITLE + " reset")
			for frame in 3000:
				if clear:
					_play(id, cabinet, frame)
				else:
					var move := Vector2.UP if id == "crossing" else Vector2.ZERO
					var fire: bool = cabinet.serving if id == "prism" else frame == 0
					cabinet.step(DT, move, fire, false, false)
				if calls > 0:
					break
				if frame % 90 == 0:
					await process_frame
			var stage: int
			match id:
				"crossing": stage = cabinet.run
				"prism": stage = cabinet.board
				_: stage = cabinet.wave
			var end_state: bool = calls == 1 and clear == won and (not won or (stage == 3 and final_score > 0))
			_check(end_state, cabinet.TITLE + (" campaign win" if clear else " campaign loss"))
			cabinet.step(0.125, Vector2.RIGHT, true, true, true)
			_check(calls == 1 and final_score == cabinet.score, "Final score locked at %d" % final_score)
			await process_frame
		cabinet.free()
	_check(hud_ok, "Control hints and scores fit, including the final score")
	quit(1 if errors > 0 else 0)

func _play(id: String, c, frame: int) -> void:
	match id:
		"flux":
			var sweep := Vector2.LEFT if (frame + 24) % 96 > 47 else Vector2.RIGHT
			c.step(DT, sweep, false, true, frame % 33 == 0)
		"swarm":
			c.step(DT, Vector2.from_angle(frame * 0.038), false, true, frame % 33 == 0)
		"crossing":
			_cross(c)
		"prism":
			var move := Vector2.RIGHT * clampf((c.ball.x - c.bat) / 20, -1, 1)
			c.step(DT, move, c.serving, false, c.power == c.COST)

func _cross(c) -> void:
	# Look ahead one hop and allow enough time to start the next jump.
	var dir := Vector2.UP
	if c.row == 0:
		dir = Vector2.RIGHT * signf(c.DEST[c.run - 1] - c.x)
	elif c.hop <= 0:
		var lane: int = c.row - 1
		for delay in [0.15, 0.23, 0.26]:
			var drift: float = c._speed(lane) * delay * (0.18 if c.slow > 0 else 1.0)
			if not c._safe(lane, c.x - drift):
				dir = Vector2.ZERO
	var slow: bool = c.row == 8 and c.cooldown <= 0
	c.step(DT, dir, slow, false, false)
