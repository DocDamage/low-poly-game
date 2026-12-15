"""Check local feature lengths against the selected source files and create the offline programme."""
import json, pathlib, subprocess, html
base=pathlib.Path('build')
out=base/'Movies'
rows=(out/'Sources.txt').read_text(encoding='utf8').splitlines()
assert len(rows)==20
doc=['''<!doctype html><html lang="en"><meta charset="utf-8"><title>After hours • Programme</title>
<style>body{margin:auto;background:#0b1725;color:#eef2ec;font:18px/1.6 Georgia;max-width:800px;padding:5vw}h1{font:50px Georgia;color:#ffd49e}h2{margin-top:2em;color:#87e4e1}a{color:inherit}li{border-top:1px solid #244258;padding:.5em 0}small{float:right;color:#f6ce94}</style>
<h1>After hours</h1>Choose a film in a cinema or at your home TV. Use comma and period to browse. M plays, pauses and resumes. Click a title below to see its source. Historic material includes horror, mature themes and dated portrayals.''']
totals=[0,0]
for j,row in enumerate(rows):
 name,creator,url,license,change=[s.strip() for s in row.split('|')]
 if j in [0,10]:doc.append(('<h2>Shorts' if j==0 else '</ol><h2>Features')+'</h2><ol>')
 movie=out/(name+'.ogv')
 ident=url.split('/')[-1]
 src=json.loads((base/'filmcheck'/(ident+'.json')).read_bytes())
 original=min((f for f in src['files'] if f['name'].endswith(('.mp4','.ogv')) and not f.get('private') and float(f.get('length',0))>200),key=lambda f:int(f['size']))
 info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',movie]))
 video=next(s for s in info['streams'] if s['codec_type']=='video')
 audio=next((s for s in info['streams'] if s['codec_type']=='audio'),None)
 seconds=float(info['format']['duration'])
 assert abs(seconds-float(original['length']))<5 and seconds>(3600 if j>=10 else 200)
 assert video['width']<=320 and video['height']<=240 and video['codec_name']=='theora'
 if audio:assert audio['codec_name']=='vorbis'
 if j>=10:assert audio
 size=movie.stat().st_size
 assert size<150000000
 totals[j//10]+=size
 print(name,round(seconds),size,video['width'],video['height'],'sound' if audio else 'silent',flush=True)
 doc.append(f'<li><small>{int(seconds)//60}:{int(seconds)%60:02} · {size/1e6:.1f} MB</small><a href="{html.escape(url)}">{html.escape(name)}</a></li>')
doc.append('</ol></html>')
(out/'Programme.html').write_text('\n'.join(doc),encoding='utf8')
print('Shorts, features and total bytes',totals,sum(totals))