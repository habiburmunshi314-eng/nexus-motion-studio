import json,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'three'))
from plan_lab_job import build
from scene_route import resolve_route,route_world_key
from shard_contract import validate_manifests
from road_vehicle_contract import pose,render_row,validate_row,PIN,ASSET_SHA,ASSET_SHAS,verify_meta
class RoadVehicleTests(unittest.TestCase):
    def test_plain_script_drives_and_preserves_cut_clock(self):
        p,t,m=build('In daylight a modern car drives along a dry paved mountain road.')
        self.assertEqual(m['routes'],['road_vehicle','road_vehicle'])
        self.assertTrue(m['needs_vehicle']);self.assertFalse(m['needs_cast'])
        self.assertEqual(route_world_key(p[0]),route_world_key(p[1]))
        self.assertTrue(all(q['actor_profile'] is None and q['road_vehicle_mode']=='drive' for q in p))
        self.assertTrue(all(x['tevy'] for x in t))
        for edits in ({'wet':True},{'parked':True},{'road_vehicle_mode':'race'},{'crowd_count':1},{'light':'night'},{'actor_profile':{'id':'x'}}):
            with self.assertRaises(ValueError):resolve_route({**p[0],**edits},'mixed')
    def test_does_not_falsely_claim_driving_actors_or_bad_weather(self):
        for t in ('Subah baarish mein ek modern car pakki pahadi sadak par chalti hai.','Subah sookhi pakki pahadi sadak par driver modern car chalata hai.','Subah sookhi pakki pahadi sadak par do modern car chalti hai.'):
            with self.assertRaises(ValueError):build(t)
    def test_native_vehicle_contract(self):
        sha=ASSET_SHA;state={'frame':7,'position':[.1,.63,0], 'quaternion':[0,0,0,1],'speed':.22,'contacts':4,'wheels':[{'position':[1,.4,.7],'quaternion':[0,0,0,1],'rotation':-.2,'steering':0,'suspension':.18,'terrainGap':0,'contact':True} for _ in range(4)]}
        meta={'world':'w','vehicleSha':sha,'vehicleSource':PIN,'roadProbes':25,'continuationProbes':[.045]*10}
        res={'frame':7,'seed':1,'sha':sha,'world':'w','roadProbes':25,'continuationProbes':[.045]*10,'contacts':4,'position':[-2.05,.63,8.9],'speed':.22,'triangles':20000,'physical':state,'wheels':[{'id':i,'contact':True,'minGap':.0001,'samples':1700,'rotation':-.2} for i in range(4)]}
        row=render_row({'layout':1},7,res,meta);self.assertEqual(row['pose'],pose(state));validate_row(row,7)
        broken={**row,'tire_gaps':[0,0,0,.10]}
        with self.assertRaises(ValueError):validate_row(broken,7)
        with self.assertRaises(ValueError):render_row({'layout':1},7,{**res,'position':[0,0,0]},meta)
    def test_exact_two_builds_only(self):
        from prepare_road_vehicle import VERIFIED_SHAS
        self.assertEqual(VERIFIED_SHAS,ASSET_SHAS)
        self.assertEqual(ASSET_SHAS,frozenset((ASSET_SHA,'92d5e1b8768f5c36b2d72daf867ca59656b71b9cce8e8b1aedf6f8c5ec877a7e')))
        for sha in ASSET_SHAS:verify_meta({'vehicleSha':sha,'vehicleSource':PIN,'roadProbes':25,'continuationProbes':[.045]*10})
        with self.assertRaises(ValueError):verify_meta({'vehicleSha':'f'*64,'vehicleSource':PIN,'roadProbes':25,'continuationProbes':[.045]*10})
    def test_two_tiny_shards_reject_discontinuous_state(self):
        p,_,m=build('Subah sookhi pakki pahadi sadak par modern car chalti hai.',smoke_frames=2)
        first={'frame':0,'position':[-2.05,.63,9.01],'speed':.12,'contacts':4,'tire_gaps':[0]*4,'rotations':[0]*4,'pose':'f'*64}
        second={**first,'frame':1,'pose':'e'*64}
        def shard(start,row,previous):
            report={'shot':0,'global_start':start,'global_end':start+1,'route':'road_vehicle','world_offset':0,'world_frame_start':start,'world_frame_end':start+1,'actor':None,'vehicleSha':ASSET_SHA,'vehicleSource':PIN,'roadProbes':25,'continuationProbes':[.045]*10,'vehicle_rows':[row],'vehicle_previous_pose':previous}
            return {'plan_id':m['plan_id'],'backend':'mixed','status':'shard_rendered_lab','start':start,'end':start+1,'frames':1,'size':[1080,1920],'fps':30,'shots':[report]}
        a=shard(0,first,None);b=shard(1,second,'f'*64)
        self.assertEqual(len(validate_manifests(p,[a,b])),2)
        with self.assertRaises(ValueError):validate_manifests(p,[a,shard(1,second,'b'*64)])
if __name__=='__main__':unittest.main()
