"""Blender mesh helpers. Metres, customer faces the front (-Y). No texture generation."""
import bpy as b
from pathlib import Path
from math import pi,cos,sin
from mathutils import Vector
root=Path(__file__).parent
b.ops.wm.read_factory_settings(use_empty=True)
def material(name,hexcode,metal=0):
 m=b.data.materials.new(name)
 m.diffuse_color=tuple((c/255)**2.2 for c in bytes.fromhex(hexcode))+(1,)
 m.use_nodes=True
 shader=m.node_tree.nodes.get('Principled BSDF')
 shader.inputs["Base Color"].default_value=m.diffuse_color
 shader.inputs["Metallic"].default_value=metal
 shader.inputs["Roughness"].default_value=.34 if metal else .62
 m.metallic=metal
 m.roughness=.34 if metal else .62
 return m
wood=material('Walnut','6c3a26')
oak=material('White oak','cd9861')
brass=material('Brushed gold','efbc61',.42)
steel=material('Satin nickel','bdccca',.53)
black=material('Blackened steel','19222a',.18)
jade=material('Malachite','114838')
mint=material('Sage','a6cc91')
cream=material('Travertine','fff0c9')
leaf=material('Forest','33855e')
purple=material('Plum','673664')
amber=material('Amber','ad521c')
parts=[]
def piece(pos,size,m,bevel=.006,shape='box',angle=0):
 if shape=='tube':b.ops.mesh.primitive_cylinder_add(vertices=16,radius=.5,depth=1)
 elif shape=='bud':b.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.5)
 else:b.ops.mesh.primitive_cube_add(size=1)
 ob=b.context.object
 x,y,z=pos
 w,h,d=size
 ob.dimensions=(w,d,h)
 b.ops.object.transform_apply(location=False,rotation=False,scale=True)
 ob.location=x,-z,y
 ob.rotation_euler.y=angle
 ob.data.materials.append(m)
 if bevel:
  mod=ob.modifiers.new('Edge glint','BEVEL')
  mod.width=bevel
  mod.segments=2
  b.ops.object.modifier_apply(modifier=mod.name)
 parts.append(ob)
 return ob
def text(word,x,y,z,w,h,m):
 b.ops.object.text_add(location=(x,-z,y),rotation=(pi/2,0,0))
 ob=b.context.object
 ob.data.body=word
 ob.data.align_x='CENTER'
 ob.data.align_y='CENTER'
 ob.data.extrude=.009
 ob.data.bevel_depth=.0015
 ob.data.resolution_u=6
 ob.data.materials.append(m)
 b.ops.object.convert(target='MESH')
 ob=b.context.object
 ob.scale=(w/ob.dimensions.x,h/ob.dimensions.y,1)
 parts.append(ob)
def finish(name):
 b.ops.object.select_all(action='DESELECT')
 for ob in parts:ob.select_set(True)
 b.context.view_layer.objects.active=parts[0]
 b.ops.object.join()
 b.ops.object.transform_apply(location=True,rotation=True,scale=True)
 ob=b.context.object
 ob.name=name
 ob.data.name=name
 parts.clear()
