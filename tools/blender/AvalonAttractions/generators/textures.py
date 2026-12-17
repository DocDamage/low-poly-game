"""Tileable source maps, deterministic, no external dependencies or assets."""
import math,struct,zlib,hashlib
from pathlib import Path
SIZE=128
ROOT=Path(__file__).resolve().parent.parent/"textures"
FAMILIES={"wood":"grain","rock":"stone","rock2":"stone","basalt":"stone",
          "concrete":"stone","steel":"brush","gold":"brush","sand":"sand",
          "ice":"ice","green":"leaf","moss":"leaf","fabric":"weave",
          "dark":"brush","white":"stone","teal":"brush","red":"grain","blue":"grain"}
def png(path,pixels):
    def chunk(tag,data):
        return struct.pack(">I",len(data))+tag+data+struct.pack(">I",zlib.crc32(tag+data)&0xffffffff)
    raw=b"".join(b"\0"+bytes(pixels[y*SIZE*3:(y+1)*SIZE*3]) for y in range(SIZE))
    path.write_bytes(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",SIZE,SIZE,8,2,0,0,0))+
                     chunk(b"IDAT",zlib.compress(raw,9))+chunk(b"IEND",b""))
def height(f,u,v):
    t=math.tau; s=math.sin
    n=.35*s(t*(3*u+2*v))+.23*s(t*(7*u-5*v))+.12*s(t*(13*u+9*v))
    if f=="grain": return .42*s(t*20*u+2*s(t*2*v))+.12*s(t*42*u)+n*.2
    if f=="brush": return .34*s(t*38*v)+.12*s(t*51*v+u*t)+n*.13
    if f=="weave": return .32*s(t*24*u)*s(t*24*v)+.17*s(t*24*u)
    if f=="sand": return .35*s(t*(11*u+7*v))+.15*s(t*(17*u-29*v))+n*.33
    if f=="ice": return .35*abs(s(t*(5*u+2*v)+s(t*3*v)))+n*.3
    if f=="leaf": return .27*s(t*(7*u+3*v))*s(t*(u-11*v))+n*.6
    return n+.22*s(t*(21*u+17*v))
def create(key,rgb):
    f=FAMILIES[key]; ROOT.mkdir(exist_ok=True)
    paths=[ROOT/f"{key}_{n}.png" for n in ("basecolor","normal","roughness")]
    bc=[];normal=[];rough=[]
    def clamp(n): return max(0,min(255,int(n)))
    for y in range(SIZE):
        for x in range(SIZE):
            u=x/SIZE;v=y/SIZE;h=height(f,u,v)
            bc.extend(clamp(c*(1+h*.24)) for c in rgb)
            dx=(height(f,(x+1)/SIZE,v)-height(f,(x-1)/SIZE,v))*.25
            dy=(height(f,u,(y+1)/SIZE)-height(f,u,(y-1)/SIZE))*.25
            length=math.sqrt(dx*dx+dy*dy+1)
            normal.extend(clamp((k/length*.5+.5)*255) for k in (-dx,-dy,1))
            r=clamp(((.50 if f=="brush" else .78)+h*.08)*255)
            rough.extend((r,r,r))
    for p,a in zip(paths,(bc,normal,rough)): png(p,a)
    return paths
def apply(material,key,hexcode):
    if key not in FAMILIES:return
    import bpy
    rgb=[int(hexcode[i:i+2],16) for i in (0,2,4)]
    paths=create(key,rgb)
    nodes=material.node_tree.nodes; links=material.node_tree.links
    bsdf=nodes.get("Principled BSDF")
    for i,p in enumerate(paths):
        tex=nodes.new("ShaderNodeTexImage");tex.label=p.stem
        tex.image=bpy.data.images.load(str(p),check_existing=True)
        tex.image.colorspace_settings.name="sRGB" if i==0 else "Non-Color"
        tex.image.pack()
        if i==0:links.new(tex.outputs["Color"],bsdf.inputs["Base Color"])
        elif i==1:
            norm=nodes.new("ShaderNodeNormalMap");norm.inputs["Strength"].default_value=.65
            links.new(tex.outputs["Color"],norm.inputs["Color"]);links.new(norm.outputs["Normal"],bsdf.inputs["Normal"])
        else:links.new(tex.outputs["Color"],bsdf.inputs["Roughness"])
