extends RefCounted
# Original single-stroke pictograms for the Avalon OS launcher.
const ICONS={
	"Contractors":"M3 16V12A9 9 0 0 1 21 12V16M2 16H22V19H2Z M10 4V11M14 4V11",
	"Nightlife":"M8 17V6L20 3V15M8 17A3 3 0 1 1 7.99 17M20 15A3 3 0 1 1 19.99 15",
	"Current":"M3 5H21V17H12L6 21V17H3Z M6 11H9L11 7L14 14L16 11H18",
	"Stores":"M3 10L5 4H19L21 10H3 M5 10V21H19V10 M10 21V14H14V21",
	"Messages":"M3 4H21V17H10L5 21V17H3Z M7 9H17 M7 12H14",
	"Banking":"M2 8L12 3L22 8Z M5 11V18 M12 11V18 M19 11V18 M2 21H22",
	"GPS":"M3 12L21 3L13 21L11 14Z",
	"Rides":"M3 17V12L7 6H17L21 12V17Z M3 12H21 M6 18V20 M18 18V20 M6 15H8 M16 15H18",
	"Tow":"M2 17V6H8L12 12V17H2 M12 17H22 M12 13L20 5V11L18 12 M4 19H7 M16 19H19",
	"Creator":"M5 20H10L21 9L16 4L5 15Z M13 7L18 12 M4 4V10 M1 7H7",
	"Jobs":"M3 7H21V20H3Z M9 7V4H15V7 M3 12H21 M12 11V14",
	"Inventory":"M4 7L12 3L20 7V18L12 22L4 18Z M4 7L12 11L20 7 M12 11V22",
	"Apartment":"M5 21V3H19V21Z M9 7H10 M14 7H15 M9 11H10 M14 11H15 M10 20V16H14V20",
	"Pets":"M6 18Q12 4 18 18Q19 22 12 20Q5 22 6 18Z M4 9V11 M9 5V7 M15 5V7 M20 9V11",
	"Newspaper":"M5 20H21V4H5Z M2 9V19L5 20 M9 8H17 M9 12H12V16H9Z M15 13H17 M15 16H17",
	"Story":"M2 5Q7 3 12 6Q17 3 22 5V20Q17 18 12 21Q7 18 2 20Z M12 6V21",
	"Election":"M3 13H21V21H3Z M6 6L10 10L18 2 M8 16H16",
	"Garage":"M2 20V9L12 3L22 9V20 M6 20V11H18V20 M6 15H18 M6 19H18",
	"Decorate":"M3 4H17V10H3Z M17 7H21V13L10 15V21",
	"Neighbors":"M3 21V17Q9 12 15 17V21 M6 8A3 3 0 1 0 12 8A3 3 0 1 0 6 8 M16 5Q22 8 16 11 M18 15L21 17V21",
	"Businesses":"M4 11V21H20V11 M2 10L5 4H19L22 10Z M9 21V15H15V21",
	"Profile & cars":"M4 21V18Q12 11 20 18V21 M8 7A4 4 0 1 0 16 7A4 4 0 1 0 8 7",
	"Places":"M12 22Q-4 3 12 3Q28 3 12 22Z M10 10A2 2 0 1 0 14 10A2 2 0 1 0 10 10",
	"Journal":"M5 3H20V21H5Z M9 3V21 M12 8H17 M12 12H17",
	"Cast":"M2 5H22V19H2Z M6 6V19 M18 6V19 M10 9L14 12L10 15Z",
	"Mysteries":"M3 10A7 7 0 1 0 17 10A7 7 0 1 0 3 10 M15 15L22 22",
	"Activities":"M4 22V3L21 8L4 14"
}
static var cache={}
static func style(b):
	var key=b.text
	if not cache.has(key):
		var image=Image.new()
		image.load_svg_from_string('<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24"><path d="%s" stroke="white" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8"/></svg>'%ICONS[key])
		cache[key]=ImageTexture.create_from_image(image)
	b.icon=cache[key]
	b.icon_alignment=HORIZONTAL_ALIGNMENT_CENTER
	b.vertical_icon_alignment=VERTICAL_ALIGNMENT_TOP
	b.custom_minimum_size=Vector2(0,59)
	b.add_theme_font_size_override("font_size",12)
	b.add_theme_color_override("icon_normal_color",Color(["38d6c5","ebc477","92bfff","ff9483"][ICONS.keys().find(key)%4]))
	b.add_theme_stylebox_override("normal",UITheme.box(Color("182b3d"),Color("294052"),11,6))
	for state in ["hover","pressed","focus"]:
		b.add_theme_stylebox_override(state,UITheme.box(Color("254255"),Color("38d6c5"),11,6))
