from pathlib import Path
import copy,json,sys,unittest
ROOT=Path(__file__).resolve().parent
THREE=ROOT.parent/'three' if (ROOT.parent/'three'/'rocketbox_contract.py').exists() else ROOT
sys.path.insert(0,str(THREE))
from rocketbox_contract import (PINS,eligible,choose_actor,allocate_distinct_batch,assign_story_assets,generic_gesture,validate_story_identity,validate_meta,validate_row,validate_compact_row,pose_digest)
F=json.loads((THREE/'rocketbox_contract_fixture.json').read_text())
class TestRocketbox(unittest.TestCase):
    def test_explicit_and_no_false_matches(self):
        self.assertEqual(generic_gesture('In a dry forest in daylight, an adult man waves.'),'wave')
        self.assertEqual(generic_gesture('Subah sookhe jungle mein ek mahila haath hilati hai.'),'wave')
        self.assertEqual(generic_gesture('In a dry forest in daylight, an adult woman makes conversational hand gestures.'),'talk')
        for x in ['Ocean waves crash in the forest','In a dry forest in daylight, a child waves','In a dry forest in daylight, a named hero waves','In a wet forest in daylight, an adult man waves','In a dry forest in daylight, an adult man waves and runs','In a dry forest at night, an adult man waves']:
            self.assertIsNone(generic_gesture(x),x)
    def test_cast_batch_and_identity(self):
        req=[dict(story_key=f'script{i}',actor_id=f'{i+1:016x}',clip='wave') for i in range(5)]
        alloc=allocate_distinct_batch(req);self.assertEqual(len(set(alloc.values())),5);self.assertEqual(alloc,allocate_distinct_batch(list(reversed(req))))
        with self.assertRaises(ValueError):allocate_distinct_batch([dict(x,sex='male') for x in req])
        a=choose_actor(story_key='abc',actor_id='aabbccddeeff0011',clip='wave',sex='male')
        self.assertEqual(a,choose_actor(story_key='abc',actor_id='aabbccddeeff0011',clip='talk',sex='male'))
        q=copy.deepcopy(F['q']);q.pop('rocketbox_version');q.pop('rocketbox_asset');q['frames']=43;q['rocketbox_frames']=86
        p=assign_story_assets([q,{**q,'start':43}],story_key='abc')
        self.assertEqual(p[0]['rocketbox_asset'],p[1]['rocketbox_asset'])
        self.assertEqual(p[0]['rocketbox_group'],p[1]['rocketbox_group'])
        with self.assertRaises(ValueError):assign_story_assets([q,{**q,'rocketbox_clip':None}],story_key='abc')
        with self.assertRaises(ValueError):validate_story_identity([p[0],{**p[1],'rocketbox_asset':next(x for x in PINS['models'] if x!=p[0]['rocketbox_asset'])}])
    def test_native_actual_fixture(self):
        q,meta,res=F['q'],F['meta'],F['res'];self.assertTrue(eligible(q));validate_meta(q,meta)
        i=res['rocketbox']['frame'];r=validate_row(q,i,0,res,meta);self.assertEqual(r['pose'],pose_digest(res['pose']));self.assertEqual(validate_compact_row(q,i,0,r,meta),r)
        for path,bad in [('actor','changed'),('modelSha256','0'*64),('animSha256','0'*64),('triangles',0)]:
            x=copy.deepcopy(res);x[path]=bad
            with self.assertRaises(ValueError):validate_row(q,i,0,x,meta)
        x=copy.deepcopy(res);x['rocketbox']['proofSummary']['ticks']-=1
        with self.assertRaises(ValueError):validate_row(q,i,0,x,meta)
        x=copy.deepcopy(res);x['rocketbox']['sole']['left']['minGap']=.1
        with self.assertRaises(ValueError):validate_row(q,i,0,x,meta)
        x=copy.deepcopy(r);x['poseValues'][0]+=1
        with self.assertRaises(ValueError):validate_compact_row(q,i,0,x,meta)
        x=copy.deepcopy(res);x['cameraProof']['maxBoneX']=.96
        with self.assertRaises(ValueError):validate_row(q,i,0,x,meta)
    def test_reject_unsupported_route(self):
        q=F['q']
        for field,value in [('wet',True),('light','night'),('crowd_count',1),('gait','walk'),('textured_lead',True),('tevy_forest',True),('rocketbox_frames',999),('rocketbox_clip','run'),('rocketbox_asset','not_pinned')]:
            self.assertFalse(eligible({**q,field:value}),field)
if __name__=='__main__':unittest.main()
