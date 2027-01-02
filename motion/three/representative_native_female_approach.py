"""Portable, fixed F01 public smoke. No live route and no full-video render.

Uses the unchanged dormant page and source/asset closure. The historical
canonical digest remains intact, but cross-browser floating-point output is
checked using the original fixture's actual route-specific measured evidence
instead of requiring byte-for-byte equivalence across Chromium versions.
Same-run seeks must remain exact. 'numeric' collects states without raster.
"""
from __future__ import annotations
import argparse
import base64
import hashlib
import io
import json
import math
import os
import statistics
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread

ROOT=Path(__file__).resolve().parent
MANIFEST='rocketbox_female_approach_candidate_sources.json'
MANIFEST_SHA='b7fb29baafdb5d8c1039e945a0656ca49128e0ca2f7a2947f53356a2874b89a7'
PREPARER_SHA='8afc0d03caf3361f2cbb3ed578613844b461133ddf71ee5e9d9a825f9ad85751'
HISTORIC='cae396e72383c07a25dda053c0edc1f87885b9bcc2ec2f913d910fdfb33378dd'
PAGE='rocketbox_female_approach.html'
WORLD_MODULE='rocketbox_female_approach_world.mjs'
WORLD_ORIGINAL_SHA='6aa37fbbfd046189d79149e191dd0a93c8c0c539085f29f34c66d5a3a1bb487e'
WORLD_PUBLIC_SHA='ac38f8b3d3728eabc3675a448e23294743cb0747d89bbbc423c714a434c8849a'
SIZE=(1080,1920)
VERSION='f01-exact-dormant-public-smoke-v1'
FRAMES=152
SEEKS=(151,0,82,81,28,29)
SAMPLES=(0,151)
MODEL='7babb8654de360c819570a4e0ebf81484e23e81b00811f5ecd22917986fa83e7'
ANIM='325d452b39c233d428043fa6ba1b9a17338217e5a92532fdf411c66e390c2a76'
ACTOR='94bb65d84a06e1c3'
Q={'actor_profile':{'id':ACTOR,'age':27,'female':True,'wardrobe':'modern_neutral'},'rocketbox_version':'rocketbox-female-approach-turn-v1','rocketbox_asset':'Female_Adult_01','rocketbox_clip':'approach_stop_turn_left','rocketbox_frames':152,'rocketbox_group':0,'scene':'forest','location':'forest','light':'day','wet':False,'parked':False,'crowd_count':0,'action':'default','layout':671492,'start':0,'frames':152,'camera':'push'}
STAGES=(('approach','walk_start',0,28,0),('stop','walk_stop',29,81,1),('turn','turn_left_90',82,151,1))

def require(ok,msg):
    if not ok:raise ValueError(msg)
def digest(data):return hashlib.sha256(data).hexdigest()
def encoded(value):return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def read(path,limit=40_000_000):
    require(path.is_file() and not path.is_symlink() and 0<path.stat().st_size<=limit,'Invalid artifact '+str(path))
    return path.read_bytes()
def jsonread(path):return json.loads(read(path))
def save(path,x):path.write_bytes(encoded(x))
def finite(x):
    return type(x) in (int,float) and abs(x)<=1e20 and math.isfinite(x)
def vec(x,n):
    return type(x) is list and len(x)==n and all(finite(y) for y in x)
def close(a,b,tol=1e-8):return finite(a) and finite(b) and abs(a-b)<=tol
def angle(a,b):return math.atan2(math.sin(a-b),math.cos(a-b))
def integer(x,a,b):return type(x) is int and a<=x<=b
def pct(x):
    return sorted(x)[math.floor(.95*(len(x)-1))] if x else 0
def exact_files(root,files):
    for name,h in files.items():
        p=root/name
        require(p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(root.resolve()),'Missing/escaped source '+name)
        require(digest(p.read_bytes())==h,'Changed pinned source '+name)
def public_world_module(root=ROOT):
    # Exact, independently pinned derivative: only native canvas dimensions
    # change. Camera ratio 432/768 remains the identical 9:16 aspect.
    data=read(root/WORLD_MODULE,20_000)
    old=b'renderer.setSize(432,768)'
    new=b'renderer.setSize(1080,1920)'
    require(digest(data)==WORLD_ORIGINAL_SHA and data.count(old)==1,
            'Original F01 module or canvas-size literal changed')
    result=data.replace(old,new)
    require(digest(result)==WORLD_PUBLIC_SHA,'1080 module derivative changed')
    return result

