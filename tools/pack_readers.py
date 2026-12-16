"""Losslessly repack the offline collections, verifying original text and decoded pixels."""
import hashlib, json, os, shutil, zipfile, zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from io import BytesIO
from PIL import Image

def pack(name):
    src=Path('build/Collections')/(name+'.zip')
    dest=src.with_suffix('.packing')
    backup=Path(os.environ['LOCALAPPDATA'])/'New Avalon'/'Original collections'/src.name
    backup.parent.mkdir(parents=True,exist_ok=True)
    if backup.exists():raise FileExistsError(backup)
    shutil.copy2(src,backup)
    changes={}
    with zipfile.ZipFile(src) as old,zipfile.ZipFile(dest,'w') as out:
        index=json.loads(old.read('index.json'))
        def encode(path):
            data=old.read(path)
            if name=='Comics' and path.endswith('.png'):
                with Image.open(BytesIO(data)) as im:
                    buf=BytesIO()
                    im.save(buf,'WEBP',lossless=True,method=4,exact=True)
                    if buf.tell()<len(data):
                        with Image.open(BytesIO(buf.getvalue())) as result:
                            assert im.convert('RGBA').tobytes()==result.convert('RGBA').tobytes()
                        return path+'.webp',buf.getvalue()
            return path,data
        def write(path,data):
            method=zipfile.ZIP_DEFLATED if len(zlib.compress(data,6))+32<len(data) else zipfile.ZIP_STORED
            out.writestr(path,data,compress_type=method)
        with ThreadPoolExecutor(3) as pool:
            paths=[p for p in old.namelist() if p!='index.json']
            for start in range(0,len(paths),18):
                batch=paths[start:start+18]
                for original,(path,data) in zip(batch,pool.map(encode,batch)):
                    if original!=path:changes[original]=(path,hashlib.sha256(data).hexdigest())
                    write(path,data)
        if name=='Comics':
            for book in index:
                for page in book['pages']:
                    for p in [page]+page.get('frames',[]):
                        if p['file'] in changes:
                            if 'sha256' in p:p['original_sha256']=p['sha256']
                            p['file'],p['sha256']=changes[p['file']]
        write('index.json',json.dumps(index,ensure_ascii=False,separators=(',',':')).encode())
    with zipfile.ZipFile(dest) as z:
        assert z.testzip() is None and json.loads(z.read('index.json'))==index
    print(name,src.stat().st_size,dest.stat().st_size,len(changes),flush=True)
    if dest.stat().st_size<src.stat().st_size:dest.replace(src)

if __name__=='__main__':
    for title in ('Reading','Comics'):pack(title)
