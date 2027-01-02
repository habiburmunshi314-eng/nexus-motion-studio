import sys,math,unittest,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'three'))
from plan_lab_job import build
from scene_route import resolve_route,route_world_key
from ferry_route_contract import SHA,SIZE,angle_q,verify_meta,validate_frame,verify_step,render_row
from shard_contract import validate_manifests
SCRIPT='Subah shaant samundari tat par car ferry chalti hai.'
class FerryTests(unittest.TestCase):
 def test_context(self):
  p,t,m=build(SCRIPT);self.assertEqual(m['routes'],['civilian_ferry']);self.assertTrue(all(a['end']-a['start']<=15 for a in t));self.assertFalse(m['needs_cast'])
  self.assertIsNone(p[0]['actor_profile']);self.assertEqual(p[0]['crowd_count'],0);self.assertEqual(route_world_key(p[0])[0],'civilian_ferry')
  self.assertEqual(build('A car ferry sails in calm coastal waters in daylight.')[2]['routes'],['civilian_ferry'])
  for txt in ['The Titanic car ferry sails in calm coastal waters in daylight.','A car ferry sails in calm coastal waters in daylight near Southampton.','A car ferry docks on calm coastal waters in daylight.','A car ferry sails in calm coastal waters at night.','A car ferry sails in calm coastal waters in daylight with passengers.','A car ferry sinks in calm coastal waters in daylight.','Two car ferries sail on calm coastal waters in daylight.','A car ferry sails in daylight on the lake.']:
   with self.subTest(txt=txt),self.assertRaises(ValueError):build(txt)
  for edit in [{'wet':True},{'light':'night'},{'ferry_group':-1},{'civilian_ferry':'unknown'},{'location':'forest'},{'frames':152},{'actor_profile':{'id':'driver'}}]:
   with self.subTest(edit=edit),self.assertRaises(ValueError):resolve_route({**p[0],**edit},'mixed')
 def test_actual_frame_boundary(self):
  p,_,m=build(SCRIPT,smoke_frames=2);q=p[0];meta={'sha':SHA,'sourceTriangles':52069,'size':SIZE,'wave_count':12,'significantHeight':.7,'actor':None,'seed':q['layout'],'world':f"calm-car-ferry-v1-{q['layout']}-0"};verify_meta(meta)
  def pose(k):
   t=k/60;ang={'propeller_L':math.pi*4.4*t,'propeller_R':-math.pi*4.4*t,'radar_scanner':math.pi*.8*t};qs={i:angle_q(v,1 if i=='radar_scanner' else 2) for i,v in ang.items()};qs.update({x:[0,0,0,1]for x in ('rudder_L','rudder_R','bow_visor','bow_ramp','stern_ramp')})
   return {'tick':k,'time':t,'z':-11+4.4*t,'heave':.03,'vy':0.,'support':[.03]*4,'target':.03,'normal':[0,1,0],'pose':[0,0,0,1],'angles':ang,'pivotQs':qs}
  r0,r1,r2=[pose(i)for i in range(3)]
  def row(f,steps):return render_row(q,f,{**meta,**steps[-1],'frame':f,'stepEvidence':steps,'triangles':220000,'errors':[.01]*4},meta)
  a,b=row(0,[r0]),row(1,[r1,r2]);verify_step(r0,r1)
  def shard(i,row,prev):
   r={'shot':0,'route':'civilian_ferry','global_start':i,'global_end':i+1,'world_offset':0,'world_frame_start':i,'world_frame_end':i+1,'actor':None,'ferry_meta':meta,'ferry_rows':[row],'ferry_previous_pose':prev}
   return {'plan_id':m['plan_id'],'backend':'mixed','status':'shard_rendered_lab','start':i,'end':i+1,'frames':1,'size':[1080,1920],'fps':30,'shots':[r]}
  self.assertEqual(len(validate_manifests(p,[shard(0,a,None),shard(1,b,a['pose'])])),2)
  with self.assertRaises(ValueError):validate_manifests(p,[shard(0,a,None),shard(1,b,'0'*64)])
  bad=copy.deepcopy(b);bad['steps'][0]['pivotQs']['propeller_L']=[0,0,0,1]
  with self.assertRaises(ValueError):validate_frame(bad,1)
  bad=copy.deepcopy(b);bad['waveErrors']=[.2]*4
  with self.assertRaises(ValueError):validate_frame(bad,1)
if __name__=='__main__':unittest.main()
