"""Original-clock mixed sampler tests; no synthetic fixture is visual proof."""
import copy
import sys
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'three'))
import representative_native_mixed as m

class MixedProof(unittest.TestCase):
    def test_every_world_keeps_full_clock_and_exact_boundaries(self):
        b=m.expected_bundle();w=m.worlds(b['plan.json'],b['lab_plan_manifest.json'],b['schedule.json'])
        self.assertEqual([(x['start'],x['count'],x['route']) for x in w],
                         [(0,148,'volcano'),(148,139,'rbc'),(287,151,'rocketbox_walk')])
        self.assertEqual(sum(len(x['samples']) for x in w),12)
        for x in w:
            self.assertEqual(x['samples'][0]['frame'],x['start'])
            self.assertEqual(x['samples'][-1]['frame'],x['start']+x['count']-1)
            for sample in x['samples']:
                seg,n,i=m.sample_location(x,sample)
                self.assertEqual(n,seg['offset']+i)
                self.assertEqual(sample['frame'],x['start']+n)

    def test_reject_changed_schedule_plan_and_clock(self):
        b=m.expected_bundle()
        for k,value in [('plan_id','tampered'),('proof',True),('frames',10)]:
            meta=copy.deepcopy(b['lab_plan_manifest.json']);meta[k]=value
            with self.subTest(k=k),self.assertRaises(ValueError):m.worlds(b['plan.json'],meta,b['schedule.json'])
        s=copy.deepcopy(b['schedule.json']);s['samples'][0]['world_digest']='changed'
        with self.assertRaises(ValueError):m.worlds(b['plan.json'],b['lab_plan_manifest.json'],s)
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'plan';m.create_plan(p);self.assertEqual(m.read_bundle(p),b)
            x=copy.deepcopy(b['plan.json']);x[0]['text']='Different';m._save_json(p,'plan.json',x)
            with self.assertRaises(ValueError):m.read_bundle(p)

    def test_all_state_calls_and_twelve_rasters_are_ordered(self):
        # Mock browser transport only, not movement/geometry evidence.
        b=m.expected_bundle();w=m.worlds(b['plan.json'],b['lab_plan_manifest.json'],b['schedule.json'])
        class Page:
            def __init__(self):self.ticks=[];self.draw=[];self.setups=[]
            def evaluate(self,expr,args=None):
                if 'window.setup' in expr:self.setups.append(args['start']);return {'mock':True}
                if 'window[api]' in expr:
                    api,lo,hi=args;self.ticks.extend((api,n) for n in range(lo,hi));return [{'n':n} for n in range(lo,hi)]
                if 'window.drawFrame' in expr:
                    q,i,off=args;self.draw.append((q['start'],i,off));return {'jpeg':'eA==','n':i+off}
                if 'window.rocketboxWalkAudit' in expr:return {'mock':True}
                raise AssertionError(expr)
        with tempfile.TemporaryDirectory() as tmp,patch.object(m,'check_meta',side_effect=lambda route,q,v:v),patch.object(m,'check_tick',side_effect=lambda route,q,row,n,*_:row),patch.object(m,'check_sample',side_effect=lambda route,q,n,i,off,res,meta,tick:{'pose':str(n),'n':n}),patch.object(m,'verify_jpeg',return_value='mock'),patch.object(m,'walk_audit',side_effect=lambda v,*_:v):
            total_ticks=total_rasters=0
            for world in w:
                page=Page();v,rows=m.collect_world(page,world,Path(tmp),[])
                self.assertEqual([n for _,n in page.ticks],list(range(world['count'])))
                self.assertEqual([i+off for _,i,off in page.draw],[s['frame']-world['start'] for s in world['samples']])
                self.assertEqual(len(page.setups),len(world['segments']))
                self.assertEqual(v['count'],world['count'])
                total_ticks+=len(page.ticks);total_rasters+=len(rows)
            self.assertEqual((total_ticks,total_rasters),(438,12))

    def test_sample_state_mismatch_is_not_accepted(self):
        q=m.expected_bundle()['plan.json'][0]
        with patch.object(m.volcano,'render_row',return_value={}):
            with self.assertRaises(ValueError):
                m.check_sample('volcano',q,0,0,0,{'jpeg':'x','n':0,'pose':'wrong'},{},{'n':0,'pose':'actual'})
            with self.assertRaises(ValueError):
                m.audit_sample('volcano',q,0,0,0,{'n':0,'pose':'wrong'},{},{'n':0,'pose':'actual'})

    def test_unsupported_route_has_no_adapter(self):
        self.assertEqual(set(m.ADAPTERS),{'volcano','rbc','rocketbox_walk'})
        self.assertNotIn('grounded',m.ADAPTERS)

if __name__=='__main__':unittest.main()
