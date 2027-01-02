"""Proof adapter mutation tests. Fixture contains actual previously measured
native state rows; never represents full story or a new public raster.
"""
from __future__ import annotations
import copy,gzip,io,json,os,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]/'three';sys.path.insert(0,str(ROOT))
import native_wave_pickup_contract as c
import representative_native_wave_pickup_chain as proof
D=json.loads((ROOT/'rocketbox_wave_pickup_chain_native_smoke_fixture.json').read_text());Q=D['q'];M=D['meta'];R={int(k):v for k,v in D['rows'].items()}
class NativeWavePickupProof(unittest.TestCase):
    def test_actual_selected_rows(self):
        c.validate_native_meta(Q,M)
        for n,p in ((0,None),(125,124),(161,160),(162,161)):
            c.validate_native_row(Q,M,R[n],n,R[p] if p is not None else None,(432,768))
    def rejected(self,n,p,mutate):
        a=copy.deepcopy(R[n]);mutate(a)
        with self.assertRaises(ValueError):c.validate_native_row(Q,M,a,n,R[p] if p is not None else None,(432,768))
    def test_reject_source_pins_and_actor_geometry(self):
        m=copy.deepcopy(M);m['donorSha256']='0'*64
        with self.assertRaises(ValueError):c.validate_native_meta(Q,m)
        self.rejected(0,None,lambda r:r['jointWorldPose'].__setitem__(3,.1))
        self.rejected(0,None,lambda r:r['sceneState']['actor'].__setitem__('sourcePickupAnimationSha256','0'*64))
    def test_reject_tampered_ground_and_foot_step(self):
        self.rejected(125,124,lambda r:r['soles']['left']['ground'].__setitem__(1,.02))
        self.rejected(125,124,lambda r:r['ik']['r']['target'].__setitem__(0,.8))
        self.rejected(125,124,lambda r:r['slipDistances'].__setitem__(0,.15))
        self.rejected(125,124,lambda r:r['tableLegs'][0]['point'].__setitem__(1,.05))
    def test_reject_dynamic_prop_spawn_or_grasp_forgery(self):
        self.rejected(0,None,lambda r:r['carton'].__setitem__(0,.3))
        self.rejected(161,160,lambda r:r['ownership'].__setitem__('owner','table'))
        self.rejected(161,160,lambda r:r['ownership']['contactSides']['thumb'].__setitem__(0,0))
        self.rejected(162,161,lambda r:r['ownership']['localGrip'].__setitem__(1,.2))
        self.rejected(162,161,lambda r:r['sceneState']['objects'][1].__setitem__('supports',['table-01']))
        self.rejected(161,160,lambda r:r['collisions'].__setitem__(3,1))
    def test_reject_camera_or_pose_mutation(self):
        self.rejected(0,None,lambda r:r['cameraProof'].__setitem__('cartonWidthPx',.2))
        self.rejected(0,None,lambda r:r['cameraProof']['cameraPosition'].__setitem__(0,0))
        self.rejected(0,None,lambda r:r.__setitem__('headingYaw',.3))
        self.rejected(0,None,lambda r:r['pose'].__setitem__(0,3000))
    def test_fixed_schedule_and_source_guard(self):
        shots,meta,s=proof.expected_bundle();self.assertEqual([q['frames'] for q in shots],[86,60,36]);self.assertEqual(s['frames'],[0,181]);self.assertEqual(s['seekFrames'],[181,0,125,161,85,145]);self.assertFalse(s['fullVideoRendered']);self.assertFalse(s['liveRouteAuthorized']);self.assertEqual(s['samples'][1]['shotLocalFrame'],35)
    def test_wrong_sample_state_and_blank_raster(self):
        r=R[0];raw={'actor':M['actor'],'modelSha256':c.MODEL,'waveAnimationSha256':c.WAVE,'donorSha256':c.DONOR,'chain':r,'sceneState':r['sceneState'],'pose':r['pose'],'cameraProof':r['cameraProof'],'pos':dict(zip(('x','y','z'),r['hip'])),'triangles':400000}
        c.validate_native_sample(Q,M,raw,r);raw['pose']=[]
        with self.assertRaises(ValueError):c.validate_native_sample(Q,M,raw,r)
        from PIL import Image
        b=io.BytesIO();Image.new('RGB',(432,768),(20,20,20)).save(b,format='JPEG')
        with self.assertRaises(ValueError):proof.image_info(b.getvalue(),(432,768))
    @unittest.skipUnless(os.environ.get('NEXUS_WAVE_PICKUP_ACTUAL_DIR'),'Prior actual full native states/raster directory only present in original research environment')
    def test_full_actual_prior_state_and_color_witness(self):
        folder=Path(os.environ['NEXUS_WAVE_PICKUP_ACTUAL_DIR']);source=folder/'route_draft/native_draft_records.json.gz';receipt=proof.audit_existing_native_states(source);self.assertEqual(receipt['allOriginalNativeTicks'],182);self.assertEqual(receipt['actualSamples'],0);self.assertEqual(receipt['normalizedTracks']['graspReceipt']['statesSha256'],'53d8d7321b58a510c775a88c2d9e8a007ad9647a6ca1ce0146b97d25213c9703')
        d=json.load(gzip.open(source));rows=d['rows']
        for n,name in [(0,'000_wave_00.jpg'),(181,'181_pickup_36.jpg')]:
            data=(folder/'proof_revised'/name).read_bytes();proof.image_info(data,(432,768));v=proof.carton_raster_witness(data,rows[n],(432,768));self.assertFalse(v['depthMaskMeasured'])
if __name__=='__main__':unittest.main()
