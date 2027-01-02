"""Fixed adapter/source-contract tests; mocks never represent new native proof."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
HERE=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(HERE),str(HERE/'three')]
import representative_native_context as p

def fixture(name):
    return json.loads((HERE/'three'/name).read_text())

class NativeContextProof(unittest.TestCase):
    def test_unchanged_full_clock_and_context_sources(self):
        b=p.expected_bundle();plan=b['plan.json'];s=b['schedule.json'];m=b['lab_plan_manifest.json']
        self.assertEqual(' '.join(q['text'] for q in plan),p.SCRIPT)
        self.assertEqual(m['routes'],p.EXPECTED_ROUTES)
        self.assertFalse(m['proof']);self.assertEqual(m['frames'],355)
        self.assertEqual([q['frames'] for q in plan],[75,76,86,118])
        self.assertEqual({q['rocketbox_asset'] for q in plan},{'Male_Adult_01'})
        self.assertEqual(len({q['actor_profile']['id'] for q in plan}),1)
        self.assertEqual([x['frame'] for x in s['samples']],list(p.EXPECTED_FRAMES))
        ww=p.worlds(plan,m,s)
        self.assertEqual([w['count'] for w in ww],[151,86,118])
        self.assertEqual([len(w['samples']) for w in ww],[4,3,5])
        for w in ww:
            for sample in w['samples']:
                seg,n,i=p.sample_location(w,sample)
                self.assertEqual(n,i+seg['offset'])
        self.assertIn(324,p.EXPECTED_FRAMES);self.assertIn(325,p.EXPECTED_FRAMES)
        self.assertEqual(324-237,87);self.assertEqual(325-237,88)

    def test_exact_bundle_and_context_tamper(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)/'plan';b=p.create_plan(folder)
            self.assertEqual(p.read_bundle(folder),b)
            x=copy.deepcopy(b['plan.json']);x[-1]['context_binding']['clip']='wave'
            p._save_json(folder,'plan.json',x)
            with self.assertRaises(ValueError):p.read_bundle(folder)
            with self.assertRaises(FileExistsError):p.create_plan(folder)

    def test_old_native_wave_real_sample_fixture(self):
        f=fixture('rocketbox_contract_fixture.json');q,m,res=f['q'],f['meta'],f['res']
        row=res['rocketbox'];compact=p.wave.validate_row(q,row['frame'],0,res,m)
        self.assertEqual(p.wave_raw(compact),row)
        # Prior fixture stores only previous pose, not complete previous
        # contact summary. Create a synthetic prefix for this unit check;
        # the real contextual all-tick run independently verifies the prefix.
        previous={'frame':row['frame']-1,'proofSummary':{**row['proofSummary'],'ticks':row['frame']}}
        p.wave_tick(q,row,row['frame'],m,previous)
        for k,v in [('frame',row['frame']+1),('drift',1),('correction',.25),('pose',[1])]:
            x=copy.deepcopy(row);x[k]=v
            with self.subTest(k=k),self.assertRaises(ValueError):p.wave_tick(q,x,row['frame'],m,previous)
        x=copy.deepcopy(row);x['proofSummary']['ticks']+=1
        with self.assertRaises(ValueError):p.wave_tick(q,x,row['frame'],m,previous)

    def test_old_native_sit_real_fixture_and_source_seam(self):
        f=fixture('rocketbox_sit_fixture.json');q,m,res=f['q'],f['meta'],f['res']
        p.check_meta('rocketbox_sit',q,m)
        row=res['sit'];prev=f['previous']
        p.sit_tick(q,row,row['frame'],m,prev)
        compact=p.sit.verify_row(q,row['frame'],0,res,m)
        self.assertEqual(p._raw_from_sample(compact),row)
        a,b=f['seamRows']
        p.sit_tick(q,a,87,m);p.sit_tick(q,b,88,m,a)
        x=copy.deepcopy(b);x['seat']['hardHits'][0]=1
        with self.assertRaises(ValueError):p.sit_tick(q,x,88,m,a)
        x=copy.deepcopy(b);x['hip'][1]=.88
        with self.assertRaises(ValueError):p.sit_tick(q,x,88,m,a)
        x=copy.deepcopy(b);x['frame']=89
        with self.assertRaises(ValueError):p.sit_tick(q,x,88,m,a)

    def test_native_actor_ledger_recast_or_world_copy_rejected(self):
        m=[{'actor':'fixed','asset':'Male_Adult_01','modelSha256':'a','animSha256':'b','world':str(i)} for i in range(3)]
        self.assertEqual(p.actors_same(m)['asset'],'Male_Adult_01')
        for key,value in [('actor','other'),('asset','Male_Adult_04'),('modelSha256','other'),('animSha256','other'),('world','0')]:
            x=copy.deepcopy(m);x[1][key]=value
            with self.assertRaises(ValueError):p.actors_same(x)

    def test_mock_native_adapter_clocks_and_raster_budget(self):
        # Call-count and clock-only wiring test; all validators mocked.
        b=p.expected_bundle();ww=p.worlds(b['plan.json'],b['lab_plan_manifest.json'],b['schedule.json'])
        class Page:
            def __init__(self):self.draw=[];self.adv=[];self.route=None;self.setup=[]
            def evaluate(self,expr,args=None):
                if 'window.setup' in expr:
                    self.setup.append(args['start']);return {'mock':True}
                if 'window[api]' in expr:
                    api,lo,hi=args;self.adv.extend((api,n) for n in range(lo,hi));return [{'frame':n} for n in range(lo,hi)]
                if 'window.drawFrame' in expr:
                    q,i,off=args;self.draw.append((q['rocketbox_group'],i+off));return {'jpeg':'eA=='}
                if 'window.measureRocketboxVisibility' in expr:return {'mock':True}
                if 'window.rocketboxWalkAudit' in expr:return {}
                raise AssertionError(expr)
        page=Page()
        with tempfile.TemporaryDirectory() as d,patch.object(p,'check_meta',side_effect=lambda route,q,m:m),patch.object(p,'check_tick',side_effect=lambda route,q,row,*a:row),patch.object(p,'check_sample',return_value={'mock':True}),patch.object(p,'check_visibility',return_value={'mock':True}),patch.object(p,'verify_jpeg',return_value='mock'),patch.object(p,'walk_audit',return_value={}):
            output=[]
            for w in ww:
                t,r=p.collect_world(page,w,Path(d),[]);output.extend(r)
            self.assertEqual(len(page.adv),355)
            self.assertEqual([q+off for q,off in page.draw],list(p.EXPECTED_FRAMES))
            self.assertEqual(page.setup,[0,75,151,237])
            self.assertEqual(len(output),12)
            self.assertEqual({x.name for x in Path(d).glob('*.jpg')},{p.frame_name(x) for x in b['schedule.json']['samples']})

    def test_visibility_requires_same_native_actor_world_clock_and_depth_ratio(self):
        m={'world':'one-exact-world','actor':'immutable-source'}
        good={'world':m['world'],'actor':m['actor'],'frame':88,
              'actorPixels':500,'visiblePixels':460,'ratio':.92}
        self.assertEqual(p.check_visibility(good,88,m),good)
        for key,value in [('world','another'),('actor','different'),('frame',87),
                          ('actorPixels',199),('visiblePixels',400),('ratio',.5),
                          ('ratio',.95),('actorPixels',True),('visiblePixels',504)]:
            x=copy.deepcopy(good);x[key]=value
            with self.subTest(key=key),self.assertRaises(ValueError):p.check_visibility(x,88,m)

    def test_tick_only_and_full_raster_artifacts_distinct(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)/'plan';p.create_plan(folder)
            with self.assertRaisesRegex(ValueError,'contextual native proof artifacts'):p.audit(folder)
            with self.assertRaisesRegex(ValueError,'contextual tick-only artifacts'):p.audit_ticks_only(folder)

if __name__=='__main__':unittest.main()
