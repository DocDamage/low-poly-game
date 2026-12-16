"""Blender 5.3 background generator. One metre = one Blender unit, north = +Y.
The editable model includes the starter street and parcel overlay. Godot draws
those two layers from the live world, above the orthographic terrain render.
"""
from pathlib import Path
import base64, hashlib, json, math, random, tempfile, sys
import bpy
import numpy as np

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "tools"))
from avalon_layout import footprint, segments

world = json.loads((root / "build/Examples/NewAvalon.world.json").read_bytes())
span = max(world["world"]["size"])
out = root / "data/atlas"
out.mkdir(exist_ok=True)
source = root / "tools/blender/AtlasSource"
source.mkdir(exist_ok=True)
(source/".gdignore").touch()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 2
scene.cycles.use_denoising = False
scene.cycles.max_bounces = 0
scene.render.resolution_x, scene.render.resolution_y = 3200, 2400
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.render.dither_intensity = 0.
scene.view_settings.view_transform = 'Standard'
scene.world = bpy.data.worlds.new("Ink")
scene.world.color = (0.003, 0.01, 0.02)

def layer(name):
    group = bpy.data.collections.new(name)
    scene.collection.children.link(group)
    return group

terrain = layer("01  Coast and relief")
trees = layer("02  Canopy")
lots = layer("03  Building footprints")
roads = layer("04  Street network")
camera = bpy.data.cameras.new("1 to 2,000  |  North up")
camera.type, camera.ortho_scale, camera.clip_end = 'ORTHO', span*1.6, 8000.
scene.camera = bpy.data.objects.new("Avalon survey", camera)
scene.collection.objects.link(scene.camera)
scene.camera.location = (0,0,4000)

def linear(rgb):
    a = np.asarray(rgb, dtype='f') / 255
    return np.where(a < .04045, a/12.92, ((a+.055)/1.055)**2.4)

def material(name, rgb):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    em = nodes.new("ShaderNodeEmission")
    mat.diffuse_color = (*linear(rgb), 1.)
    em.inputs[0].default_value = mat.diffuse_color
    links.new(em.outputs[0], nodes.get("Material Output").inputs[0])
    return mat, em

def mesh(group, name, vertices, faces, mat):
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], faces)
    data.materials.append(mat)
    data.update()
    obj = bpy.data.objects.new(name, data)
    group.objects.link(obj)
    return obj

# Read the unmodified 1,024-cell water field through Blender's image loader.
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp)/"water.png"
    path.write_bytes(base64.b64decode(world['water']['mask']))
    image = bpy.data.images.load(str(path))
    buf = np.empty(1024*1024*4, dtype='f')
    image.pixels.foreach_get(buf)
    sea = (buf.reshape(1024,1024,4)[::-1,:,0] > .5)
    bpy.data.images.remove(image)
digest = hashlib.sha256((sea.astype('uint8')*255).tobytes()).hexdigest()
print("Water fingerprint",digest,flush=True)

# Smoothed distance bands echo the actual coast, even around the harbor islands.
def blur(a,r):
    for axis in (0,1):
        v = np.swapaxes(a,axis,0)
        sums = np.cumsum(np.pad(v, ((r+1,r),(0,0)), mode='edge'),axis=0,dtype='d')
        a = np.swapaxes((sums[2*r+1:]-sums[:-2*r-1])/(2*r+1),0,axis).astype('f')
    return a

field = np.pad(sea.astype('f'),((128,128),(320,320)),mode='edge')
depth = sum(blur(blur(field,r),r) for r in (1,3,8,18,40,85))/6
z,x = np.mgrid[-640:640,-832:832].astype('f')*span/1024
z+=span/2048
x+=span/2048
# Decorative contours on the flat island. Use broad bands near built-up areas.
s = np.sin
h = (s(x/195+1.4*s(z/280))+s(z/128+s(x/152))+.6*s((x-z)/96)
     +.32*s(z/46+s(x/60))+.26*s((x+z)/52)+.07*s(x/18+z/28))
green = np.clip(.46+h*.20+np.abs(x)/3800+np.maximum(0,-z)/3200,0,1)
urban = np.zeros_like(h)
for dx,dz in world['city']['district_centers'].values():
    urban = np.maximum(urban, np.clip(2-((x-dx)/355)**2-((z-dz)/235)**2,0,1))
urban = np.maximum(urban,np.clip(2-(x/990)**2-((z+285)/610)**2,0,1))
green *= (1-.97*urban)
land = np.array([38,52,70])+green[:,:,None]*np.array([-8,22,4])
land += ((h*1.5+np.maximum(0,1-np.abs((h*2.5)%1-.5)*10)*7)*(1-.8*urban))[:,:,None]
water = np.array([12,31,52])+np.clip((1-depth)*2,0,1)[:,:,None]*np.array([14,76,87])
for band in (.63,.76,.88,.955):
    water+=np.maximum(0,1-np.abs(depth-band)*180)[:,:,None]*np.array([5,16,17])
