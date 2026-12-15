class_name HelpOverlay
extends PanelContainer
## Small controls help shown in the corner of the 3D view (F1 toggles).

const TEXT := """[b]Place[/b]  drag an asset from the drawer into the view
  R / Shift+R rotate · Ctrl+wheel rotate (stamp) · release over a panel or Esc = cancel
  Buildings next to a road turn their front to it (toggle in the row below the toolbar)
  Double-click an asset (or B) = Stamp tool: click to place copies, right-click/Esc stops
[b]Road[/b]  N (or the Road button): drag = road along your path · drag back = shorten
  Shift+drag area · Ctrl+drag erase · kit, bends (wide curves) and decorate in the row below
[b]District[/b]  J fills street frontage. Drag inside a block or along the road.
[b]Avenue[/b]  Drag a curve. Shift draws straight. Drag a handle to edit, Ctrl-click to delete.
[b]Land[/b]  Paint ground, trace a river, plant a forest or generate islands and continents.
[b]City[/b]  Play runs traffic. City manages budgets. Camera offers tours, driving and weather.
[b]Assets[/b]  Filters opens visual search, collections, hotbar slots and reusable prefabs.
[b]Scatter[/b]  P: drag = paint the drawer selection (Ctrl+click picks several) · Ctrl+drag erase · Ctrl+wheel size
[b]Line[/b]  L: drag = fence, wall or hedge along the path (a small post picked with it goes at bends) · Shift straight
[b]Sculpt[/b]  U: hold = raise the ground · Ctrl lowers · Shift smooths · Ctrl+wheel size · mode and strength in the row under the toolbar
[b]Water[/b]  K: drag = paint a lake (flat) or a river (follows the ground) · Ctrl+drag dries up · Ctrl+wheel size · wind, colours, rain: Water in the panel
[b]Select[/b]  click · Ctrl/Shift+click add · drag empty ground = box select
[b]Edit[/b]  drag selected = move (snapped) · R rotate · PgUp/PgDn height
  Arrows nudge · Ctrl+D duplicate · Del delete · Ctrl+Z / Ctrl+Y undo/redo
[b]Camera[/b]  right-drag orbit · middle-drag or Shift+right-drag pan · wheel zoom
  Alt+left-drag orbit (touchpad) · W A S D pan · Q / E turn 45° · F focus · Home reset
  1 isometric · 2 top-down · 3 perspective
[b]Grid[/b]  G snap · H grid lines · [ ] spacing · T ground/surface · Tab drawer
[b]File[/b]  Ctrl+N new · Ctrl+O open · Ctrl+S save · Ctrl+Shift+S save as"""


func _ready() -> void:
	add_theme_stylebox_override("panel", UITheme.box(Color(0.07, 0.08, 0.1, 0.86), UITheme.BORDER, 6, 10))
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var v := VBoxContainer.new()
	add_child(v)
	var rt := RichTextLabel.new()
	rt.bbcode_enabled = true
	rt.text = TEXT
	rt.fit_content = true
	rt.scroll_active = false
	rt.custom_minimum_size = Vector2(560, 0)
	rt.add_theme_font_size_override("normal_font_size", 13)
	rt.add_theme_font_size_override("bold_font_size", 13)
	rt.add_theme_stylebox_override("normal", StyleBoxEmpty.new())
	rt.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_child(rt)
	var l := Label.new()
	l.text = "F1 hides help   •   F11 focus mode   •   M map   •   View › Tool shortcuts"
	l.add_theme_color_override("font_color", UITheme.TEXT_DIM)
	l.add_theme_font_size_override("font_size", 11)
	v.add_child(l)
