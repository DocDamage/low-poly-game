class_name UITheme
extends RefCounted
## Dark editor theme with clear hover/pressed/selected states.

const BG := Color("101b23")
const PANEL := Color("182730")
const PANEL_2 := Color("233640")
const BORDER := Color("35505d")
const TEXT := Color("e3e6ea")
const TEXT_DIM := Color("a3bbc4")
const ACCENT := Color("64dec2")
const ACCENT_2 := Color("79baff")
const OK := Color("5fd38a")
const BAD := Color("ff6a5a")


const TITLE_H := 28


## Shows a dialog at most `want` big but always fully inside the main window
## (title bar included), centred.
static func popup_fit(win: Window, want: Vector2i = Vector2i.ZERO) -> void:
	var root := win.get_tree().root
	var avail := Vector2i(root.get_visible_rect().size) - Vector2i(40, TITLE_H + 50)
	if want == Vector2i.ZERO:
		want = Vector2i(maxi(win.min_size.x, win.size.x), maxi(win.min_size.y, win.size.y))
	var s := Vector2i(mini(want.x, avail.x), mini(want.y, avail.y))
	win.min_size = Vector2i(mini(win.min_size.x, s.x), mini(win.min_size.y, s.y))
	win.max_size = avail
	win.popup_centered(s)
	win.position.y = clampi(win.position.y, TITLE_H + 8, maxi(TITLE_H + 8, int(root.get_visible_rect().size.y) - win.size.y - 8))


static func box(bg: Color, border: Color = Color.TRANSPARENT, radius: int = 4, pad: int = 6, bw: int = 1) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = bg
	s.border_color = border
	s.set_border_width_all(bw if border.a > 0 else 0)
	s.set_corner_radius_all(radius)
	s.content_margin_left = pad
	s.content_margin_right = pad
	s.content_margin_top = maxi(2, pad - 2)
	s.content_margin_bottom = maxi(2, pad - 2)
	return s


