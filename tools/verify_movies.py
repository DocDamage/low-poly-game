"""Check local feature lengths against the selected source files and create the offline programme."""
import json, pathlib, subprocess, html, urllib.parse
base=pathlib.Path('build')
out=base/'Movies'
rows=(out/'Sources.txt').read_text(encoding='utf8').splitlines()
names=[row.partition('|')[0].strip() for row in rows]
assert len(names)==len(set(names)) and set(names)=={p.stem for p in out.glob('*.ogv')}, 'Sources.txt and Movies must match'
doc=['''<!doctype html><html lang="en"><meta charset="utf-8"><title>After hours • Programme</title>
<style>body{margin:auto;background:#0b1725;color:#eef2ec;font:18px/1.6 Georgia;max-width:800px;padding:5vw}h1{font:50px Georgia;color:#ffd49e}h2{margin-top:2em;color:#87e4e1}a{color:inherit}li{border-top:1px solid #244258;padding:.5em 0}small{float:right;color:#f6ce94}</style>
<h1>After hours</h1>Choose a film in a cinema or at your home TV. Numbers match the TV dial with the full collection installed. Use comma and period to browse, or hold Shift to jump ten places. M plays, pauses and resumes. Click a title below to see its source. Historic material includes horror, mature themes and dated portrayals.''']
totals=[0,0]
doc.append("""<p><input type="search" placeholder="Find a title" aria-label="Find a title" style="font:inherit;padding:.5em;width:100%" oninput="for(const item of document.querySelectorAll('li')) item.hidden=!item.querySelector('a').textContent.toLowerCase().includes(this.value.toLowerCase())"></p>""")
groups=[[],[]]
for number,row in enumerate(sorted(rows,key=lambda line:line.partition('|')[0].strip()+'.ogv'),1):
 name,creator,url,license,change=[s.strip() for s in row.split('|')]
 movie=out/(name+'.ogv')
 link,_,member=url.partition('#')
 ident=link.split('/')[-1]
 member=urllib.parse.unquote(member)
 src=json.loads((base/'filmcheck'/(ident+'.json')).read_bytes())
 candidates=[f for f in src['files'] if f['name'].lower().endswith(('.mp4','.ogv')) and not f.get('private') and float(f.get('length',0))>75]
 if member:
  candidates=[f for f in candidates if f['name']==member]
 original=min(candidates,key=lambda f:int(f['size']))
 info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',movie]))
 video=next(s for s in info['streams'] if s['codec_type']=='video')
 audio=next((s for s in info['streams'] if s['codec_type']=='audio'),None)
 seconds=float(info['format']['duration'])
 assert abs(seconds-float(original['length']))<5 and seconds>75
 feature=seconds>=3600
 assert video['width']<=320 and video['height']<=240 and video['codec_name']=='theora'
 if audio:assert audio['codec_name']=='vorbis'
 if feature:assert audio
 size=movie.stat().st_size
 assert size<150000000
 totals[feature]+=size
 print(name,round(seconds),size,video['width'],video['height'],'sound' if audio else 'silent',flush=True)
 groups[feature].append(f'<li value="{number}"><small>{int(seconds)//60}:{int(seconds)%60:02} · {size/1e6:.1f} MB</small><a href="{html.escape(link)}">{html.escape(name)}</a></li>')
for title,items in zip(['Shorts','Features'],groups):
 doc.extend([f'<h2>{title} ({len(items)})</h2><ol>',*items,'</ol>'])
doc.append('</html>')
(out/'Programme.html').write_text('\n'.join(doc),encoding='utf8')
print('Shorts, features and total bytes',totals,sum(totals))