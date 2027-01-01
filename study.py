import bpy as b,random as r,math,json
from math import pi,sin,cos
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
b.ops.wm.read_factory_settings(use_empty=True)
r.seed(32)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=18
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
box(0,0,-.065,3,1.7,.13,oak,.018).name="desk"
box(0,1.8,1,5,.12,4,dark)
for j in range(4):
 z=.025+j*.52
 box(0,1.45,z-.025,4,.55,.05,oak)
 x=-1.6
 while x<1.55:
  w=r.uniform(.057,.116);h=r.uniform(.29,.45)
  box(x+w/2,1.46,z+h/2,w-.003,.33,h,r.choice(palette))
  for k in [.045,h-.067,h-.045]:box(x+w/2,1.294,z+k,w-.007,.003,.006,gold,0)
  x+=w
for x in [-1,0,1]:box(x,1.19,1,.075,.12,2,oak)
# clock feet, housing, stepped bezel
for x in [-.255,.255]:disk(x,.36,.05,.056,.1,gold).name="footL" if x<0 else "footR"
Z=.414
for rad,y,d,m in [(.405,.36,.18,dark),(.394,.262,.02,gold),(.374,.245,.015,ink),(.356,.231,.015,gold),(.346,.219,.01,paper)]:
 disk(0,y,Z,rad,d,m,pi/2)
for i in range(60):
 a=i*pi/30
 box(.323*sin(a),.212,Z+.323*cos(a),.006,.003,.029 if i%5==0 else .01,ink,0).rotation_euler.y=a
 if i%5==0:label(str(i//5 or 12),.274*sin(a),.209,Z+.274*cos(a),.052,ink,pi/2)
label('MERIDIAN',0,.209,Z+.12,.023,ink,pi/2)
label('1897',0,.209,Z-.119,.02,ink,pi/2)
# clothbound volume
for z in [.009,.085]:box(0,-.36,z,.58,.696,.018,red,.006).name="volume" if z<.02 else "cover"
box(0,-.36,.047,.56,.68,.058,paper)
box(-.282,-.36,.047,.016,.69,.072,red)
for k in [.245,.256]:
 for sign in [-1,1]:
  box(sign*k,-.36,.095,.002,.6,.001,gold,0)
  box(0,-.36+sign*.3,.095,2*k,.002,.001,gold,0)
label('THE',0,-.19,.096,.038,gold)
label('TIME LOOP',0,-.285,.096,.064,gold)
for i in range(24):
 a=i*pi/12
 box(.09*sin(a),-.49+.09*cos(a),.096,.004,.04,.001,gold,0).rotation_euler.z=-a
for rad in [.065,.118]:
 b.ops.mesh.primitive_torus_add(major_radius=rad,minor_radius=.002,location=(0,-.49,.096));obj(gold)
# brass candlestick
for rad,z,h,m in [(.119,0,.025,gold),(.071,.025,.04,gold),(.028,.065,.118,gold),(.066,.183,.036,gold),(.046,.219,.26,paper),(.003,.479,.021,dark)]:disk(-.565,.045,z+h/2,rad,h,m).name="candle" if z==0 else "stem"
flame=mat((1,.3,.02));p=flame.node_tree.nodes.get('Principled BSDF');p.inputs['Emission Color'].default_value=(1,.28,.024,1);p.inputs['Emission Strength'].default_value=12
b.ops.mesh.primitive_uv_sphere_add(location=(-.565,.045,.531));obj(flame).scale=(.017,.017,.045)
for j in range(3):
 for z,h,m in [(0,.012,ink),(.012,.079,paper),(.091,.012,ink)]:box(.66,.04,.103*j+z+h/2,.38,.56,h,m).name="stack" if j==z==0 else "stackLayer"
def light(pos,power,color,size,kind='AREA'):
 b.ops.object.light_add(type=kind,location=pos);l=b.context.object;l.data.energy=power;l.data.color=color
 if kind=='AREA':l.data.size=size;l.rotation_euler=(Vector((0,0,.3))-l.location).to_track_quat('-Z','Y').to_euler()
 else:l.data.shadow_soft_size=size
light((-.534,.01,.54),15,(1,.37,.072),.052,'POINT')
light((-.95,-.7,1.6),55,(1,.57,.27),1)
light((1.2,.81,1.55),82,(.22,.54,1),.8)
b.ops.object.camera_add(location=(.13,-2.12,1.36));s.camera=c=b.context.object
c.rotation_euler=(Vector((0,0,.32))-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=44
c.data.dof.use_dof=True;c.data.dof.focus_distance=2.42;c.data.dof.aperture_fstop=3.5
b.context.view_layer.update()
def proj(x,z):
 v=world_to_camera_view(s,c,Vector((x,.2,Z+z)));return [1080*v.x,1920*(1-v.y)]
json.dump([proj(x,z) for x,z in [(-.35,.35),(.35,.35),(.35,-.35),(-.35,-.35)]],open('face.json','w'))
import sys,os
sys.path.insert(0,os.getcwd())
import contacts
contacts.check(s)
if "--check" in sys.argv: sys.exit(0)
s.render.filepath='plate.png';b.ops.render.render(write_still=True)
