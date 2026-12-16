"""Render original four-chord house and electric piano loops offline."""
import subprocess
from pathlib import Path
import numpy as np
base=Path(__file__).resolve().parents[1]/'data'/'locations'
rate=22050
for name,bpm,chords in [('Brass',94,[(41,56,60,63,67),(46,57,62,65,69),(39,55,58,62,65),(36,55,58,61,64)]),('Tide',126,[(38,57,60,65,69),(34,53,57,62,65),(41,57,60,64,67),(36,55,59,62,67)])]:
    beat=60/bpm
    club=name=='Tide'
    out=np.zeros(round(32*beat*rate))
    rng=np.random.default_rng(97)
    def sound(at,n,d,v):
        t=np.arange(int(d*beat*rate))/rate
        a=2*np.pi*t
        if n=='kick':y=np.sin(49*a+16*(1-np.exp(-34*t)))*np.exp(-11*t)
        elif n=='hat':y=np.diff(rng.normal(size=len(t)+1))*np.exp(-46*t)
        elif n=='clap':y=rng.normal(size=len(t))*np.exp(-21*t)
        else:
            f=440*2**((n-69)/12)
            y=(np.sin(f*a+.67*np.sin(2*f*a)*np.exp(-6*t))+.21*np.sin(3*f*a))*np.exp(-2.95*t)
            y*=np.minimum(t*120,1)
        ix=(int(at*beat*rate)+np.arange(len(t)))%len(out)
        out[ix]+=v*y*np.clip((t[-1]-t)*45,0,1)
    for i in range(32):
        root,*notes=chords[(i//4)%4]
        if club or i%4 in [0,2]:sound(i,'kick',.8,.53)
        if i%2:sound(i,'clap',.4,.115)
        sound(i+(.5 if club else .63),'hat',.29,.055)
        sound(i+(.5 if club else 0),root+(7 if i%4==3 else 0),.49 if club else .92,.25)
        if i%4 in [0,2,3]:
            for j,n in enumerate(notes):sound(i+(.24 if club else .05)+j*.01,n,.62 if club else 1.48,.057)
        if i>=16 or i%4!=2:
            sound(i+.5,notes[[2,1,3,1,2,0,1,0][i%8]]+12,.43,.075)
    subprocess.run(['ffmpeg','-v','error','-y','-f','s16le','-ar',str(rate),'-ac','1','-i','-','-c:a','libvorbis','-q:a','5',str(base/(name+'.ogg'))],input=(np.tanh(out*1.27)*29200).astype('<i2').tobytes(),check=True)