def verify_sources(root=ROOT,provisioned=True):
    exact_files(root,{MANIFEST:MANIFEST_SHA,'prepare_rocketbox.py':PREPARER_SHA})
    m=jsonread(root/MANIFEST)
    require(m['approvedCanonical']==m['approvedPreviousCanonical']==HISTORIC and m['approvedRasterCount']==12 and m['newRasters']==0,'Historical baseline changed')
    source=m['sourceFiles']
    exact_files(root,source if provisioned else {n:h for n,h in source.items() if '/node_modules/' not in n})
    public_world_module(root)
    if provisioned:exact_files(root,m['assetFiles'])
    return {'sourceFilesChecked':len(source) if provisioned else len([n for n in source if '/node_modules/' not in n]),'assetsChecked':len(m['assetFiles']) if provisioned else 0,'candidateManifestSha256':MANIFEST_SHA,'native1080ModuleSha256':WORLD_PUBLIC_SHA,'nativeCanvasSize':list(SIZE)}
def stage_at(i):
    return next((label,clip,lo,src0) for label,clip,lo,hi,src0 in STAGES if lo<=i<=hi)
def expected_ik(clip,sf):
    for c,a,b,end,side,amplitude in (('walk_stop',16,20,24,'right',.035),('turn_left_90',18,22,28,'left',.020)):
        if clip==c and a<sf<end:
            t=(sf-a)/(b-a) if sf<=b else (end-sf)/(end-b)
            return amplitude*t*t*(3-2*t),side
    return 0,None
