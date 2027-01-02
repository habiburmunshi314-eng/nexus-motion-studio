"""Local numeric warnings for actual rendered frame regions, never aesthetic QA.

A caller identifies a region expected to show detail (e.g. a reflective
puddle). An empty/flat dark region can be flagged before native approval.
Intentional black regions, silhouettes or night scenes are not failures by
default. No rendering, transcription, network, or semantic classification.
"""
from __future__ import annotations
import argparse
from hashlib import sha256
import json
from pathlib import Path
import math
import numpy as np
from PIL import Image

def _bounds(box):
    if not isinstance(box,(list,tuple)) or len(box)!=4 or any(type(v) not in (int,float) or not math.isfinite(v) for v in box):
        raise ValueError('Each ROI requires four finite normalized coordinates')
    x0,y0,x1,y1=box
    if not 0<=x0<x1<=1 or not 0<=y0<y1<=1:
        raise ValueError('ROI dimensions must be inside [0,1]')
    return x0,y0,x1,y1

def _stats(rgb):
    luma=rgb[:,:,0]*.2126+rgb[:,:,1]*.7152+rgb[:,:,2]*.0722
    p1,p10,p50,p90,p99=np.percentile(luma,[1,10,50,90,99])
    dx=np.abs(np.diff(luma,axis=1)).mean() if luma.shape[1]>1 else 0.
    dy=np.abs(np.diff(luma,axis=0)).mean() if luma.shape[0]>1 else 0.
    return {k:round(float(v),4) for k,v in dict(mean=luma.mean(),std=luma.std(),
        p01=p1,p10=p10,median=p50,p90=p90,p99=p99,
        near_black_fraction=(luma<12).mean(),near_white_fraction=(luma>245).mean(),
        edge_mean=(dx+dy)/2).items()}

def review_frame(path,regions=()):
    path=Path(path)
    if not path.is_file():raise ValueError('Expected an actual local frame')
    with Image.open(path) as f:
        im=f.convert('RGB')
    if im.width<32 or im.height<32:raise ValueError('Frame too small for review')
    pixels=np.asarray(im,dtype=np.float64)
    whole=_stats(pixels)
    report={'status':'numeric_review_only','sha256':sha256(path.read_bytes()).hexdigest(),
            'width':im.width,'height':im.height,'whole_image':whole,'regions':[]}
    if len(regions)>32:raise ValueError('Maximum 32 caller-defined regions')
    seen=set()
    for roi in regions:
        name=roi.get('name')
        if not isinstance(name,str) or not name.strip() or len(name)>80 or name in seen:
            raise ValueError('Unique short ROI identifier required')
        seen.add(name)
        expected=roi.get('expected_detail',False)
        if type(expected) is not bool:raise ValueError('expected_detail must be Boolean')
        x0,y0,x1,y1=_bounds(roi.get('box'))
        a,b=int(x0*im.width),int(y0*im.height);c,d=math.ceil(x1*im.width),math.ceil(y1*im.height)
        if c-a<8 or d-b<8:raise ValueError('ROI must cover at least 8x8 pixels')
        stats=_stats(pixels[b:d,a:c])
        warnings=[]
        if expected:
            if stats['near_black_fraction']>.9 and stats['p90']-stats['p10']<12:warnings.append('near_black_flat_detail_region')
            if stats['near_white_fraction']>.9 and stats['p90']-stats['p10']<12:warnings.append('near_white_flat_detail_region')
            if stats['std']<2 and stats['edge_mean']<.7:warnings.append('nearly_uniform_detail_region')
        report['regions'].append({'name':name,'box':[x0,y0,x1,y1],'expected_detail':expected,
                                  'metrics':stats,'warnings':warnings})
    report['needs_visual_review']=any(x['warnings'] for x in report['regions']) or whole['std']<4
    report['semantic_or_aesthetic_quality_verified']=False
    return report

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('frames',nargs='+',type=Path)
    a.add_argument('--regions',type=Path,help='Local JSON array of explicitly identified normalized ROIs')
    p=a.parse_args()
    regions=json.loads(p.regions.read_text()) if p.regions else []
    if not isinstance(regions,list):raise ValueError('Expected a JSON array of ROIs')
    reports=[review_frame(x,regions) for x in p.frames]
    print(json.dumps({'frames':reports,'requires_human_visual_inspection':True},indent=2))
    return 2 if any(x['needs_visual_review'] for x in reports) else 0

if __name__=='__main__':raise SystemExit(main())
