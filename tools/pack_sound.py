"""Run once on a source install, from WorldBuilder. Keep PCM masters outside the game."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess, os, shutil, json, wave

roots=[Path('CityAudio'+suffix) for suffix in ('','_B','_C')]
backup=Path(os.environ['LOCALAPPDATA'])/'New Avalon'/'PCM masters'
files=[p for root in roots+[Path('data/story'),Path('data/locations')] for p in root.rglob('*.wav')]
def convert(src):
    out=src.with_suffix('.ogg')
    if out.exists():raise FileExistsError(out)
    temp=out.with_suffix('.part.ogg')
    subprocess.run(['ffmpeg','-v','error','-nostdin','-y','-i',src,'-c:a','libvorbis','-q:a','5',temp],check=True)
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',temp]))['streams'][0]
    with wave.open(str(src)) as w:
        assert info['codec_name']=='vorbis' and int(info['sample_rate'])==w.getframerate() and info['channels']==w.getnchannels()
        assert abs(float(info['duration'])-w.getnframes()/w.getframerate())<.02
    temp.replace(out)

def preserve(p):
    dest=backup/p
    dest.parent.mkdir(exist_ok=True,parents=True)
    if dest.exists():raise FileExistsError(dest)
    shutil.move(str(p),str(dest))

if __name__=='__main__' and files:
    assert not backup.exists(),backup
    before=sum(p.stat().st_size for p in files)
    with ThreadPoolExecutor(5) as pool:
        for i,_ in enumerate(pool.map(convert,files)):
            if i%100==0:print(i,flush=True)
    for root in roots:
        cat=root/'Catalog.json'
        text=cat.read_text(encoding='utf-8-sig').replace('.wav"','.ogg"')
        assert all((root/t['file']).exists() for t in json.loads(text))
        preserve(cat)
        cat.write_text(text,encoding='utf8')
    for p in files:
        preserve(p)
        imp=Path(str(p)+'.import')
        if imp.exists():preserve(imp)
    print(len(files),before,sum(p.with_suffix('.ogg').stat().st_size for p in files),backup)
