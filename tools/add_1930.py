from pathlib import Path
from bs4 import BeautifulSoup
import html
import zipfile,json,posixpath,shutil,pymupdf
from lxml import etree as ET
from urllib.parse import unquote
src=Path('build/read1930')
out=Path('build/Collections')
urls=json.loads((src/'sources.json').read_bytes())
old=Path('build/before1930.zip')
if not old.exists():shutil.copyfile(out/'Reading.zip',old)
with zipfile.ZipFile(old) as prev,zipfile.ZipFile(out/'New.zip','w') as bundle:
 data=json.loads(prev.read('index.json'))
 for n in prev.namelist():
  if n!='index.json':bundle.writestr(n,prev.read(n))
 key='freud-de'
 parts=['Das Unbehagen in der Kultur','Sigmund Freud (1930)']
 for j in range(8):
  page=BeautifulSoup((src/f'freud-de{j}.html').read_bytes(),'html.parser')
  parts.extend(e.get_text(' ',strip=True) for e in page.article.div.select('h2,h3,p,li'))
 assert len(' '.join(parts))>140000
 (out/'Originals'/'freud-de.html').write_text('<!doctype html><meta charset="utf-8"><html lang="de"><title>Das Unbehagen in der Kultur</title><style>body{max-width:42em;margin:auto;font:20px/1.6 Georgia}</style>'+''.join('<p>'+html.escape(s)+'</p>' for s in parts)+'</html>',encoding='utf8')
 data['books'].append(dict(key=key,title=parts[0],author='Sigmund Freud',images=0,group='1930 collection',ext='.html',url=urls[key]))
 bundle.writestr(key+'/text.json',json.dumps(parts,ensure_ascii=False).encode(),compress_type=8)
 for p in sorted(src.iterdir()):
  if p.suffix not in ('.epub','.pdf') or p.stem.startswith('asilay'):continue
  key=p.stem;parts=[];pics={}
  def picture(name,raw):
   if name not in pics:
    dest=str(len(pics))+('.png' if raw.startswith(b'\x89PNG') else '.jpg')
    pics[name]=dest;bundle.writestr(key+'/'+dest,raw)
   parts.append('@'+pics[name])
  def text(s):
   if s and s.strip():parts.append(' '.join(s.split()))
  if p.suffix=='.pdf':
   title='The Little Engine That Could';author='Watty Piper · Illustrated by Lois Lenski'
   with pymupdf.open(p) as doc:
    for page in doc:picture(page.number,page.get_pixmap().tobytes('jpeg'))
  else:
   with zipfile.ZipFile(p) as z:
    opath=next(n for n in z.namelist() if n.endswith('.opf'))
    op=ET.fromstring(z.read(opath));base=posixpath.dirname(opath)
    title=op.findtext('.//{*}title').split('\n')[0]
    author=op.findtext('.//{*}creator') or 'Noël Coward'
    if key.startswith('cimarron'):title='Cimarron';author='Edna Ferber'
    if key.startswith('growingup'):title='Growing Up in New Guinea';author='Margaret Mead'
    if key.startswith('john_dos'):title='The 42nd Parallel';author='John Dos Passos'
    if key=='franz-kafka':author+=' · Translated by Willa and Edwin Muir'
    if key.startswith('privatelives'):title='Private Lives';author='Noël Coward'
    paths={e.get('id'):posixpath.normpath(posixpath.join(base,unquote(e.get('href')))) for e in op.findall('.//{*}item')}
    def visit(e):
     tag=ET.QName(e).localname if isinstance(e.tag,str) else ''
     if tag in ('head','script','style','nav',''):return
     if tag in ('image','img'):
      link=unquote(e.get('src') or e.get('{http://www.w3.org/1999/xlink}href') or '')
      n=posixpath.normpath(posixpath.join(posixpath.dirname(fn),link))
      if n in z.namelist() and n.lower().endswith(('.jpg','.png','.jpeg')):picture(n,z.read(n))
      return
     if tag in ('p','h1','h2','h3','h4','h5','tr','li','pre','dd','dt') and e.find('.//{*}img') is None and e.find('.//{*}image') is None:
      text(''.join(e.itertext()));return
     text(e.text)
     for c in e:visit(c);text(c.tail)
    for it in op.findall('.//{*}itemref'):
     fn=paths[it.get('idref')]
     doc=ET.fromstring(z.read(fn),ET.XMLParser(recover=True))
     body=doc.find('.//{*}body')
     if body is not None:visit(body)
    for n in z.namelist():
     if n not in pics and n.lower().endswith(('.jpg','.jpeg','.png')):picture(n,z.read(n))
  assert len(parts)>4
  shutil.copyfile(p,out/'Originals'/p.name)
  data['books'].append(dict(key=key,title=title,author=author,images=len(pics),group='1930 collection',ext=p.suffix,url=urls.get(key,'https://www.gutenberg.org/ebooks/'+key)))
  bundle.writestr(key+'/text.json',json.dumps(parts,ensure_ascii=False).encode(),compress_type=8)
  print(title[:50],len(' '.join(parts)),len(pics),flush=True)
 bundle.writestr('index.json',json.dumps(data))
(out/'New.zip').replace(out/'Reading.zip')
(out/'Credits.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')