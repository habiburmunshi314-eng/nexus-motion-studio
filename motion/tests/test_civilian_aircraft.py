import sys,math,unittest,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'three'))
from plan_lab_job import build
from scene_route import resolve_route,route_world_key
from turboprop_contract import SHA,VERSION,REST,DOORS,CONTROLS,mul,axis,digest,verify_meta,validate_frame,verify_step,render_row
from shard_contract import validate_manifests
SCRIPT='Subah pahaadi samundari tat par regional turboprop udta hai.'
class AircraftTests(unittest.TestCase):
 def test_context(self):
  p,t,m=build(SCRIPT)
  self.assertEqual(m['routes'],['civilian_aircraft'])
  self.assertTrue(all(a['end']-a['start']<=15 for a in t));self.assertFalse(m['needs_cast'])
  self.assertIsNone(p[0]['actor_profile']);self.assertEqual(p[0]['crowd_count'],0)
  self.assertEqual(route_world_key(p[0])[0],'civilian_aircraft')
  for txt in ['A regional turboprop lands at a mountain coastal airport in daylight.','A regional turboprop flies over a mountain coast at night.','A regional turboprop flies over a mountain coast in daylight with passengers.','A regional turboprop flies over a mountain coast in a storm in daylight.','Subah pahaadi samundari tat par regional turboprop nahi udta hai.','A regional turboprop crashes over the mountain coast in daylight.','A regional turboprop flies in daylight over a city.']:
   with self.subTest(txt=txt),self.assertRaises(ValueError):build(txt)
  for edit in [{'wet':True},{'light':'night'},{'aircraft_group':-1},{'civilian_aircraft':'unknown'},{'location':'city'},{'frames':152},{'actor_profile':{'id':'person'}}]:
   with self.subTest(edit=edit),self.assertRaises(ValueError):resolve_route({**p[0],**edit},'mixed')
 def make_pose(self,tick):
  speed=92;theta=(.4+tick*.75)%(math.pi*2);yaw=.1;bank=.022;pitch=.009
  controls={'propeller_L':theta,'propeller_R':-theta,'aileron_L':.02,'aileron_R':.02,'elevator_L':.01,'elevator_R':-.01,'rudder':.005}
  actual={k:mul(REST[k],axis(2 if k.startswith('propeller_') else 0,controls[k])) for k in CONTROLS}
  return {'tick':tick,'t':tick/60,'x':0.,'y':1450.,'z':-340+tick*speed/60,'speed':speed,'yaw':yaw,'bank':bank,'pitch':pitch,'controls':controls,'actual':actual,'axisErrors':{k:0 for k in CONTROLS},'sourceSize':[27.24513,8.0599,27.25],'maxPivotDelta':0.,'quaternion':mul(mul(axis(1,yaw),axis(0,pitch)),axis(2,bank)),'position':[0.,1450.,-340+tick*speed/60],'sha':SHA,'version':VERSION,'triangles':64325,'visibleCruiseGear':False,'sourceDoorQuaternions':{k:REST[k] for k in DOORS}}
 def test_pose_and_shard_contract(self):
  p,_,m=build(SCRIPT,smoke_frames=2);q=p[0];meta={'sha':SHA,'aircraftVersion':VERSION,'triangles':64325,'actor':None,'seed':q['layout'],'world':f"regional-turboprop-v1-{q['layout']}-0"}
  verify_meta(meta)
  r0,r1,r2=[self.make_pose(i) for i in range(3)]
  def row(f,steps):
   res={**steps[-1],'frame':f,'seed':q['layout'],'world':meta['world'],'actor':None,'stepEvidence':steps,'actualGroundRay':True,'worldClearance':1100.,'cameraClearance':1101.,'renderTriangles':247328,'pos':{k:steps[-1][k] for k in ('x','y','z')}}
   return render_row(q,f,res,meta)
  row0,row1=row(0,[r0]),row(1,[r1,r2])
  validate_frame(row0,0);validate_frame(row1,1);verify_step(r0,r1)
  def shard(i,row,prev):
   r={'shot':0,'route':'civilian_aircraft','global_start':i,'global_end':i+1,'world_offset':0,'world_frame_start':i,'world_frame_end':i+1,'actor':None,'aircraft_meta':meta,'aircraft_rows':[row],'aircraft_previous_pose':prev}
   return {'plan_id':m['plan_id'],'backend':'mixed','status':'shard_rendered_lab','start':i,'end':i+1,'frames':1,'size':[1080,1920],'fps':30,'shots':[r]}
  a,b=shard(0,row0,None),shard(1,row1,row0['pose'])
  self.assertEqual(len(validate_manifests(p,[a,b])),2)
  with self.assertRaises(ValueError):validate_manifests(p,[a,shard(1,row1,'0'*64)])
  bad=copy.deepcopy(row1);bad['steps'][0]['actual']['aileron_L']=[0,0,0,1]
  with self.assertRaises(ValueError):validate_frame(bad,1)
  bad=copy.deepcopy(row1);bad['steps']=bad['steps'][1:]
  with self.assertRaises(ValueError):validate_frame(bad,1)
  with self.assertRaises(ValueError):verify_meta({**meta,'sha':'a'*64})
if __name__=='__main__':unittest.main()