static func build() -> Theme:
	var t := Theme.new()
	t.default_font_size = 14
	t.set_color("font_color", "Label", TEXT)
	t.set_color("font_color", "Button", TEXT)
	t.set_color("font_hover_color", "Button", Color.WHITE)
	t.set_color("icon_pressed_color", "Button", BG)
	t.set_color("icon_hover_pressed_color", "Button", BG)
	t.set_color("font_pressed_color", "Button", Color.BLACK)
	t.set_color("font_hover_pressed_color", "Button", Color.BLACK)
	t.set_color("font_disabled_color", "Button", Color("666c75"))
	t.set_stylebox("normal", "Button", box(PANEL_2, BORDER))
	t.set_stylebox("hover", "Button", box(Color("353b45"), Color("56606d")))
	t.set_stylebox("pressed", "Button", box(ACCENT, ACCENT))
	t.set_stylebox("hover_pressed", "Button", box(ACCENT.lightened(0.1), ACCENT))
	t.set_stylebox("disabled", "Button", box(PANEL, BORDER))
	t.set_stylebox("focus", "Button", box(Color.TRANSPARENT, ACCENT_2))
	for cls in ["MenuButton", "OptionButton", "CheckBox", "CheckButton"]:
		t.set_color("font_color", cls, TEXT)
		t.set_color("font_hover_color", cls, Color.WHITE)
	t.set_stylebox("normal", "MenuButton", box(Color.TRANSPARENT))
	t.set_stylebox("hover", "MenuButton", box(PANEL_2, BORDER))
	t.set_stylebox("pressed", "MenuButton", box(PANEL_2, ACCENT))
	t.set_stylebox("normal", "OptionButton", box(PANEL_2, BORDER))
	t.set_stylebox("hover", "OptionButton", box(Color("353b45"), Color("56606d")))
	t.set_stylebox("pressed", "OptionButton", box(PANEL_2, ACCENT))
	t.set_stylebox("normal", "LineEdit", box(Color("101d25"), BORDER))
	t.set_stylebox("focus", "LineEdit", box(Color("101d25"), ACCENT_2))
	t.set_color("font_color", "LineEdit", TEXT)
	t.set_color("font_placeholder_color", "LineEdit", TEXT_DIM)
	t.set_stylebox("panel", "PanelContainer", box(PANEL, Color.TRANSPARENT, 0, 6))
	t.set_stylebox("panel", "Panel", box(PANEL, Color.TRANSPARENT, 0, 0))
	t.set_stylebox("panel", "PopupMenu", box(PANEL_2, BORDER, 4, 4))
	t.set_color("font_color", "PopupMenu", TEXT)
	t.set_color("font_hover_color", "PopupMenu", Color.BLACK)
	t.set_stylebox("hover", "PopupMenu", box(ACCENT, Color.TRANSPARENT, 3, 4))
	t.set_stylebox("panel", "TooltipPanel", box(Color("101215"), BORDER, 4, 8))
	t.set_color("font_color", "TooltipLabel", TEXT)
	t.set_stylebox("panel", "Window", box(PANEL, BORDER, 0, 0))
	# Embedded dialogs: the title bar is drawn in the border's top expand margin,
	# so it needs its own background (otherwise the title overlaps the toolbar).
	for st in ["embedded_border", "embedded_unfocused_border"]:
		var wb := box(Color("2a2f36") if st == "embedded_border" else Color("24282e"), BORDER, 4, 0)
		wb.expand_margin_left = 5
		wb.expand_margin_right = 5
		wb.expand_margin_bottom = 5
		wb.expand_margin_top = TITLE_H + 5
		t.set_stylebox(st, "Window", wb)
	t.set_constant("title_height", "Window", TITLE_H)
	t.set_color("title_color", "Window", TEXT)
	t.set_color("title_outline_modulate", "Window", Color.TRANSPARENT)
	t.set_stylebox("panel", "Tree", box(Color("101d25"), BORDER, 3, 4))
	t.set_color("font_color", "Tree", TEXT)
	t.set_stylebox("selected", "Tree", box(Color("4a3a1c"), ACCENT, 2, 2))
	t.set_stylebox("selected_focus", "Tree", box(Color("5a4520"), ACCENT, 2, 2))
	t.set_stylebox("panel", "ItemList", box(Color("101d25"), BORDER, 3, 4))
	t.set_stylebox("selected", "ItemList", box(Color("4a3a1c"), ACCENT, 2, 2))
	t.set_stylebox("selected_focus", "ItemList", box(Color("5a4520"), ACCENT, 2, 2))
	t.set_stylebox("hovered", "ItemList", box(Color("2d333c"), Color.TRANSPARENT, 2, 2))
	t.set_color("font_color", "ItemList", TEXT)
	t.set_color("font_selected_color", "ItemList", Color.WHITE)
	t.set_stylebox("normal", "RichTextLabel", box(Color("101d25"), BORDER, 3, 6))
	t.set_color("default_color", "RichTextLabel", TEXT)
	t.set_stylebox("background", "ProgressBar", box(Color("101d25"), BORDER, 3, 0))
	t.set_stylebox("fill", "ProgressBar", box(ACCENT_2, Color.TRANSPARENT, 3, 0))
	t.set_color("font_color", "ProgressBar", TEXT)
	t.set_stylebox("panel", "TabContainer", box(PANEL, Color.TRANSPARENT, 0, 6))
	t.set_stylebox("tab_selected", "TabContainer", box(PANEL_2, ACCENT, 3, 8))
	t.set_stylebox("tab_unselected", "TabContainer", box(PANEL, BORDER, 3, 8))
	t.set_stylebox("tab_hovered", "TabContainer", box(Color("353b45"), BORDER, 3, 8))
	t.set_constant("separation", "HBoxContainer", 6)
	t.set_constant("separation", "VBoxContainer", 6)
	t.set_constant("separation", "VSplitContainer", 8)
	t.set_constant("separation", "HSplitContainer", 8)
	t.set_stylebox("separator", "VSeparator", box(BORDER, Color.TRANSPARENT, 0, 0))
	t.set_constant("separation", "VSeparator", 10)
	return t


static func header(text: String) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_color_override("font_color", TEXT_DIM)
	l.add_theme_font_size_override("font_size", 12)
	return l


static func styled_panel(color: Color = PANEL, pad: int = 6) -> PanelContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", box(color, Color.TRANSPARENT, 0, pad))
	return p