rgb = np.where((field>.5)[:,:,None],water,land)
rgb += np.maximum(0,1-np.abs(blur(field,1)-.5)*3.5)[:,:,None]*np.array([52,93,87])
rgb += np.random.default_rng(1928).normal(0,1.3,field.shape)[:,:,None]
plate = bpy.data.images.new("Coastal survey", width=1664,height=1280,alpha=False)
plate.colorspace_settings.name='sRGB'
rgba = np.ones((*field.shape,4),dtype='f')
rgba[:,:,:3]=np.clip(rgb[::-1]/255,0,1)
plate.pixels.foreach_set(rgba.ravel())
plate.update()
plate.pack()
mat,em = material("Coastal print",(36,60,77))
tex = mat.node_tree.nodes.new('ShaderNodeTexImage')
tex.image = plate
mat.node_tree.links.new(tex.outputs[0],em.inputs[0])
u,v=span*832/1024,span*640/1024
base = mesh(terrain,"Coastal survey with bleed",[(-u,-v,0),(u,-v,0),(u,v,0),(-u,v,0)],[(0,1,2,3)],mat)
uv = base.data.uv_layers.new()
for i,pair in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[i].uv=pair

# Separate editable 3D layers. Roof blocks and road ribbons are built from the
# very same footprints and path sampler as the example layout validator.
def prism(v,f,points,bottom,top):
    n,m=len(v),len(points)
    for y in [bottom,top]:v.extend((x,-z,y) for x,z in points)
    f.append(tuple(range(n+m,n+2*m)))
    for j in range(m):
        k=(j+1)%m
        f.append((n+j,n+k,n+m+k,n+m+j))

def box(v,f,x,z,w,d,h):
    prism(v,f,[(x-w,z-d),(x-w,z+d),(x+w,z+d),(x+w,z-d)],0,h)

rng=random.Random(1928)
for k,col in enumerate([(32,85,79),(38,95,85),(36,77,78)]):
    v,f=[],[]
    for o in world['objects']:
        if o['layer']!='nature' or o.get('district')!='Woodland':continue
        x,_,z=o['position']
        for j in range(5):
            a,b=x+rng.uniform(-39,39),z+rng.uniform(-39,39)
            if sea[min(1023,max(0,int(512+b*1024/span))),min(1023,max(0,int(512+a*1024/span)))]:continue
            r=rng.uniform(3,12)
            prism(v,f,[(a+r*math.cos(t),b-r*math.sin(t)) for t in np.arange(6)*math.pi/3],0,1+k*.4)
    mesh(trees,"Grove "+str(k+1),v,f,material("Pine "+str(k+1),col)[0])

for kind,col,group in [('structure',(96,119,141),lots),('road',(174,196,205),roads)]:
    v,f=[],[]
    for o in world['objects']:
        if o['layer']!=kind:continue
        x,z,w,d=footprint(o)
        box(v,f,x,z,w,d,3 if kind=='road' else max(4,o['asset'].get('size',[8,6,8])[1]*o['scale'][1]))
    mesh(group,kind.title(),v,f,material(kind,col)[0])
for main,col in [(False,(173,194,207)),(True,(239,206,154))]:
    v,f=[],[]
    for path in world['city']['paths']:
        if (path['kind']==1)!=main:continue
        for (x,z),(a,b) in segments(path):
            scale=(8.5 if main else 5)/math.hypot(b-z,a-x)
            u,w=(b-z)*scale,(x-a)*scale
            prism(v,f,[(x+u,z+w),(x-u,z-w),(a-u,b-w),(a+u,b+w)],0,3.2 if main else 3)
    name="Boulevards" if main else "Streets"
    mesh(roads,name,v,f,material(name,col)[0])

for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        view=area.spaces.active
        view.region_3d.view_distance=3200.
        view.clip_end=20000
        view.region_3d.view_perspective='CAMERA'
        view.overlay.show_overlays=False
        view.shading.color_type='MATERIAL'
        view.shading.light='FLAT'
scene.render.filepath=str(root/"build/Atlas-preview.png")
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(source/'NewAvalon.blend'),compress=True)
bpy.ops.render.render(write_still=True)
trees.hide_render=True
lots.hide_render=True
roads.hide_render=True
scene.render.filepath=str(out/'NewAvalon.png')
bpy.ops.render.render(write_still=True)
(out/'NewAvalon.json').write_text(json.dumps(dict(mask=digest,span=span,width=span*1.6,height=span*1.2)),encoding='utf8')
