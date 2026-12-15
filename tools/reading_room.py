from pathlib import Path
import re,json,zipfile,bs4,requests,concurrent.futures as cf
from lxml import etree as ET
from urllib.parse import unquote
from PIL import Image
import numpy as np
from scipy import ndimage
src=Path('build/archive')
out=Path('build/Collections')
out.mkdir(exist_ok=True)
def metadata(p):
    url='https://esahubble.org/images/'+p.stem+'/'
    soup=bs4.BeautifulSoup(requests.get(url,timeout=25).content,'html.parser')
    return dict(file=p.name,title=soup.title.get_text().split('|')[0].strip(),credit=soup.select_one('.credit').get_text(' ',strip=True),url=url)
fields=[src/'heic0406a.jpg']+sorted(p for p in src.glob('heic*.jpg') if p.stem!='heic0406a')
with cf.ThreadPoolExecutor(4) as pool:
    sky=list(pool.map(metadata,fields))
lights=np.array(Image.open(fields[0]).convert('L'),dtype=np.float32)
areas=ndimage.find_objects(ndimage.label(lights>46)[0])
points=[]
for r,c in sorted(areas,key=lambda a:(a[0].stop-a[0].start)*(a[1].stop-a[1].start),reverse=True):
    y=(r.start+r.stop)//2;x=(c.start+c.stop)//2
    if min(x,y,6200-x,6200-y)<270 or np.sum(lights[r,c]>253)>40 or any((x-u)**2+(y-v)**2<450**2 for u,v in points):continue
    points.append([x,y])
    if len(points)==20:break
sky[0]['points']=points
books=[]
with zipfile.ZipFile(out/'Reading.zip','w') as bundle:
 for field in fields:bundle.write(field,field.name)
 for p in sorted(src.glob('*.epub'),key=lambda p:int(p.stem)):
    key=p.stem
    with zipfile.ZipFile(p) as z:
        opf=ET.fromstring(z.read('OEBPS/content.opf'))
        paths={e.get('id'):unquote(e.get('href')) for e in opf.findall('.//{*}item')}
        order=[paths[e.get('idref')] for e in opf.findall('.//{*}itemref')]
        title=opf.findtext('.//{*}title').split('\n')[0]
        author=opf.findtext('.//{*}creator') or 'Various'
        group='Magazine' if key in ('41613','46452','47373','48729') else 'Comics & cartoons' if key in ('28847','17104','60074','26271','67144','21427') else 'Books'
        pictures=[n[6:] for n in z.namelist() if n.endswith(('.jpg','.png'))]
        for n in pictures:bundle.writestr(key+'/'+n,z.read('OEBPS/'+n))
        parts=[];shown=set()
        def text(s):
            if s and s.strip():parts.append(' '.join(s.split()))
        def visit(e):
            tag=ET.QName(e).localname if isinstance(e.tag,str) else ''
            if tag in ('style','script','head'):return
            if tag in ('img','image'):
                n=unquote(e.get('src') or e.get('{http://www.w3.org/1999/xlink}href') or '').split('/')[-1]
                if n in pictures:
                    if n.replace('th.jpg','.jpg') in pictures:n=n.replace('th.jpg','.jpg')
                    parts.append('@'+n);shown.add(n)
                return
            if not any(t in ET.tostring(e,encoding='unicode') for t in ('<img','<image','<svg')) and tag in ('p','h1','h2','h3','h4','h5','li','tr','pre','dt','dd'):
                text(''.join(e.itertext()));return
            text(e.text)
            for sub in e:visit(sub);text(sub.tail)
        for file in order:
            if '.wrap-' in file:continue
            doc=ET.fromstring(z.read('OEBPS/'+file))
            visit(doc.find('.//{*}body'))
        for n in pictures:
            if n not in shown and not n.endswith('th.jpg'):parts.append('@'+n)
        assert len(parts)>3
        bundle.writestr(key+'/text.json',json.dumps(parts,ensure_ascii=False).encode(),compress_type=8)
        books.append(dict(url='https://www.gutenberg.org/ebooks/'+key,key=key,title=title,author=author,group=group,images=len(pictures)))
        print(key,title[:50],len(parts),len(pictures),flush=True)
 bundle.writestr('index.json',json.dumps(dict(sky=sky,books=sorted(books,key=lambda a:a['group']+a['title']))))
(out/'Credits.json').write_text(json.dumps(dict(sky=sky,books=books),ensure_ascii=False,indent=2),encoding='utf8')