def audit_rows(raw):
    require(type(raw) is dict and set(raw)=={'meta','rows','seek'},'Invalid raw native evidence')
    m=raw['meta'];meta=m['meta'];world=m['world'];r=raw['rows'];seeks=raw['seek']
    require(m['q']==Q and m['actualMeshTicks']==FRAMES and len(r)==FRAMES,'Changed fixed actor/world/tick identity')
    require(meta['triangles']==8732 and meta['bones']==80 and meta['sourceVersion']==Q['rocketbox_version'] and meta['sourceClip']==Q['rocketbox_clip'] and meta['maxFrames']==meta['ticks']==152 and meta['stageEnds']==[28,81,151] and integer(meta['skinned'],1,100),'Changed pinned native geometry or source schedule')
    require(world['trees']==48 and world['treeTriangles']==317298 and world['grassClusters']==8500 and world['terrainMeshes']==3 and world['environment']=='woodland-clearing-v1' and world['license']=='CC0','Fixed woodland topology changed')
    require(world['backgroundDepth']=='woodland-backdrop-v1' and integer(world['backgroundTrees'],65,125) and world['backgroundTreeTriangles']==world['backgroundTrees']*1942 and world['backgroundTreeRays']==world['backgroundTrees'] and world['backgroundTreeAnchorError']<=.001 and world['backgroundNearest']>=40 and world['backgroundHillVertices']==18*151 and world['backgroundHillTriangles']==17*150*2 and world['backgroundSourceSha']=='56a64a57948d13d22ed859bcee0ce5e284159a069942d2ea0e3f0d2169a41a8b' and world['backgroundNoCastShadow'] is True,'Fixed distant scenery changed')
    require(integer(m['obstacleBoxesTotal'],8500,100000) and integer(m['nearObstacleBoxes'],0,m['obstacleBoxesTotal']),'Unmeasured obstacle geometry')
    require(len(seeks)==len(SEEKS) and all(x==r[n] for x,n in zip(seeks,SEEKS)),'Changed same-browser seek evidence')
    slips=[];min_contacts=10**6;seam_list=[];stage_groups={}
    for i,x in enumerate(r):
        label,clip,lo,sf0=stage_at(i);sf=sf0+i-lo
        require(x['frame']==i and x['name']=='Female_Adult_01' and x['stage']==label and x['sourceClip']==clip and x['sourceFrame']==sf and x['stageYaw']==0,'Changed native source-frame schedule')
        require(vec(x['pose'],80*7+7) and all(type(v) is int for v in x['pose']) and vec(x['hip'],3) and vec(x['position'],3) and vec(x['pelvisHeading'],3) and close(x['pelvisHeading'][1],0) and close(math.hypot(x['pelvisHeading'][0],x['pelvisHeading'][2]),1) and close(angle(x['headingYaw'],math.atan2(x['pelvisHeading'][0],x['pelvisHeading'][2])),0),'Invalid native actor pose or heading')
        require(x['hard']==0 and finite(x['minY']) and x['minY']>=-.002 and finite(x['maxX']) and x['maxX']<=1.50 and vec(x['camera'],3),'Native mesh floor/obstacle/camera evidence failed')
        box=x['bounds'];require(vec(box['min'],3) and vec(box['max'],3) and all(a<b for a,b in zip(box['min'],box['max'])) and close(box['min'][1],x['minY']) and close(max(abs(box['min'][0]),abs(box['max'][0])),x['maxX']),'Mesh bounds inconsistent')
        screen=x['screen'];require(screen['count']==5563 and all(finite(screen[k]) and abs(screen[k])<.94 for k in ('minX','maxX','minY','maxY')) and screen['minX']<screen['maxX'] and screen['minY']<screen['maxY'],'Native camera clipping')
        sides=x['contact'];require(set(sides)=={'left','right'},'Missing native sole geometry')
        contacts=0;gaps=[];supported=0
        for side,c in sides.items():
            n=c['contactVertices'];g=c['minGap'];require(integer(c['samples'],1,5563) and c['samples']==meta['soleSamples'][side] and integer(n,0,c['samples']) and c['phase']==('contact' if n else 'swing'),'Invalid actual sole contact count')
            require(vec(c['minPoint'],3) and vec(c['groundPoint'],3) and abs(c['groundPoint'][1])<=1e-5 and close(c['minPoint'][0],c['groundPoint'][0]) and close(c['minPoint'][2],c['groundPoint'][2]) and close(g,c['minPoint'][1]-c['groundPoint'][1]) and -.002<=g<=.22,'Source sole ray or gap invalid')
            contacts+=n;gaps.append(g);supported+=bool(n)
        require(supported==x['supportCount'] and supported>=1 and abs(min(gaps))<=.002 and contacts>=12,'Native support quality regressed')
        min_contacts=min(min_contacts,contacts)
        vals=x['slipDistances'];require(type(vals)is list and len(vals)==x['slipSamples'] and all(finite(v) and 0<=v<=.024 for v in vals),'Planted foot slip exceeds prior bound')
        require(close(x['slipMax'],max(vals,default=0)) and close(x['slipMedian'],statistics.median(vals) if vals else 0),'Slip aggregates inconsistent')
        slips.extend(vals)
        require(vec(x['stepCorrection'],2) and math.hypot(*x['stepCorrection'])<=.020 and finite(x['correction']) and abs(x['correction'])<=.06,'Excess model correction')
        step=math.dist(r[i-1]['hip'],x['hip']) if i else 0
        require(close(step,x['step']) and step<=.075,'Actor teleported')
        lift,side=expected_ik(clip,sf);ik=x['ik'];require(close(ik['lift'],lift) and ik.get('side')==side and all(finite(ik[k]) and 0<=ik[k]<=bound for k,bound in [('targetError',.0001),('lengthError',1e-6),('orientationError',1e-6)]),'Changed source IK anatomical correction')
        if i in (29,82):
            s=x['seam'];require(s['at']==i and s['from']==stage_at(i-1)[0] and s['to']==label and s['quantization']==1000000 and all(vec(s[k],560) and all(type(v)is int for v in s[k]) for k in ('beforePose','sourceStartPose')),'Missing source animation seam')
            require(all(finite(s[k]) and 0<=s[k]<=bound for k,bound in [('maxPoint',.0005),('maxAngle',.012),('rootGap',.003)]),'Source seam regressed beyond submillimeter bound')
            # Quantized actual joint positions cross-check reported maximum (7 components per bone).
            joint_delta=max(math.dist(s['beforePose'][j:j+3],s['sourceStartPose'][j:j+3])/1e6 for j in range(0,560,7))
            require(close(joint_delta,s['maxPoint'],2e-6),'Seam point distance inconsistent')
            seam_list.append(s)
        else:require('seam' not in x,'Unexpected seam')
        stage_groups.setdefault(label,[]).append(x)
    require(meta['seams']==seam_list,'Native seam summary changed')
    require(10280<=len(slips)<=10495 and pct(slips)<=.002 and max(slips)<=.024 and min_contacts>=12,'Planted contact evidence regressed')
    require(meta['slipSamples']==len(slips) and close(meta['maxSlip'],max(slips)) and close(meta['slipP95'],pct(slips)) and meta['minContacts']==min_contacts and close(meta['maxStep'],max(x['step'] for x in r)),'Native aggregate summary changed')
    require(vec(meta['anchor'],3) and close(meta['anchor'][0],r[-1]['hip'][0]) and close(meta['anchor'][2],r[-1]['hip'][2]) and close(meta['anchor'][1],0),'Native final anchor mismatch')
    # +90 degree source turn relative to end of stopped approach, not a
    # camera orbit or a reinterpretation of the actor's pose.
    yaw_delta=math.degrees(angle(r[-1]['headingYaw'],r[81]['headingYaw']))
    require(89.5<=yaw_delta<=90.5,'Native final actor heading did not turn left 90 degrees')
    # Prior source proof records ~1.422m approach. Permit modest platform
    # variation in endpoint computation; use ground-plane movement before turn.
    travel=math.dist([r[0]['hip'][0],r[0]['hip'][2]],[r[81]['hip'][0],r[81]['hip'][2]])
    require(1.30<=travel<=1.55,'Native approach distance regressed')
    for label,items in stage_groups.items():
        stats=meta['stages'][label];sv=[v for x in items for v in x['slipDistances']]
        require(stats['ticks']==len(items) and stats['slipSamples']==len(sv) and stats['minContactVertices']==min(sum(c['contactVertices'] for c in x['contact'].values()) for x in items) and close(stats['maxSlip'],max(sv,default=0)) and close(stats['slipP95'],pct(sv)) and close(stats['maxStep'],max(x['step'] for x in items)) and close(stats['maxHorizontalCorrection'],max(math.hypot(*x['stepCorrection']) for x in items)) and close(stats['maxGroundCorrection'],max(abs(x['correction']) for x in items)),'Native stage aggregate changed')
    actual=digest(encoded(raw))
    return {'allNativeTicks':152,'actualSeeks':6,'nativeCanonicalSha256':actual,'priorCanonicalSha256':HISTORIC,'sameCanonicalAsPrior':actual==HISTORIC,'allHardCollisionHits':0,'actualMeshVerticesPerTick':5563,'contactSamples':len(slips),'slipP95M':pct(slips),'slipMaxM':max(slips),'minContactVertices':min_contacts,'approachMeters':travel,'turnDegrees':yaw_delta,'maximumSeamPointM':max(x['maxPoint'] for x in seam_list),'fullVideoRendered':False,'liveRouteAuthorized':False}

