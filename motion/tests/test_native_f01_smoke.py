"""Synthetic audit mutation fixtures only: neither actual mesh nor visual evidence."""
import copy
import math
import statistics
import tempfile
import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from three import representative_native_female_approach as f

def synthetic_fixture():
    """Shape valid for checking the independent accounting, not render proof."""
    rows=[];seams=[];stage_groups={}
    for i in range(152):
        label,clip,lo,sf0=f.stage_at(i);sf=sf0+i-lo
        yaw=0 if i<=81 else (i-81)/70*math.pi/2
        hip=[0,.9,-2.4+min(i,81)*1.422/81]
        slip=[.001]* (0 if i==0 else 68+(i<=119))
        lift,side=f.expected_ik(clip,sf)
        ik={'lift':lift,'targetError':0,'lengthError':0,'orientationError':0}
        if side:ik['side']=side
        c={'phase':'contact','contactVertices':7,'samples':100,'minGap':0,'minPoint':[0,0,0],'groundPoint':[0,0,0]}
        x={'frame':i,'name':'Female_Adult_01','stage':label,'sourceClip':clip,'sourceFrame':sf,'stageYaw':0,'headingYaw':yaw,'pelvisHeading':[math.sin(yaw),0,math.cos(yaw)],'hip':hip,'position':[0,0,hip[2]],'pose':[0]*567,
           'hard':0,'minY':0,'maxX':.3,'screen':{'count':5563,'minX':-.2,'maxX':.2,'minY':-.5,'maxY':.5},'bounds':{'min':[-.3,0,-.5],'max':[.3,1.7,.5]},'camera':[1,1.47,1],
           'contact':{'left':copy.deepcopy(c),'right':copy.deepcopy(c)},'supportCount':2,'slipDistances':slip,'slipSamples':len(slip),'slipMax':max(slip,default=0),'slipMedian':statistics.median(slip) if slip else 0,
           'step':math.dist(rows[-1]['hip'],hip) if i else 0,'stepCorrection':[0,0],'correction':0,'ik':ik}
        if i in (29,82):
            s={'from':f.stage_at(i-1)[0],'to':label,'at':i,'quantization':1000000,'beforePose':[0]*560,'sourceStartPose':[0]*560,'maxPoint':0,'maxAngle':0,'rootGap':0};seams.append(s);x['seam']=s
        rows.append(x);stage_groups.setdefault(label,[]).append(x)
    slips=[v for x in rows for v in x['slipDistances']]
    stage_stats={}
    for label,group in stage_groups.items():
        sv=[v for x in group for v in x['slipDistances']]
        stage_stats[label]={'ticks':len(group),'slipSamples':len(sv),'minContactVertices':14,'maxSlip':max(sv,default=0),'slipP95':f.pct(sv),'maxStep':max(x['step'] for x in group),'maxHorizontalCorrection':0,'maxGroundCorrection':0}
    meta={'q':copy.deepcopy(f.Q),'actualMeshTicks':152,'obstacleBoxesTotal':9000,'nearObstacleBoxes':20,
          'world':{'trees':48,'treeTriangles':317298,'grassClusters':8500,'terrainMeshes':3,'environment':'woodland-clearing-v1','license':'CC0','backgroundDepth':'woodland-backdrop-v1','backgroundTrees':100,'backgroundTreeTriangles':194200,'backgroundTreeRays':100,'backgroundTreeAnchorError':0,'backgroundNearest':43,'backgroundHillVertices':2718,'backgroundHillTriangles':5100,'backgroundSourceSha':'56a64a57948d13d22ed859bcee0ce5e284159a069942d2ea0e3f0d2169a41a8b','backgroundNoCastShadow':True},
          'meta':{'triangles':8732,'bones':80,'sourceVersion':f.Q['rocketbox_version'],'sourceClip':f.Q['rocketbox_clip'],'maxFrames':152,'ticks':152,'stageEnds':[28,81,151],'skinned':1,'soleSamples':{'left':100,'right':100},'seams':seams,'slipSamples':len(slips),'maxSlip':max(slips),'slipP95':f.pct(slips),'minContacts':14,'maxStep':max(x['step']for x in rows),'anchor':[0,0,rows[-1]['hip'][2]],'stages':stage_stats}}
    return {'meta':meta,'rows':rows,'seek':[copy.deepcopy(rows[n])for n in f.SEEKS]}

class SmokeAudit(unittest.TestCase):
    def setUp(self):self.data=synthetic_fixture()
    def mutate(self,fn):
        fn(self.data)
        # Keep seek data consistent for independent route mutations.
        self.data['seek']=[copy.deepcopy(self.data['rows'][n])for n in f.SEEKS if n<len(self.data['rows'])]
        with self.assertRaises(ValueError):f.audit_rows(self.data)
    def test_structural_fixture_only(self):
        p=f.audit_rows(self.data)
        self.assertEqual(p['allNativeTicks'],152)
        self.assertEqual(p['actualSeeks'],6)
        self.assertFalse(p['sameCanonicalAsPrior'])
        self.assertFalse(p['liveRouteAuthorized'])
    def test_wrong_actor(self):self.mutate(lambda d:d['meta']['q']['actor_profile'].update(id='another'))
    def test_wrong_clock(self):self.mutate(lambda d:d['rows'][29].update(sourceFrame=0))
    def test_missing_tick(self):self.mutate(lambda d:d['rows'].pop())
    def test_seek_mismatch(self):
        self.data['seek'][0]['hard']=1
        with self.assertRaises(ValueError):f.audit_rows(self.data)
    def test_clipping(self):self.mutate(lambda d:d['rows'][40]['screen'].update(maxX=.98))
    def test_collision(self):self.mutate(lambda d:d['rows'][20].update(hard=1))
    def test_floor_foot_penetration(self):self.mutate(lambda d:d['rows'][20]['contact']['left'].update(minGap=-.1))
    def test_sliding(self):self.mutate(lambda d:d['rows'][20]['slipDistances'].__setitem__(0,.03))
    def test_pose_missing(self):self.mutate(lambda d:d['rows'][20]['pose'].pop())
    def test_bad_source_ik(self):self.mutate(lambda d:d['rows'][20]['ik'].update(lift=.1))
    def test_seam(self):self.mutate(lambda d:d['rows'][29]['seam'].update(maxPoint=.002))
    def test_world_count(self):self.mutate(lambda d:d['meta']['world'].update(trees=3))
    def test_summary_false(self):self.mutate(lambda d:d['meta']['meta'].update(slipP95=.0001))
    def test_bad_spec_not_live(self):
        self.assertEqual(f.spec()['samples'],[0,151])
        self.assertEqual(f.spec()['previousRasterCount'],12)
        self.assertEqual(f.spec()['nativeCanvasSize'],[1080,1920])
        self.assertEqual(f.spec()['native1080ModuleSha256'],f.WORLD_PUBLIC_SHA)
        self.assertFalse(f.spec()['liveRouteAuthorized'])
    def test_changed_original_world_held(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/f.WORLD_MODULE
            path.write_text('renderer.setSize(432,768);')
            with self.assertRaises(ValueError):
                f.public_world_module(Path(tmp))
    def test_nonfinite(self):self.mutate(lambda d:d['rows'][70].update(minY=float('nan')))

if __name__=='__main__':unittest.main()
