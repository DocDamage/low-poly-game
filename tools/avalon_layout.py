"""Reserve the whole street cross section before assigning building lots."""
import math
from itertools import pairwise

def footprint(o):
    x, _, z = o["position"]
    w, _, h = [a*b/2 for a,b in zip(o["asset"].get("size",[8,1,8]),o["scale"])]
    angle = math.radians(o["rotation_deg"][1])
    c,s = abs(math.cos(angle)),abs(math.sin(angle))
    return x,z,c*w+s*h,c*h+s*w

def overlaps(a,b,gap=0):
    return abs(a[0]-b[0]) < a[2]+b[2]+gap and abs(a[1]-b[1]) < a[3]+b[3]+gap

def segments(path):
    points = path["points"]
    if path["kind"]==3:
        x,z = points[0]
        r = math.dist(*points)
        points = [(x-r,z)]+[(x+s*r*math.cos(i*math.pi/32),z+s*(10+r*math.sin(i*math.pi/32))) for s in (-1,1) for i in range(33)]+[(x-r,z)]
    elif len(points)>2:
        # Same cubic tangents as Avenues.sample, sampled every ~1 m.
        out = []
        for i,(a,b) in enumerate(pairwise(points)):
            p,q = points[max(0,i-1)],points[min(i+2,len(points)-1)]
            n = math.ceil(math.dist(a,b))
            for j in range(n):
                t = j/n
                out.append(tuple((1-t)**3*u+3*t*(1-t)**2*(u+(v-l)/6)+3*t*t*(1-t)*(v-(r-u)/6)+t**3*v
                                 for u,v,l,r in zip(a,b,p,q)))
        points = out+[points[-1]]
    return pairwise(points)

def streets(world):
    for i,path in enumerate(world["city"]["paths"]):
        width={1:14,2:5}.get(path["kind"],7)+3*path["bike"]+4.4*path["parking"]
        radius=max(width/2+1.8*path["walks"],width*.68)
        for (x,z),(u,v) in segments(path):
            length=math.hypot(u-x,v-z)
            if not length:continue
            dx,dz=(u-x)/length,(v-z)/length
            bounds=((x+u)/2,(z+v)/2,abs(x-u)/2+radius,abs(z-v)/2+radius)
            yield (bounds,dx,dz,radius,"avenue "+str(i))
    for tile in world["objects"]:
        if tile["layer"]=="road":
            yield (footprint(tile),0,0,0,"tile "+tile["uid"])

def conflicts(rect,roads,margin=.25):
    x,z,w,h=rect
    for bounds,dx,dz,radius,road in roads:
        if not overlaps(rect,bounds,margin):continue
        if abs((x-bounds[0])*dz-(z-bounds[1])*dx)<=radius+abs(dz)*w+abs(dx)*h+margin:
            yield road

def connect_grid(paths):
    grid=[]
    for path in paths:
        if len(path["points"])!=2 or path["kind"]==3:continue
        (x,z),(u,v)=path["points"]
        if x==u or z==v:grid.append((min(x,u),min(z,v),max(x,u),max(z,v)))
    result=[]
    for path in paths:
        if len(path["points"])!=2 or path["kind"]==3:
            result.append(path)
            continue
        a,b=path["points"]
        cuts={tuple(a),tuple(b)}
        x,z=a
        for left,top,right,bottom in grid:
            if x==b[0] and top==bottom and left<=x<=right and min(z,b[1])<top<max(z,b[1]):
                cuts.add((x,top))
            if z==b[1] and left==right and top<=z<=bottom and min(x,b[0])<left<max(x,b[0]):
                cuts.add((left,z))
        for p,q in pairwise(sorted(cuts,key=lambda point:math.dist(point,a))):
            result.append(dict(path,points=[list(p),list(q)]))
    return result

def validate(world):
    roads=list(streets(world))
    lots=[]
    errors=[]
    for o in world["objects"]:
        if o["layer"]!="structure" and not (o["layer"]=="nature" and o["uid"].startswith("avalon_")):continue
        area=footprint(o)
        for road in conflicts(area,roads):
            errors.append(f"{o['uid']} crosses {road}")
        if o["layer"]=="structure":
            for uid,other in lots:
                if overlaps(area,other,-.02):errors.append(f"{o['uid']} overlaps {uid}")
            lots.append((o["uid"],area))
    # Facility pads share the same dimensions as operations/network.gd.
    import re
    from pathlib import Path
    code=(Path(__file__).resolve().parents[1]/"scripts/world/operations/network.gd").read_text(encoding="utf8")
    sizes={kind:(int(x)/2,int(z)/2) for kind,x,z in re.findall(r'"(\w+)":\["[^"]+",(\d+),(\d+),',code)}
    for site in world["city"]["operations"]["sites"]:
        x,y,z=site["at"]
        for road in conflicts((x,z,*sizes[site["kind"]]),roads):
            if site["kind"]=="Rail" and road.startswith("avenue"):
                path=world["city"]["paths"][int(road.split()[1])]
                if all(p[0]==x+31 for p in path["points"]):continue  # gated vehicle crossing
            errors.append(f"{site['kind']} crosses {road}")
    if errors:raise ValueError("Invalid New Avalon layout:\n"+"\n".join(errors))
    print(f"Checked {len(lots)} building lots, generated trees and {len(roads)} street segments and tiles")

if __name__=="__main__":
    import json,sys
    world=json.load(open(sys.argv[1] if len(sys.argv)>1 else "build/Examples/NewAvalon.world.json"))
    validate(world)
