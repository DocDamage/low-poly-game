"""Contact sheet in the style of build/motors-new.png. python sheet.py [suffix]"""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
here = Path(__file__).resolve().parent
suffix = sys.argv[1] if len(sys.argv) > 1 else ""
data = json.loads((here / "frontier_specs.json").read_text())
names = list(data["types"])
tw, th, lab = 640, 520, 56
sheet = Image.new("RGB", (tw * 5, (th + lab) * 2), (27, 40, 58))
font = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 30)
d = ImageDraw.Draw(sheet)
for i, n in enumerate(names):
    x, y = (i % 5) * tw, (i // 5) * (th + lab)
    sheet.paste(Image.open(here / "tiles" / f"{n}{suffix}.png").convert("RGB"), (x, y))
    text = f"{n}   /   {data['types'][n]}"
    w = d.textlength(text, font=font)
    d.text((x + (tw - w) / 2, y + th + 4), text, fill=(214, 224, 236), font=font)
sheet.save(here / f"sheet_frontier{suffix or ''}.png")
