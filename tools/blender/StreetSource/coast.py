"""Blender relief skirt in reference metres around a 2 km inset. A vertex
binding in the editor fits this mesh to each saved world's rectangle."""
from pathlib import Path
exec(Path(__file__).with_name('landmarks.py').read_text(encoding='utf8').split('# Eiffel Tower,')[0])
import random
rng=random.Random(901)
N=384
# Cross section: seam, verge, dune, broken headlands, beach, sound, two island chains.
rows=[(-.15,-.16,0),(0,0,0),(2,0,0),(7,.1,.21),(14,.55,.38),(25,1.8,1.65),(38,2.8,2.36),(52,3.4,3.2),(74,4,5),(92,2,6),(114,-1,7),(143,-5,7),(181,-12,6),(245,-20,3),(310,-22,3),(374,-9,14),(420,7,21),(502,24,45),(579,38,62),(650,12,38),(739,-14,16),(815,-28,0),(955,-20,42),(1100,69,71),(1270,127,100),(1350,187,146),(1470,132,96),(1600,46,85),(1890,-35,0),(2400,-80,0),(13000,-100,0)]
def xy(j,d):
    a=j//N;v=2*(j%N)/N-1
    u,b=[(v,-1),(1,v),(-v,1),(-1,-v)][a%4]
    return u*(1000+d),b*(1000+d)
for k,(d,h,relief) in enumerate(rows):
    for j in range(4*N):
        t=j*TAU/(N*4)
        delta=.84*sin(11*t+.7*k)+.46*sin(31*t+.25*k)+.23*sin(89*t)+.17*sin(187*t+.4*k)+rng.uniform(-.12,.12)
        x,y=xy(j,d)
        verts.append((x,y,h+relief*delta))
        if k:
            a=(k-1)*4*N+j;b=(k-1)*4*N+(j+1)%(N*4)
            faces.extend([(a,b,a+4*N),(a+4*N,b,b+4*N)])
            ids.extend(['grass','grass'])
tops=list(verts)
finish('Cape','Cape','','',0,0)
# Wind-pruned cedar groves with tiers of pointed boughs and split crowns.
for j in range(4*N):
    t=j*TAU/(N*4)
    if sin(t*29)+.54*sin(t*81)+.41*cos(t*111)<.07:continue
    for k in (4,5,6,7,8,9):
        if rng.random()<.54:continue
        x,y,z=tops[k*4*N+j]
        if z<-.5:continue
        x+=rng.uniform(-1.6,1.6);y+=rng.uniform(-1.6,1.6)
        h=rng.uniform(3.1,9.4)
        roundel(x,y,z-1.5,.038*h,h*.86+1.5,'wood',5,.41)
        for m,(u,w,r) in enumerate([(.19,.31,.24),(.39,.34,.22),(.56,.29,.17),(.7,.3,.117)]):
            def bough(i,high):
                a=i*pi/4+.93*m
                length=r*h*(.17 if high else rng.uniform(.79,1.18))
                return (x+length*cos(a),y+length*sin(a),z+h*(u+(w if high else (.045 if i%2 else -.025))))
            loft([bough(i,False) for i in range(8)],[bough(i,True) for i in range(8)],'leaf')
finish('Cedars','Cedars','','',0,0)
# Window diorama for the older apartments and storefronts
box(0,1,-2,30,.21,14,'ice')
box(0,.86,-1.8,30,.14,2.16,'teal')
for i,h in enumerate([3.7,2.3,3.2,2.4,2,3.9,2.1,2.6,3,2.4,4.1,2.3,2.8,2,3.8,2.6,3.3,2.6]):
    u=(i-8.5)*1.59
    facade(u,.21,0,1.42,.72,h,int(h*2),'blue' if i%3 else 'glass','ice',.36)
    if i%3==0:box(u,.18,h,.68,.5,.23,'slate')
finish('Vista','Vista','','',0,0)
for d in (2,13,55,130,245,405,900,1600,2600,14000):
    for j in range(4*N):
        x,y=xy(j,d);verts.append((x,y,0))
        if d!=2:
            a=len(verts)-1-4*N;b=a+1 if j!=4*N-1 else a-4*N+1
            faces.append((a,b,b+4*N,a+4*N));ids.append('pool')
finish('Sound','Sound','','',0,0)
for ob in B.context.scene.objects:ob.location=(0,0,0)
B.ops.wm.save_as_mainfile(filepath=str(base/'Coast.blend'))
B.ops.export_scene.gltf(filepath=str(base/'Coast.glb'),export_format='GLB',export_yup=True)