def spec():
    return {'version':VERSION,'sourceManifestSha256':MANIFEST_SHA,'native1080ModuleSha256':WORLD_PUBLIC_SHA,'nativeCanvasSize':list(SIZE),'modelSha256':MODEL,'animationSha256':ANIM,'layout':671492,'actor':ACTOR,'fps':30,'frames':FRAMES,'seeks':list(SEEKS),'samples':list(SAMPLES),'previousRasterCount':12,'fullVideoRendered':False,'liveRouteAuthorized':False}

def image_check(data):
    from PIL import Image,ImageStat
    with Image.open(io.BytesIO(data)) as im:
        require(im.format=='JPEG' and im.size==SIZE,'Incorrect actual fixed page raster size')
        im.verify()
    with Image.open(io.BytesIO(data)) as im:
        require(max(ImageStat.Stat(im.convert('RGB').resize((32,32))).stddev)>4,'Blank native raster')

def audit(folder):
    require(jsonread(folder/'spec.json')==spec(),'Changed smoke spec')
    raw=jsonread(folder/'numeric.json');p=audit_rows(raw)
    samples=jsonread(folder/'samples.json');require(len(samples)==2,'Exactly two public smoke rasters expected')
    hashes=[]
    for n,s in zip(SAMPLES,samples):
        name=f'{n:03d}.jpg';require(s['n']==n and s['row']==raw['rows'][n] and s['file']==name and integer(s['triangles'],8732,3_000_000),'Raster not from actual fixed native tick')
        data=read(folder/name,8_000_000);image_check(data);h=digest(data)
        require(s['sha256']==h and h not in hashes,'Changed or duplicate smoke raster');hashes.append(h)
    require({f.name for f in folder.iterdir()}=={'spec.json','numeric.json','samples.json',*(f'{n:03d}.jpg' for n in SAMPLES)},'Unexpected proof artifact')
    return {**p,'version':VERSION,'actualRasterFrames':list(SAMPLES),'actualRasterHashes':hashes,'nativeRasterSize':list(SIZE),'rasterVisualApprovalRequired':True}

