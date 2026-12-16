"""Build the offline Avalon library. Dependencies: requests, beautifulsoup4, Pillow."""
import concurrent.futures, datetime, hashlib, json, os, re, sys, tempfile, time, zipfile
from pathlib import Path
import requests
from bs4 import BeautifulSoup
from PIL import Image

cache=Path(tempfile.gettempdir())/'avalon-comic-archive'
cache.mkdir(exist_ok=True)
headers={'User-Agent':'AvalonComics/1.0 (offline library research; https://github.com/DocDamage/low-poly-game)'}
pc='https://www.peppercarrot.com/'
def get(url):
    p=cache/hashlib.sha256(url.encode()).hexdigest()
    if not p.exists():
        for delay in [0,3,12]:
            time.sleep(delay+.18)
            r=requests.get(url,headers=headers,timeout=35)
            if r.status_code not in (429,502,503,504):break
        r.raise_for_status()
        if url.lower().endswith(('.jpg','.jpeg','.png')):
            from io import BytesIO
            with Image.open(BytesIO(r.content)) as im: im.verify()
        p.write_bytes(r.content)
    return p
def html(url):return BeautifulSoup(get(url).read_bytes(),'html.parser')
def item(key,series,title,by,rights,pages):
    return dict(id=key,series=series,title=title,by=by,rights=rights,pages=pages)
def pepper():
    eps=json.loads(get(pc+'0_sources/episodes.json').read_bytes())
    for e in eps[:39]:
        name=e['name']
        url=pc+'en/webcomic/'+name+'.html'
        doc=html(url)
        pages=[dict(label='Cover' if not i else 'Page '+str(i),source=url,url=src) for i,src in enumerate(dict.fromkeys(x['src'] for x in doc.select('img[src]') if '/low-res/en_Pepper-and-Carrot' in x['src']))]
        assert len(pages)==e['total_pages']+1,(name,len(pages),e)
        yield item(name[:4],'Pepper & Carrot',doc.title.get_text().split(' - Pepper')[0],'David Revoy & contributors','CC BY 4.0 · https://creativecommons.org/licenses/by/4.0/ · Original English pages and credits',pages)
def volumes(key,title,by,pages):
    dated={p['label']:p for p in pages}
    for year in sorted(set(k[:4] for k in dated)):
        group=[dated[k] for k in sorted(dated) if k.startswith(year)]
        yield item(key+year,title,year+'  /  '+str(len(group))+' strips',by,'U.S. public domain · original newspaper strips · Wikimedia Commons',group)
def download(page):
    try:get(page['url'])
    except Exception as e:print('Unavailable',page['url'],e,flush=True)
def collect(fn):
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        items=[]
        for book in fn():
            items.append(book)
            for page in book['pages']:pool.submit(download,page)
            print(book['id'],len(book['pages']),flush=True)
        (cache/(fn.__name__+'.json')).write_text(json.dumps(items))


def felix():
    root='https://archive.org/'
    files=json.loads(get(root+'metadata/FelixSunday').read_bytes())['files']
    pages=[]
    for f in files:
        name=f['name']
        if not re.fullmatch(r'192[345]/192[345]\d{4}\.png',name):continue
        day=datetime.date.fromisoformat(name[5:13])
        if day.weekday()==6:
            pages.append(dict(label=day.isoformat(),source=root+'details/FelixSunday',url=root+'download/FelixSunday/'+name))
    yield from volumes('felix','Felix the Cat','Otto Messmer / Pat Sullivan · The Pittsburgh Press',pages)


def strips():
    import sqlite3
    site='https://comicstriplibrary.org/'
    db=sqlite3.connect(get(site+"database.db").as_uri()+"?mode=ro",uri=True)
    for number,slug,title,artist in [(1,'krazy-kat','Krazy Kat','George Herriman'),(3,'dream-of-the-rarebit-fiend','Dream of the Rarebit Fiend','Winsor McCay')]:
        sun,weekday=[],[]
        for eid,date in db.execute("select episode_id,date from metadata_main where title_id=? and deleted=0 and date<'1931-01-01' order by date",(number,)):
            ext='jpeg' if eid==941 else 'png'
            url=f"https://comic-strip-library.s3.us-west-2.amazonaws.com/comics/{slug}/{slug}-{date.replace('-','')}-l.{ext}"
            target=sun if datetime.date.fromisoformat(date).weekday()==6 else weekday
            if number==1 and target is weekday:url=url.replace("-l.","-s.")
            target.append(dict(label=date,source=site,url=url))
        for suffix,days in [(' Sundays',sun),(' Weekdays',weekday)]:
            yield from volumes(slug+suffix[1:],title+suffix,artist,days)


