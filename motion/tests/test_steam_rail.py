import sys,math,unittest,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'three'))
from plan_lab_job import build
from scene_route import resolve_route,route_world_key
from rail_contract import pose,native_pose,validate_frame,validate_step,verify_meta,verify_rig_mesh,PINS,RADII,WHEEL_NAMES,WHEEL_Z
from shard_contract import validate_manifests
class SteamRailTests(unittest.TestCase):
 def test_script_context(self):
  text='Subah pahaadi ghati mein bhaap ki train chalti hai.'
  p,t,m=build(text);self.assertEqual(m['routes'],['steam_rail']);self.assertTrue(all(a['tevy'] and a['end']-a['start']<=12 for a in t))
  self.assertIsNone(p[0]['actor_profile']);self.assertEqual(p[0]['crowd_count'],0)
  self.assertEqual(route_world_key(p[0])[0],'steam_rail')
  for txt in ['A person watches a mountain steam train in daylight.','A mountain steam train moves at night.','Daylight mountain steam train crashes.','Mountain steam train rolls without passengers in daylight.','Subah pahaadi ghati mein bhaap ki train nahi chalti hai.','Daylight steam train rolls through a mountain tunnel.','Daylight mountain steam train rolls in rain.']:
   with self.subTest(txt=txt),self.assertRaises(ValueError):build(txt)
  for edit in [{'wet':True},{'parked':True},{'light':'night'},{'steam_rail':'unverified'},{'location':'city'},{'actor_profile':{'id':'x'}},{'rail_group':-1},{'frames':152}]:
   with self.subTest(edit=edit),self.assertRaises(ValueError):resolve_route({**p[0],**edit},'mixed')
 def row(self,t,p=None):
  speed=4 if t==0 else p['speed'];dist=0 if t==0 else p['distance'];pull=84000;res=.003*180000*9.81+20*speed**2
  if t:speed+=(pull-res)/180000/60;dist+=speed/60
  theta=dist/.94
  wheels=[{'name':name,'center':[0,.636+r,dist-10+z],'angle':dist/r,'radius':r,'treadGap':0} for name,r,z in zip(WHEEL_NAMES,RADII,WHEEL_Z)]
  rods=[]
  for side in ('L','R'):
   dy=-.233345;dz=.233345 if side=='L' else -.233345
   yy=dy*math.cos(theta)-dz*math.sin(theta);zz=dy*math.sin(theta)+dz*math.cos(theta)
   bz=3.1259799 if side=='L' else 2.65928936
   L=math.hypot(bz-(-.8+dz),dy);pin=-.8+zz;cross=pin+math.sqrt(L*L-yy*yy)
   ang=math.atan2(yy,cross-pin)-math.atan2(dy,bz-(-.8+dz))
   rods.append({'side':side,'length':L,'actual':L,'cross':cross,'pinError':0,'meshCross':cross,'meshAngle':ang,'meshCouplingDelta':[yy-dy,zz-dz]})
  return {'tick':t,'time':t/60,'speed':speed,'distance':dist,'pull':pull,'resistance':res,'theta':theta,'wheels':wheels,'rod':rods}
 def test_actual_ticks_and_join(self):
  p,_,m=build('Subah pahaadi ghati mein bhaap ki train chalti hai.',smoke_frames=2);q=p[0];meta={'pins':PINS,'actor':None,'seed':q['layout'],'world':'steam-rail-v1-'+str(q['layout'])+'-0','offset':-11.474257564544677,'railProbes':[{'x':x,'z':z,'y':.63600286} for x in (-.75,.75) for z in (-19.5,-13,-5,2.4,11.8,21.3,29)],'treeMetrics':{'tevyTrees':130,'tevyAnchorError':.025,'tevyWindVertices':200000,'tevyLODs':[4,67,59]}}
  verify_meta(meta)
  r0=self.row(0);r1=self.row(1,r0);r2=self.row(2,r1)
  row0={'frame':0,'steps':[r0],'pose':native_pose(r0)};row1={'frame':1,'steps':[r1,r2],'pose':native_pose(r2)}
  validate_frame(row0,0);validate_frame(row1,1);validate_step(r0,r1)
  def shard(i,row,prev):
   r={'shot':0,'route':'steam_rail','global_start':i,'global_end':i+1,'world_offset':0,'world_frame_start':i,'world_frame_end':i+1,'actor':None,'steam_meta':meta,'steam_rows':[row],'steam_previous_pose':prev}
   return {'plan_id':m['plan_id'],'backend':'mixed','status':'shard_rendered_lab','start':i,'end':i+1,'frames':1,'size':[1080,1920],'fps':30,'shots':[r]}
  a,b=shard(0,row0,None),shard(1,row1,row0['pose'])
  self.assertEqual(len(validate_manifests(p,[a,b])),2)
  with self.assertRaises(ValueError):validate_manifests(p,[a,shard(1,row1,'0'*64)])
  bad=copy.deepcopy(row1);bad['steps'][0]['rod'][1]['meshAngle']+=.01
  with self.assertRaises(ValueError):validate_frame(bad,1)
  bad=copy.deepcopy(row1);bad['steps'][1]['wheels'][0]['center'][2]+=.01
  with self.assertRaises(ValueError):validate_frame(bad,1)
  bad=copy.deepcopy(row1);bad['steps']=bad['steps'][1:]
  with self.assertRaises(ValueError):validate_frame(bad,1)
  with self.assertRaises(ValueError):verify_meta({**meta,'pins':[]})
if __name__=='__main__':unittest.main()
