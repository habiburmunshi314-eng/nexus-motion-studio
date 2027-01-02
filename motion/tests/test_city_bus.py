import sys,math,unittest,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'three'))
from plan_lab_job import build
from scene_route import resolve_route,route_world_key
from city_bus_contract import SHA,VERSION,PINS,REST,STEERING_REST,mul,axis,verify_meta,validate_frame,verify_step,render_row
from shard_contract import validate_manifests
SCRIPT='Subah sookhi shaant shehri sadak par city bus chalti hai.'
class CityBusTests(unittest.TestCase):
 def test_context(self):
  p,t,m=build(SCRIPT)
  self.assertEqual(m['routes'],['city_bus'])
  self.assertTrue(all(a['end']-a['start']<=15 for a in t));self.assertFalse(m['needs_cast'])
  self.assertIsNone(p[0]['actor_profile']);self.assertEqual(p[0]['crowd_count'],0)
  self.assertEqual(route_world_key(p[0])[0],'city_bus')
  for txt in ['The city bus stops on the quiet dry city road in daylight.','The city bus drives on a quiet dry road at night.','The city bus drives on a quiet dry road in daylight with passengers.','The city bus drives on a busy dry road in daylight.','Subah sookhi shaant shehri sadak par city bus nahi chalti.','A city bus crashes on a dry quiet road in daylight.','A city bus drives on a wet quiet street in daylight.','Two city buses drive on a quiet dry street in daylight.']:
   with self.subTest(txt=txt),self.assertRaises(ValueError):build(txt)
  for edit in [{'wet':True},{'light':'night'},{'bus_group':-1},{'city_bus':'unknown'},{'location':'forest'},{'frames':152},{'actor_profile':{'id':'driver'}}]:
   with self.subTest(edit=edit),self.assertRaises(ValueError):resolve_route({**p[0],**edit},'mixed')
 def make_pose(self,tick,seed):
  R=48+seed%9;speed=6.4+(seed%5)*.14;t=tick/60;s=t*speed;theta=s/R
  root=[R*(1-math.cos(theta)),.08,R*math.sin(theta)];targets=[];ws=[]
  for id in ('FL','FR','RL','RR'):
   front=id.startswith('F');side=1 if id.endswith('L') else -1;lat=side*(1.03 if front else .905);long=5.5 if front else 0
   Rw=math.hypot(R-lat,long);steer=math.atan2(long,R-lat);arc=theta*Rw;angle=side*arc/.42
   x=root[0]+lat*math.cos(theta)+long*math.sin(theta);z=root[2]-lat*math.sin(theta)+long*math.cos(theta)
   targets.append({'id':id,'steer':steer,'x':x,'z':z,'spin':angle})
   ws.append({'id':id,'steer':steer,'arc':arc,'angle':angle,'sourceHub':[lat,.42,long],'hub':[x,.5,z],'sourceTreadRadius':.42,'treadVertices':50,'treadGap':0,'travel':0,'contact':[x,.08,z],'roadY':.08,'lateral':0.,'actualWheel':mul(REST[id],axis(0,angle)),'actualSteer':axis(1,steer) if front else None})
  sw=(targets[0]['steer']+targets[1]['steer'])*2
  return {'tick':tick,'t':t,'s':s,'theta':theta,'seed':seed,'turnR':R,'speed':speed,'sha':SHA,'version':VERSION,'sourceTriangles':36395,'sourceDimensions':[3.05,3.05,11.39],'heave':.08,'targetHeave':.08,'targetPitch':0.,'pitch':0.,'roll':0.,'vy':0.,'omega':0.,'position':root,'actualRoot':root,'actualQuaternion':axis(1,theta),'targets':targets,'wheels':ws,'actualSteeringWheel':mul(STEERING_REST,axis(1,sw)),'doorPoses':[{'name':k,'q':[0,0,0,1]} for k in ('door_front_a','door_front_b','door_mid','door_rear')]}
 def test_pose_and_shard(self):
  p,_,m=build(SCRIPT,smoke_frames=2);q=p[0]
  meta={'version':VERSION,'sourceTriangles':36395,'modelProvenance':{k:{'sha':r['sha256'],'triangles':r['triangles']}for k,r in PINS.items()},'actor':None,'seed':q['layout'],'world':f"quiet-city-bus-v1-{q['layout']}-0",'buildings':12,'trees':20,'lamps':16,'shelters':1}
  verify_meta(meta)
  r0,r1,r2=[self.make_pose(i,q['layout']) for i in range(3)]
  def row(f,steps):
   res={**meta,**steps[-1],'frame':f,'stepEvidence':steps,'triangles':336027,'pos':dict(zip(('x','y','z'),steps[-1]['position']))}
   return render_row(q,f,res,meta)
  row0,row1=row(0,[r0]),row(1,[r1,r2])
  validate_frame(row0,0);validate_frame(row1,1);verify_step(r0,r1)
  def shard(i,row,prev):
   r={'shot':0,'route':'city_bus','global_start':i,'global_end':i+1,'world_offset':0,'world_frame_start':i,'world_frame_end':i+1,'actor':None,'city_bus_meta':meta,'city_bus_rows':[row],'city_bus_previous_pose':prev}
   return {'plan_id':m['plan_id'],'backend':'mixed','status':'shard_rendered_lab','start':i,'end':i+1,'frames':1,'size':[1080,1920],'fps':30,'shots':[r]}
  a,b=shard(0,row0,None),shard(1,row1,row0['pose'])
  self.assertEqual(len(validate_manifests(p,[a,b])),2)
  with self.assertRaises(ValueError):validate_manifests(p,[a,shard(1,row1,'0'*64)])
  bad=copy.deepcopy(row1);bad['steps'][0]['wheels'][1]['actualWheel']=[0,0,0,1]
  with self.assertRaises(ValueError):validate_frame(bad,1)
  bad=copy.deepcopy(row1);bad['steps'][0]['wheels'][2]['treadGap']=.02
  with self.assertRaises(ValueError):validate_frame(bad,1)
  bad=copy.deepcopy(row1);bad['steps']=bad['steps'][1:]
  with self.assertRaises(ValueError):validate_frame(bad,1)
  with self.assertRaises(ValueError):verify_meta({**meta,'modelProvenance':{}})
if __name__=='__main__':unittest.main()
