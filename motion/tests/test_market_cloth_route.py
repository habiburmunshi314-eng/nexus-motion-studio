"""Fast planner and manifest contract unit tests; actual visual proof separate."""
import copy,json,pathlib,sys,unittest
HERE=pathlib.Path(__file__).resolve().parents[1]/'three'
if HERE.is_dir():sys.path.insert(0,str(HERE))
from plan_lab_job import build
from scene_route import resolve_route
from market_cloth_selector import market_cloth_roles,market_eligible
from market_cloth_contract import verify_meta,verify_pose
from shard_contract import validate_manifests
class MarketClothTests(unittest.TestCase):
    def test_role_planner_and_legacy(self):
        for text,roles in [('Imagined empty medieval market awnings sway in daylight.',['awning']),
                           ('Imagined empty medieval market awnings and banners in daylight.',['awning','banner']),
                           ('Kalpanik khaali purane bazaar ke shamiyane din mein hain.',['awning']),
                           ('Kalpanik khaali purane bazaar mein banner din mein latakta hai.',['banner'])]:
            p,r,m=build(text,smoke_frames=1)
            self.assertEqual(m['routes'],['market_cloth'])
            self.assertEqual(p[0]['market_cloth_roles'],roles)
            self.assertTrue(market_eligible(p[0]))
            self.assertIs(p[0]['actor_profile'],None)
            self.assertEqual(p[0]['crowd_count'],0)
            self.assertIs(r[0]['tevy'],True)
        p,_,m=build('A fictional empty medieval town street at morning.',smoke_frames=1)
        self.assertEqual(m['routes'],['historical'])
        self.assertNotIn('market_cloth_route',p[0])
    def test_context_rejects(self):
        for text in ['Crowd in imagined empty medieval market under awnings in daylight.',
                     'Imagined empty medieval market awnings sway at night.',
                     'Imagined empty medieval market awnings and curtains sway in daylight.',
                     'Imagined empty medieval market has no awnings in daylight.',
                     'Rain falls. Imagined empty medieval market awnings sway in daylight.']:
            with self.assertRaises(ValueError):build(text,smoke_frames=1)
        p,_,_=build('Imagined empty medieval market awnings sway in daylight.',smoke_frames=1)
        with self.assertRaises(ValueError):resolve_route({**p[0],'actor_profile':{'id':'x'}},'mixed')
        with self.assertRaises(ValueError):resolve_route({**p[0],'crowd_count':4},'mixed')
        with self.assertRaises(ValueError):resolve_route({**p[0],'waterfall_route':'unrelated'},'mixed')
    def test_shard_manifest_boundary_and_collision_failure(self):
        p,_,m=build('Imagined empty medieval market awnings sway in daylight.',smoke_frames=2);q=p[0];seed=q['layout']
        # Synthetic contract fixture only; the real renderer proof validates its state separately.
        meta={'world':json.dumps([q['market_cloth_route'],seed,['awning']],separators=(',',':')),'actor':None,'townSeed':seed,'townHouses':8,'townProps':4,'clothRoles':['awning'],'checks':{'footprints':32,'maxDoorError':0,'minHouseGap':1.0,'barrelError':0},'marketStalls':[
            {'index':i,'role':'awning','kind':'pottery','clothVertices':119,'clothTriangles':192,'canopyFixed':True,'position':[2.49,1.109,-10.0-i*5],'staticBounds':{'min':[1.7,1.10,-11.0-i*5],'max':[3.1,3.9,-9.0-i*5]},'staticGap':.2,'minLaneStatic':1.7,'feet':[{'point':[2.49,1.109,-10.0],'error':0}]*4,'loops':[{'tetherGap':0,'beamGap':0}]*9}
            for i in range(4)]}
        verify_meta(q,meta)
        def row(f):
            return {'frame':f,'pose':str(f+1)*64,'metrics':{'tick':f*4,'stalls':[{'index':i,'role':'awning','ticks':f*4+1,'collisionCount':0,'pinError':0,'geometryError':1e-7,'minLane':1.6,'minGround':1.99,'minOtherGap':.15,'minCanopyFree':.05,'maxStretch':.01,'maxZRange':.2,'minStaticGap':.05,'triangleTests':0} for i in range(4)]}}
        a,b=row(0),row(1)
        def shard(i,r,prev):
            report={'shot':0,'global_start':i,'global_end':i+1,'route':'market_cloth','world_offset':0,'world_frame_start':i,'world_frame_end':i+1,'actor':None,'market_meta':meta,'market_rows':[r],'market_previous_pose':prev}
            return {'plan_id':m['plan_id'],'backend':'mixed','status':'shard_rendered_lab','start':i,'end':i+1,'frames':1,'size':[1080,1920],'fps':30,'shots':[report]}
        self.assertEqual(len(validate_manifests(p,[shard(0,a,None),shard(1,b,a['pose'])])),2)
        with self.assertRaises(ValueError):validate_manifests(p,[shard(0,a,None),shard(1,b,'f'*64)])
        bad=copy.deepcopy(b);bad['metrics']['stalls'][0]['collisionCount']=1
        with self.assertRaises(ValueError):verify_pose(q,1,bad)
        bad=copy.deepcopy(meta);bad['marketStalls'][0]['loops'][0]['beamGap']=.5
        with self.assertRaises(ValueError):verify_meta(q,bad)
if __name__=='__main__':unittest.main()