def collect(folder,raster=False,chromium=None):
    from playwright.sync_api import sync_playwright
    verify_sources()
    folder.mkdir(parents=True,exist_ok=False)
    save(folder/'spec.json',spec())
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)))
    thread=Thread(target=server.serve_forever,daemon=True);thread.start()
    origin=f'http://127.0.0.1:{server.server_port}'
    try:
        with sync_playwright() as p:
            kw={'headless':True,'args':['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-gpu-sandbox','--mute-audio']}
            if chromium:kw['executable_path']=chromium
            browser=p.chromium.launch(**kw)
            try:
                page=browser.new_page(viewport={'width':SIZE[0],'height':SIZE[1]},device_scale_factor=1);errors=[]
                page.on('pageerror',lambda e:errors.append(str(e)))
                public_module=public_world_module()
                def route_request(r):
                    url=r.request.url
                    if url==origin+'/'+WORLD_MODULE:
                        # Keep historical source on disk untouched and use a
                        # hash-bound in-memory dimension-only derivative.
                        r.fulfill(status=200,content_type='application/javascript; charset=utf-8',body=public_module)
                    elif url.startswith((origin+'/','blob:','data:')):r.continue_()
                    else:r.abort()
                page.route('**/*',route_request)
                page.goto(origin+'/'+PAGE);page.wait_for_function('window.ready===true',timeout=180000)
                size=page.evaluate('()=>{const c=document.querySelector("canvas");return c?[c.width,c.height]:null}')
                require(size==list(SIZE),'Native canvas backing buffer is not 1080x1920')
                m=page.evaluate('()=>window.setup()')
                rows=page.evaluate('()=>Array.from({length:152},(_,i)=>window.sample(i))')
                seek=page.evaluate('ns=>ns.map(n=>window.sample(n))',list(SEEKS))
                raw={'meta':m,'rows':rows,'seek':seek};save(folder/'numeric.json',raw)
                receipt=audit_rows(raw)
                if raster:
                    samples=[]
                    for n in SAMPLES:
                        require(page.evaluate('()=>{const c=document.querySelector("canvas");return [c.width,c.height]}')==list(SIZE),'Native canvas changed dimensions')
                        x=page.evaluate('n=>window.draw(n)',n);data=base64.b64decode(x.pop('jpeg'),validate=True);image_check(data)
                        name=f'{n:03d}.jpg';x.update(n=n,file=name,sha256=digest(data));(folder/name).write_bytes(data);samples.append(x)
                    save(folder/'samples.json',samples)
                require(not errors,'Actual browser errors '+str(errors))
            finally:browser.close()
    finally:server.shutdown();server.server_close()
    return audit(folder) if raster else {**receipt,'actualRasterFrames':[],'nativeCanvasSize':size,'native1080ModuleSha256':WORLD_PUBLIC_SHA}

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('command',choices=['verify-source','verify-all','numeric','render','audit']);ap.add_argument('folder',type=Path,nargs='?');ap.add_argument('--chromium',default=os.environ.get('CHROMIUM_PATH'));ap.add_argument('--receipt',type=Path);a=ap.parse_args()
    if a.command.startswith('verify-'):out=verify_sources(provisioned=a.command=='verify-all')
    else:
        require(a.folder is not None,'Proof folder required')
        out=audit(a.folder) if a.command=='audit' else collect(a.folder,a.command=='render',a.chromium)
    if a.receipt:save(a.receipt,out)
    print(json.dumps(out,indent=2))
