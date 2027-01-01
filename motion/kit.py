import bpy as b,random as r,math,json
from math import pi,sin,cos
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
b.ops.wm.read_factory_settings(use_empty=True)
r.seed(32)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=24
s.cycles.max_bounces=4
s.cycles.use_denoising=False
s.render.resolution_x=1080
s.render.resolution_y=1920
s.render.resolution_percentage=100
s.world=b.data.worlds.new('night')
s.world.color=(.014,.026,.06)
s.view_settings.look='AgX - Medium High Contrast'
def mat(c,metal=0,wood=False):
 m=b.data.materials.new('finish');m.use_nodes=True
 n=m.node_tree.nodes;p=n.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*c,1)
 p.inputs['Metallic'].default_value=metal
 p.inputs['Roughness'].default_value=.34
 if wood:
  link=m.node_tree.links.new
  t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=6
  v=n.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=(1,30,10)
  link(n.new('ShaderNodeTexCoord').outputs['Generated'],v.inputs[0]);link(v.outputs[0],t.inputs[0])
  a=n.new('ShaderNodeValToRGB')
  for i,k in enumerate([.28,1.45]):
   e=a.color_ramp.elements[i];e.position=.31+i*.38;e.color=(*(x*k for x in c),1)
  link(t.outputs[0],a.inputs[0]);link(a.outputs[0],p.inputs[0])
 return m
oak=mat((.22,.068,.021),0,True);dark=mat((.033,.015,.009));gold=mat((.94,.54,.15),.68);paper=mat((.89,.68,.39));ink=mat((.012,.032,.04));red=mat((.28,.009,.018))
palette=[red,ink,mat((.025,.105,.071)),mat((.12,.034,.012)),mat((.044,.063,.14))]
def obj(m,e=0):
 a=b.context.object;a.data.materials.append(m)
 if e:
  mod=a.modifiers.new('edge','BEVEL');mod.width=e;mod.segments=3
 return a
def box(x,y,z,w,d,h,m,e=.003):
 mesh=b.data.meshes.new("solid")
 mesh.from_pydata([(i*w/2,j*d/2,k*h/2) for k in [-1,1] for j in [-1,1] for i in [-1,1]],[],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)])
 a=b.data.objects.new("solid",mesh);s.collection.objects.link(a);a.location=(x,y,z);mesh.materials.append(m)
 if e:
  mod=a.modifiers.new("edge","BEVEL");mod.width=e;mod.segments=3
 return a
def disk(x,y,z,R,h,m,u=0):
 b.ops.mesh.primitive_cylinder_add(vertices=96,radius=R,depth=h,location=(x,y,z),rotation=(u,0,0));return obj(m,.002)
def label(txt,x,y,z,size,m,u=0):
 b.ops.object.text_add(location=(x,y,z),rotation=(u,0,0));a=obj(m);f=a.data;f.body=txt;f.align_x='CENTER';f.align_y='CENTER';f.size=size;f.extrude=.0005;f.space_character=1.18
s.cycles.samples=16
def light(pos,power,color,size,target=None):
 b.ops.object.light_add(type='AREA' if target else 'POINT',location=pos);l=b.context.object;l.data.energy=power;l.data.color=color
 if target:l.data.size=size;l.rotation_euler=(Vector(target)-l.location).to_track_quat('-Z','Y').to_euler()
 else:l.data.shadow_soft_size=size
def lit(c,e):
 m=mat(c);p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=e;return m
def shoot(name,pos,aim,lens):
 b.ops.object.camera_add(location=pos);s.camera=c=b.context.object
 c.rotation_euler=(Vector(aim)-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=lens
 c.data.dof.use_dof=True;c.data.dof.focus_distance=(Vector(aim)-c.location).length;c.data.dof.aperture_fstop=4
 s.render.filepath=name+'.png';b.ops.render.render(write_still=True)
