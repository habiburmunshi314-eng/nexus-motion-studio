import copy,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'three'))
from plan_lab_job import build
from scene_route import validate_plan_routes,route_world_key
from shard_contract import segments

SCRIPT='Subah sookhe jungle mein ek aadmi jhukta hai, phir seedha khada hota hai, phir uchhalta hai.'
class StationaryRoute(unittest.TestCase):
 def test_automatic_stationary_three_beats(self):
  q,t,m=build(SCRIPT,textured_lead=True,textured_forest=True)
  self.assertEqual(m['routes'],['stationary']*3)
  self.assertTrue(m['needs_cast'])
  self.assertTrue(all(x['stationary_version']=='backdrop-v2' and x['ground_cover']=='curl-v1' and x.get('camera_version')=='director-v1' for x in q))
  self.assertEqual(q[0]['actor_profile']['appearance_version'],'clear-eyes-v1')
  from wardrobe_profiles import candidate
  self.assertNotEqual(candidate(q[0]['actor_profile'])['hair'],'short03')
  self.assertEqual(len({x['actor_profile']['id'] for x in q}),1)
  self.assertEqual(len({route_world_key(x) for x in q}),1)
  track=q[0]['stationary_track']
  self.assertEqual([x['action'] for x in track],['crouch','stand','jump'])
  self.assertTrue(all(x['stationary_track']==track and x['stationary_frames']==m['frames'] for x in q))
  self.assertGreaterEqual(track[1]['frame'],q[0]['frames'])
  self.assertGreaterEqual(track[2]['frame'],q[0]['frames']+q[1]['frames'])
  self.assertTrue(all(0<x['end']-x['start']<=30 for x in t))
  seg=list(segments(q,m['frames']-3,m['frames'],route_world_key))[0]
  self.assertEqual(seg['offset']+seg['start'],m['frames']-3)
 def test_explicit_negatives_rejected(self):
  for s in (SCRIPT.replace('sookhe','bheeghe'),SCRIPT.replace('uchhalta','daudta'),SCRIPT.replace('aadmi','ladka'),SCRIPT.replace('jhukta hai','jhukta nahi hai'),SCRIPT.replace('uchhalta hai','uchhalta hai aur chalta hai')):
   with self.subTest(s=s),self.assertRaises(ValueError):build(s,textured_lead=True,textured_forest=True)
  with self.assertRaises(ValueError):build(SCRIPT,3,textured_lead=True,textured_forest=True)
 def test_stationary_matrix_version_cannot_change_mid_story(self):
  q,_,_=build(SCRIPT,textured_lead=True,textured_forest=True)
  q[1]['stationary_version']='backdrop-v1'
  with self.assertRaises(ValueError):validate_plan_routes(q,'mixed')
 def test_director_version_cannot_change_mid_story(self):
  q,_,_=build(SCRIPT,textured_lead=True,textured_forest=True)
  q[1].pop('camera_version')
  with self.assertRaises(ValueError):validate_plan_routes(q,'mixed')
 def test_mutated_track_fails(self):
  q,_,_=build(SCRIPT,textured_lead=True,textured_forest=True)
  q[1]['stationary_track']=copy.deepcopy(q[1]['stationary_track']);q[1]['stationary_track'][1]['frame']+=1
  with self.assertRaises(ValueError):validate_plan_routes(q,'mixed')
 def test_join_requires_full_action_and_visibility_evidence(self):
  from shard_contract import plan_id,validate_manifests
  from shot_camera_contract import expected_camera
  q,t,m=build(SCRIPT,textured_lead=True,textured_forest=True)
  track=q[0]['stationary_track'];a,b,c=[r['frame'] for r in track]
  manifests=[]
  # Synthetic contract fixture only, not a physics or visual proof.
  for task in t:
   seg=list(segments(q,task['start'],task['end'],route_world_key))[0];lo,hi=task['start'],task['end']
   rows=[]
   for f in range(lo,hi):
    crouched=a<=f<b;airborne=c+5<=f<c+19
    camera=expected_camera(seg['q'],f-seg['offset'],[0,1.16,9],{'az':0,'el':0})
    rows.append(dict(camera=camera,frame=f,root=[0,.12+(.25 if airborne else 0),9],hip_y=.75 if crouched else 1.03,speed=0,crouch=.82 if crouched else 0,airborne=airborne,phase='AIRBORNE' if airborne else 'LANDING' if f==c+19 else 'GROUNDED',accepted=True if f>=c else None,min_gap=0,max_planted=0,max_correction=0,pose='c'*64))
   samples=[dict(world_frame=f,actorPixels=200,visiblePixels=200,ratio=1) for f in sorted({lo,(lo+hi)//2,hi-1})]
   report=dict(shot=seg['shot'],global_start=lo,global_end=hi,world_offset=seg['offset'],world_frame_start=lo,world_frame_end=hi,route='stationary',actor=q[0]['actor_profile']['id'],modelSha256='a'*64,wardrobeMode='textured_full_v1',modelDetail='high',outfit='male_casualsuit03',correctionLimit=min(.085,.075*q[0]['actor_profile']['height_m']/1.70),curlGrassBlades=260000,curlGrassGroundSamples=132,curlGrassGroundError=0,curlGrassMinClearance=.18,stationaryBackdropTrees=46,stationaryBackdropGrass=9000,backdropGroundSamples=18,backdropGroundError=.01,tevyTrees=120,tevyFerns=30,tevyAnchorError=0,tevyWindVertices=20000,tevyLODs=[1,1,1],stationary_rows=rows,stationary_previous_pose='c'*64 if lo else None,stationary_visibility_samples=samples)
   manifests.append(dict(plan_id=plan_id(q),start=lo,end=hi,frames=hi-lo,size=[1080,1920],fps=30,status='shard_rendered_lab',backend='mixed',shots=[report]))
  self.assertEqual(validate_manifests(q,manifests),manifests)
  for defect in ('visibility','missing_tick','missing_jump','recast','drift','pose_seam','camera_position','camera_offset'):
   bad=copy.deepcopy(manifests);r=bad[-1]['shots'][0]
   if defect=='visibility':r['stationary_visibility_samples'][0]['ratio']=.1
   elif defect=='missing_tick':r['stationary_rows'].pop()
   elif defect=='missing_jump':
    for mf in bad:
     for row in mf['shots'][0]['stationary_rows']:row['airborne']=False
   elif defect=='recast':r['modelSha256']='b'*64
   elif defect=='drift':r['stationary_rows'][-1]['root'][0]=.5
   elif defect=='pose_seam':r['stationary_previous_pose']='d'*64
   elif defect=='camera_position':r['stationary_rows'][0]['camera']['position'][0]+=.4
   elif defect=='camera_offset':r['stationary_rows'][0]['camera']['offset']['az']=12
   with self.subTest(defect=defect),self.assertRaises(ValueError):validate_manifests(q,bad)
 def test_landing_sfx_uses_actual_global_clock(self):
  from quality_render import stationary_landings
  q,_,_=build(SCRIPT,textured_lead=True,textured_forest=True)
  reports=[dict(route='stationary',shot=2,global_start=170,world_frame_start=170,stationary_rows=[dict(frame=f,phase='LANDING' if f>=172 else 'AIRBORNE') for f in range(170,175)]),dict(route='stationary',shot=2,global_start=175,world_frame_start=175,stationary_rows=[dict(frame=175,phase='LANDING')])]
  self.assertEqual(stationary_landings(q,reports),[172])

 def test_pose_signature_normalizes_negative_zero(self):
  from quality_render import pose_digest
  self.assertEqual(pose_digest([0]*105),pose_digest([-0.0]*105))
  with self.assertRaises(ValueError):pose_digest([float('nan')]*105)
