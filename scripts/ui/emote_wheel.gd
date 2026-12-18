class_name EmoteWheel
extends CanvasLayer
## The emote wheel (O on foot): a ring of full-body emotes from
## data/animation/player_motion.json "emotes". Click one, or press 1-9 / 0 for
## the first ten; O or Esc closes it. The pick plays on the player's body through
## PlayerMotion.emote and lasts until the player moves.
## Design: docs/player-character-combat-decisions.md (emote wheel).

const RADIUS := 330.0
const INNER := 190.0
const OUTER_COUNT := 16
const WIDE := 1.35          # the ring is an ellipse, wider than tall, so labels never overlap

var actor: Node3D
var picks: Array = []
var _mouse := Input.MOUSE_MODE_VISIBLE
var _ring: Control


## Opens the wheel over host (the walking camera) for actor (the player's body).
static func open(host: Node, actor: Node3D) -> EmoteWheel:
	if host.has_node("EmoteWheel"):
		host.get_node("EmoteWheel").close()
		return null
	var w := EmoteWheel.new()
	w.name = "EmoteWheel"
	w.actor = actor
	w.layer = 40
	host.add_child(w)
	return w


func _ready() -> void:
	picks = PlayerMotion.tuning().get("emotes", [])
	_mouse = Input.mouse_mode
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	var shade := ColorRect.new()
	shade.color = Color(0, 0, 0, 0.35)
	shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	shade.mouse_filter = Control.MOUSE_FILTER_STOP
	shade.gui_input.connect(func(e): if e is InputEventMouseButton and e.pressed: close())
	add_child(shade)
	_ring = Control.new()
	_ring.set_anchors_preset(Control.PRESET_CENTER)
	_ring.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_ring)
	var title := Label.new()
	title.text = tr("Emotes")
	title.add_theme_font_size_override("font_size", 26)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.size = Vector2(240, 36)
	title.position = Vector2(-120, -18)
	_ring.add_child(title)
	var n := picks.size()
	for i in n:
		var outer := mini(n, OUTER_COUNT)
		var ring_i := i if i < outer else i - outer
		var ring_n := outer if i < outer else n - outer
		var r := RADIUS if i < outer else INNER
		var a := TAU * float(ring_i) / float(ring_n) - PI / 2.0
		var b := Button.new()
		b.text = ("%d  " % ((i + 1) % 10) if i < 10 else "") + tr(_label(String(picks[i])))
		b.custom_minimum_size = Vector2(140, 34)
		b.size = Vector2(140, 34)
		b.position = Vector2(cos(a) * WIDE, sin(a)) * r - b.size / 2.0
		b.pressed.connect(choose.bind(i))
		_ring.add_child(b)
		if i == 0:
			b.call_deferred("grab_focus")       # a gamepad steers the ring with the d-pad, A picks


## Readable name: "Emote_Air_Guitar" -> "Air Guitar".
static func _label(clip: String) -> String:
	return clip.trim_prefix("Emote_").replace("_", " ")


## Plays pick i and closes.
func choose(i: int) -> void:
	if i >= 0 and i < picks.size() and is_instance_valid(actor):
		PlayerMotion.of(actor).emote(String(picks[i]))
	close()


func close() -> void:
	Input.mouse_mode = _mouse
	queue_free()


func _input(e: InputEvent) -> void:
	if e.is_action_pressed("ui_cancel") and not e is InputEventKey:
		close()
		get_viewport().set_input_as_handled()
		return
	if not (e is InputEventKey and e.pressed and not e.echo):
		return
	var k: int = e.keycode
	if k == KEY_O or k == KEY_ESCAPE:
		close()
	elif k >= KEY_0 and k <= KEY_9:
		choose((k - KEY_0 + 9) % 10)
	else:
		return
	get_viewport().set_input_as_handled()
