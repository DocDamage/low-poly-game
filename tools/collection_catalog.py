"""Write the offline source and attribution index beside the reading collection."""
import html,json
from pathlib import Path
folder=Path('build/Collections')
d=json.loads((folder/'Credits.json').read_text(encoding='utf8'))
art=json.loads(Path('scripts/world/collection.gd').read_text(encoding='utf8').split('const ART=')[1])
e=html.escape
doc=['''<!doctype html><html lang="en"><meta charset=utf-8><meta name="viewport" content="width=device-width,initial-scale=1"><title>World Exhibition · Collections</title>
<style>body{background:#092130;color:#f5ecd7;margin:auto;max-width:980px;padding:4vw;font:17px/1.55 system-ui}h1,h2{font:normal 42px Georgia}h2{color:#f7ca75;border-bottom:1px solid #466273;font-size:32px;padding:1em 0 .45em}a{color:#85dccc}p{padding:.55em 0;margin:0;border-bottom:1px solid #244251}small{display:block;color:#b3c7d1}nav{display:flex;flex-wrap:wrap;gap:1.5em}strong{color:#f7ca75}</style><h1>World Exhibition · Collections</h1>
<nav><a href="#read">Reading room</a><a href="#hubble">Hubble images</a><a href="#met">The Met</a></nav>
<h2 id="read">Reading room</h2>Press <strong>L</strong> inside a building. Select a title with the arrows and press Enter. Turn pages with ← and →. Press I to see the next illustration, Tab to return to the shelves or X to leave. Open an original file below to see the source edition in your own reader.''']
for b in d['books']:
    doc.append(f"""<p><a href="Originals/{b['key']}{b.get('ext','.epub')}">{e(b['title'])}</a><small>{e(b['author'])} · {b['group']} · <a href="{b['url']}">Source edition</a></small></p>""")
doc.append('<h2 id="hubble">Hubble archive</h2>Press X at a telescope, then Tab. Use the wheel for magnification and ↑ or ↓ to visit galaxy fields. Follow the links for original photographs and credits.')
for i in d['sky']:
    doc.append(f"""<p><a href="{i['url']}">{e(i['title'])}</a><small>{e(i['credit'])}</small></p>""")
doc.append('<h2 id="met">The Metropolitan Museum of Art</h2>Open Access reproductions. Press X in the painting salons to browse and Space to select favourites.')
for a in art:
    doc.append(f"""<p><a href="{e(a['url'])}">{e(a['title'])}</a><small>{e(a['artist'])} · {e(a['date'])}</small></p>""")
(folder/'Catalogue.html').write_text('\n'.join(doc)+'</html>',encoding='utf8')
