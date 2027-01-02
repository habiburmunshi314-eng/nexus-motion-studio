"""Adapter and existing actual native fixture checks, not a rendered proof."""
import copy
import io
import json
from pathlib import Path
import tempfile
import sys
import unittest
from unittest.mock import patch
from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(HERE),str(HERE/'three')]
import representative_native_walk as p
from rocketbox_walk_contract import verify_walk_row, verify_audit

F=json.loads((Path(__file__).resolve().parents[1]/'three'/'rocketbox_walk_fixture.json').read_text())

class RepresentativeNativeWalk(unittest.TestCase):
    def test_exact_full_plan_original_schedule(self):
        b=p.expected_bundle();s=b['schedule.json']
        self.assertEqual(s['sample_count'],12);self.assertEqual(s['full_frames'],151)
        self.assertFalse(b['lab_plan_manifest.json']['proof'])
        frames=[x['frame'] for x in s['samples']]
        self.assertEqual(frames,[0,9,18,27,37,55,74,75,93,112,131,150])
        for x in s['samples']:
            seg=p.sample_segment(b['plan.json'],x)
            self.assertEqual(seg['offset']+seg['start'],x['frame'])
        self.assertEqual([q['frames'] for q in b['plan.json']],[75,76])
        self.assertEqual({q['actor_profile']['id'] for q in b['plan.json']},{b['plan.json'][0]['actor_profile']['id']})

    def test_bundle_tampering_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)/'plan';b=p.create_plan(folder)
            self.assertEqual(p.read_bundle(folder),b)
            changed=copy.deepcopy(b['plan.json']);changed[0]['frames']=1
            p._save_json(folder,'plan.json',changed)
            with self.assertRaises(ValueError):p.read_bundle(folder)
            with self.assertRaises(FileExistsError):p.create_plan(folder)

    def test_actual_native_fixture_tick_and_rendered_pose(self):
        # Native fixture is from the already-proven walking route, not this
        # fixed 151-frame script. It exercises real contact/summary semantics.
        q,m,res=F['q'],F['meta'],F['res']
        p.verify_world(q,m)
        prev=F['previousRow'];row=res['walk']
        p.verify_tick(prev,prev['frame'],m)
        p.verify_tick(row,row['frame'],m,prev)
        compact=verify_walk_row(q,row['frame'],0,res,m)
        self.assertEqual(p._raw_from_sample(compact),row)
        p.verify_tick(F['lastRow'],F['lastRow']['frame'],m)
        verify_audit(F['audit'],F['lastRow'],m)

    def test_actual_fixture_tick_tamper_fails(self):
        m=F['meta'];prev=F['previousRow'];row=F['res']['walk'];n=row['frame']
        for key,value in [('frame',n-1),('phase',99),('pose',[0]),('supportCount',0),('slipMax',.08),('totalHorizontalCorrection',[1,0])]:
            x=copy.deepcopy(row);x[key]=value
            with self.subTest(key=key),self.assertRaises(ValueError):p.verify_tick(x,n,m,prev)
        x=copy.deepcopy(row);x['summary']['ticks']-=1
        with self.assertRaises(ValueError):p.verify_tick(x,n,m,prev)
        x=copy.deepcopy(m);world=json.loads(x['world']);world[1]+=1;x['world']=json.dumps(world)
        with self.assertRaises(ValueError):p.verify_world(F['q'],x)

    def test_image_gate_rejects_wrong_size_blank_nonjpegs(self):
        def make(size,fmt='JPEG',blank=False):
            im=Image.new('RGB',size,'black')
            if not blank:ImageDraw.Draw(im).rectangle((0,0,size[0]//2,size[1]),fill='white')
            data=io.BytesIO();im.save(data,format=fmt);return data.getvalue()
        self.assertEqual(len(p.verify_jpeg(make(p.SIZE))),64)
        for data in [make((540,960)),make(p.SIZE,'PNG'),make(p.SIZE,blank=True),b'invalid']:
            with self.assertRaises((ValueError,OSError)):p.verify_jpeg(data)

    def test_collect_drives_all_ticks_but_exactly_twelve_raster_calls(self):
        # MOCK scheduling/wiring only; this test emits no actual rendered image
        # and makes no claim that the synthetic rows prove motion.
        b=p.expected_bundle();s=b['schedule.json']['samples']
        class Page:
            def __init__(self):self.draw=[];self.adv=[];self.setup=0
            def evaluate(self,expr,args=None):
                if 'window.setup' in expr:self.setup+=1;return {'fixed_mock_setup':True}
                if 'window.advanceRocketboxWalk' in expr:
                    lo,hi=args;self.adv.extend(range(lo,hi));return [{'frame':n} for n in range(lo,hi)]
                if 'window.drawFrame' in expr:
                    q,i,off=args;self.draw.append((q['start'],i,off))
                    return {'jpeg':'eA==','native_row':{'frame':i+off}}
                if 'window.rocketboxWalkAudit' in expr:return {'mock':True}
                raise AssertionError(expr)
        page=Page()
        with tempfile.TemporaryDirectory() as d,patch.object(p,'verify_world',side_effect=lambda q,m:m),patch.object(p,'verify_tick',side_effect=lambda row,*a:row),patch.object(p,'verify_walk_row',side_effect=lambda q,i,off,res,m:res['native_row']),patch.object(p,'_raw_from_sample',side_effect=lambda row:row),patch.object(p,'verify_jpeg',return_value='mock_digest'),patch.object(p,'verify_audit',side_effect=lambda row,*a:row):
            report=p.collect(page,b,Path(d),[])
            self.assertEqual(page.adv,list(range(151)))
            self.assertEqual(page.setup,2)
            self.assertEqual(len(page.draw),12)
            self.assertEqual([i+off for _,i,off in page.draw],[x['frame'] for x in s])
            self.assertEqual({n.name for n in Path(d).glob('*.jpg')},{p.frame_name(x) for x in s})
            self.assertFalse(report['concatenated_video']);self.assertFalse(report['all_frames_rasterized'])

    def test_independent_receipt_count_hash_and_clock_rejections(self):
        # Synthetic receipt/parser fixture only. Native physics verifiers are
        # mocked here, separately exercised against the real prior fixture.
        import hashlib
        b=p.expected_bundle()
        expected=b['schedule.json']['samples']
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)/'proof';p.create_plan(folder)
            ticks=[{'frame':n} for n in range(p.FULL_FRAMES)]
            blob=p._json_bytes(ticks);(folder/'native_walk_ticks.json').write_bytes(blob)
            rows=[]
            for i,sample in enumerate(expected):
                # Tiny synthetic color variation, not a native render.
                im=Image.new('RGB',p.SIZE,'black');dr=ImageDraw.Draw(im)
                dr.rectangle((0,0,100+i*40,1919),fill=(255,255,255))
                buf=io.BytesIO();im.save(buf,format='JPEG')
                data=buf.getvalue();name=p.frame_name(sample)
                (folder/name).write_bytes(data)
                rows.append({'sample':sample,'file':name,'byte_count':len(data),'sha256':p.verify_jpeg(data),
                             'native_row':{'frame':sample['frame'],'pose':f'mock-{i}'}})
            meta={'world':'mock','actor':'mock','asset':'mock','modelSha256':'mock','animSha256':'mock'}
            report={'version':p.VERSION,'status':p.STATUS,'plan_id':b['lab_plan_manifest.json']['plan_id'],
                    'source_script_sha256':hashlib.sha256(p.SCRIPT.encode()).hexdigest(),
                    'fps':30,'size':list(p.SIZE),'full_frames':p.FULL_FRAMES,
                    'sample_count':p.BUDGET,'native_tick_count':p.FULL_FRAMES,
                    'native_tick_sha256':hashlib.sha256(blob).hexdigest(),'native_meta':meta,
                    'native_walk_audit':{'slipP95':0,'contactDriftP95':0},'samples':rows,
                    'concatenated_video':False,'all_frames_rasterized':False}
            p._save_json(folder,'native_samples.json',report)
            with patch.object(p,'verify_world',side_effect=lambda q,m:m),patch.object(p,'verify_tick',side_effect=lambda row,*a:row),patch.object(p,'verify_compact_walk_row',side_effect=lambda q,i,off,row,m:row),patch.object(p,'_raw_from_sample',side_effect=lambda row:{'frame':row['frame']}),patch.object(p,'verify_audit',side_effect=lambda row,*a:row):
                self.assertEqual(p.audit(folder)['sample_frames'],[x['frame'] for x in expected])
                variations=[]
                x=copy.deepcopy(report);x['samples'].pop();variations.append(x)
                x=copy.deepcopy(report);x['samples'][1]=x['samples'][0];variations.append(x)
                x=copy.deepcopy(report);x['samples'][1]['sample']['world_digest']='changed';variations.append(x)
                x=copy.deepcopy(report);x['samples'][1]['native_row']['frame']=99;variations.append(x)
                x=copy.deepcopy(report);x['samples'][1]['sha256']='0'*64;variations.append(x)
                x=copy.deepcopy(report);x['native_tick_sha256']='0'*64;variations.append(x)
                x=copy.deepcopy(report);x['plan_id']='changed';variations.append(x)
                for variant in variations:
                    p._save_json(folder,'native_samples.json',variant)
                    with self.assertRaises(ValueError):p.audit(folder)
                p._save_json(folder,'native_samples.json',report)
                # Two filenames with byte-identical native image contents fail
                # even if the per-file recorded digests are made self-consistent.
                (folder/rows[1]['file']).write_bytes((folder/rows[0]['file']).read_bytes())
                x=copy.deepcopy(report);x['samples'][1]['sha256']=rows[0]['sha256'];x['samples'][1]['byte_count']=rows[0]['byte_count']
                p._save_json(folder,'native_samples.json',x)
                with self.assertRaisesRegex(ValueError,'duplicate native raster'):p.audit(folder)

    def test_audit_requires_exact_artifact_set(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)/'proof';p.create_plan(folder)
            with self.assertRaisesRegex(ValueError,'unexpected native proof artifacts'):p.audit(folder)
            (folder/'extra.jpg').write_bytes(b'foo')
            with self.assertRaises(ValueError):p.audit(folder)

if __name__=='__main__':unittest.main()
