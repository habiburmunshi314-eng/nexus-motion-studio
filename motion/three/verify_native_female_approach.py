"""Fixed dormant F01 representative world test, all 152 states, NEVER renders."""
from __future__ import annotations
import argparse,asyncio,gzip,hashlib,json,math
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.async_api import async_playwright
import numpy as np
ROOT=Path(__file__).resolve().parent
PAGE='rocketbox_female_approach.html'
def hash_json(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def audit(raw):
    # Canonical digest binds exact approved current-source physics/mesh proof.
    expected=json.loads((ROOT/'rocketbox_female_approach_candidate_sources.json').read_text())['approvedCanonical']
    if hash_json(raw)!=expected:raise ValueError('Actual F01 world/actor/mesh/seek baseline changed')
    rows=raw['rows'];meta=raw['meta'];assert len(rows)==152==meta['actualMeshTicks'] and len(raw['seek'])==6
    assert all(r==rows[r['frame']]for r in raw['seek'])
    assert all(x['hard']==0 and x['minY']>=-.002 and x['screen']['count']==5563 and max(abs(x['screen'][k])for k in ('minX','maxX','minY','maxY'))<.94 for x in rows)
    return {'exactApprovedEvidence':True,'states':152,'seeks':6,'rastersRendered':0,'canonicalSha256':expected,'liveRouteAuthorized':False}
def verify_sources():
    manifest=json.loads((ROOT/'rocketbox_female_approach_candidate_sources.json').read_text())
    for f,sha in manifest['sourceFiles'].items():
        p=ROOT/f
        if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=sha:raise ValueError('Changed source dependency '+f)
async def collect(args):
    verify_sources()
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)))
    Thread(target=server.serve_forever,daemon=True).start(); origin='http://127.0.0.1:'+str(server.server_address[1])
    try:
        async with async_playwright() as p:
            opts={'headless':True,'args':['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-gpu-sandbox','--mute-audio']}
            if args.chromium:opts['executable_path']=args.chromium
            b=await p.chromium.launch(**opts)
            try:
                page=await b.new_page(viewport={'width':432,'height':768});await page.route('**/*',lambda route:route.continue_()if route.request.url.startswith((origin+'/', 'blob:', 'data:'))else route.abort())
                await page.goto(origin+'/'+PAGE);await page.wait_for_function('window.ready===true',timeout=60000)
                m=await page.evaluate('window.setup()');rows=await page.evaluate('()=>Array.from({length:152},(_,i)=>window.sample(i))');seek=await page.evaluate('()=>[151,0,82,81,28,29].map(i=>window.sample(i))')
                raw={'meta':m,'rows':rows,'seek':seek};receipt=audit(raw)
                args.output.parent.mkdir(parents=True,exist_ok=True)
                with gzip.open(args.output,'wt')as f:json.dump(raw,f)
                print(json.dumps(receipt,indent=2))
            finally:await b.close()
    finally:server.shutdown();server.server_close()
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--chromium');ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();asyncio.run(collect(a))