def mini():
    base=pc+'0_sources/miniFantasyTheater/'
    urls={a['href'] for a in html(base+'low-res/').select('a[href]')}
    for start in range(1,84,21):
        end=min(83,start+20)
        pages=[]
        for i in range(start,end+1):
            name=f'en_{i:03}_miniFantasyTheater.jpg'
            assert name in urls,name
            pages.append(dict(label=f'Strip {i:03}',source=pc+f'en/miniFantasyTheater/{i:03}.html',url=base+'low-res/'+name))
        yield item(f'mini{start}','MiniFantasyTheater',f'Volume {1+start//21}  /  Strips {start}–{end}','© David Revoy 2026 · www.peppercarrot.com','CC BY-SA 4.0 · https://creativecommons.org/licenses/by-sa/4.0/ · Unmodified',pages)

def package():
    import shutil,subprocess
    dest=Path(__file__).resolve().parents[1]/'build'/'Collections'
    dest.mkdir(exist_ok=True,parents=True)
    build=dest/'Comics.partial'
    first='LittleNemo1905-1914ByWinsorMccay'
    second='LITTLENEMO19241927WinsorMcCay'
    def ia(key,filename,out):
        if not (cache/out).exists():
            with requests.get('https://archive.org/download/'+key+'/'+filename,headers=headers,stream=True,timeout=90) as response:
                response.raise_for_status()
                with (cache/(out+'.part')).open('wb') as f:shutil.copyfileobj(response.raw,f)
            (cache/(out+'.part')).replace(cache/out)
    ia(first,'little-nemo.zip','sunday.zip')
    ia(second,'LITTLE NEMO 1924-1927 - Winsor McCay.cbr','later.cbr')
    subprocess.run([shutil.which('7z') or r'C:\Program Files\7-Zip\7z.exe','x',str(cache/'later.cbr'),'-o'+str(cache/'later'),'-aos'],check=True)
    with zipfile.ZipFile(cache/'sunday.zip') as early:
        dates={}
        for filename in early.namelist():
            if re.fullmatch(r'little-nemo-\d{8}-l.jpeg',filename):
                day=datetime.date.fromisoformat(filename[12:20])
                if day.weekday()==6:dates[day.isoformat()]=(first,filename)
        for f in (cache/'later').glob('????-??-??.jpg'):
            day=datetime.date.fromisoformat(f.stem)
            if day.weekday()==6 and day.year<=1927:dates[day.isoformat()]=(second,f.name)
        sunday=[dict(label=day,source='https://archive.org/details/'+key,url=file) for day,(key,file) in dates.items()]
        groups=list(volumes('nemo','Little Nemo in Slumberland','Winsor McCay',sunday))
        for series in ('felix','strips','mini','pepper'):
            groups.extend(json.loads((cache/(series+'.json')).read_text()))
        seen=set()
        with zipfile.ZipFile(build,'w') as z:
            for b in groups:
                if b['id'].startswith('ep'):
                    b['by']='© David Revoy 2026 & contributors · www.peppercarrot.com'
                dates=[]
                for p in b['pages']:
                    url=p['url']
                    if url.startswith('little-nemo-'):data=early.read(url)
                    elif url.startswith('https:'):data=get(url).read_bytes()
                    else:data=(cache/'later'/url).read_bytes()
                    from io import BytesIO
                    with Image.open(BytesIO(data)) as im:
                        assert im.format in ('JPEG','PNG','GIF')
                        im.verify()
                        ext=im.format.lower()
                    digest=hashlib.sha256(data).hexdigest()
                    if digest in seen and not b['id'].startswith('ep'):continue
                    seen.add(digest)
                    p.update(sha256=digest,file=f"{b['id']}/{len(dates):03}.{ext}")
                    z.writestr(p['file'],data)
                    if ext=='gif':
                        # Transcode original frames losslessly for Godot's PNG loader.
                        p['frames']=[]
                        with Image.open(BytesIO(data)) as anim:
                            for n in range(anim.n_frames):
                                anim.seek(n)
                                buffer=BytesIO()
                                anim.convert('RGBA').save(buffer,format='PNG')
                                file=p['file']+f'.{n}.png'
                                z.writestr(file,buffer.getvalue())
                                p['frames'].append(dict(file=file,ms=anim.info.get('duration',100)))
                    dates.append(p)
                b['pages']=dates
                if not b['id'].startswith(('ep','mini')):
                    b['title']=b['title'][:4]+'  /  '+str(len(dates))+' strips'
                    if b['id'].startswith(('nemo','felix')):b['series']+=' Sundays'
                    b['rights']='U.S. public domain · Original newspaper scans · '+('Comic Strip Library' if b['id'].startswith(('krazy','dream')) else 'Internet Archive')
                print(b['id'],len(dates),flush=True)
            assert all(x['pages'] for x in groups)
            z.writestr('index.json',json.dumps(groups,ensure_ascii=False,indent=1))
        with zipfile.ZipFile(build) as z:assert z.testzip() is None
    build.replace(dest/'Comics.zip')
    print(dest,len(groups),sum(len(b['pages']) for b in groups))
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    feeds={f.__name__:f for f in (pepper,mini,felix,strips)}
    parser.add_argument('task',choices=['all','pack',*feeds],default='all',nargs='?')
    task=parser.parse_args().task
    for key,fn in feeds.items():
        if task in ('all',key):collect(fn)
    if task in ('all','pack'):package()
