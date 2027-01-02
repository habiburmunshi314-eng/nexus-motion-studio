"""Fixed dormant native door-push/threshold sample proof, no full video or live route."""
from __future__ import annotations
import argparse,base64,hashlib,io,json,math,os
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
from functools import partial
from copy import deepcopy
ROOT=Path(__file__).resolve().parent
VERSION='native-door-push-chain-v1'
SAMPLES=(26,122)
FRAMES=176
MODEL='3573078d5b3dbb76eb9f3ea17f702324b0df018bacf182680bde04884ea1c183'
ANIM='a561be52345e83d78f624c2ddc633feffb0c569a84cb0c4675c9666564dca887'
GEOM='94d664a6e8883dd27dcacfef00f7dce28475f30f2bfcbfd067ce6979877069f8'
WORLD='door-open-671492';ACTOR='1234567890abcdef'
def die(msg):raise ValueError(msg)
def finite(v):return type(v) in (float,int) and math.isfinite(v)
def digest(b):return hashlib.sha256(b).hexdigest()
def encode(v):return json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def save(p,v):p.write_bytes(encode(v))
def read_file(path,max_size):
 if path.is_symlink() or not path.is_file() or not 0<path.stat().st_size<=max_size:die('Bad native proof artifact '+str(path))
 return path.read_bytes()
def read(path):return json.loads(read_file(path,24_000_000))
def require(x,msg):
 if not x:die(msg)
def spec():return {'version':VERSION,'frames':FRAMES,'sampleFrames':list(SAMPLES),'world':WORLD,'actor':ACTOR,'geometrySha256':GEOM,'sourceModelSha256':MODEL,'sourceAnimationSha256':ANIM,'fullVideoRendered':False,'liveRouteAuthorized':False}
def audit_rows(data,camera,normalized=True):
 r=data['records'];require(len(r)==FRAMES and len(camera)==FRAMES,'Missing original native ticks')
 c=data['calibration'];require(c['geometrySha256']==GEOM and c['fixedHinge']==[.5,0,.04] and c['meshCount']==79,'Changed actual fixed door geometry')
 g=data['farGrove'];require(g['trees']==30 and g['treeTriangles']==307240 and g['protectedVolumeIntersections']==0 and g['boundarySamples']==71 and g['terrainTriangles']==7560,'Changed actual far scenery')
 for n,x in enumerate(r):
  require(x['frame']==n and x['sourceFrame']==(0 if n<86 else min(n-86,89)), 'Changed original native clock')
  d=x['doorState'];h=x['door'];contact=x['contact'];s=x['sole'];cam=camera[n]
  require(d['worldId']==WORLD and d['id']=='door-01' and d['geometrySha256']==GEOM and d['anchor']==[.5,0,.04] and abs(d['yaw']-h['theta'])<1e-9,'Changed actual hinge identity')
  require(abs(math.dist([d['plateCenter'][0],d['plateCenter'][2]],[.5,.04])-math.hypot(.8,.005))<1e-8,'Actual plate hinge radius not constant')
  require(abs(math.dist([d['farEdge'][0],d['farEdge'][2]],[.5,.04])-math.hypot(.99,.03))<1e-8,'Actual leaf hinge radius not constant')
  require(contact['triangleTests']==7440 and contact['hardHits']==contact['leafHits']==contact['plateHits']==0,'Actual door/actor collision')
  require(all(finite(s[k]['gap']) and len(s[k]['low'])==len(s[k]['ground'])==3 for k in ('left','right')) and abs(min(s['left']['gap'],s['right']['gap']))<=.002 and max(s['left']['gap'],s['right']['gap'])<=.18,'Actual shifted shoe support invalid')
  if 18<=n<=34:require(contact['nearPalm']>=26 and abs(contact['rayGap']-.001)<1e-6 and abs(contact['minGap']-.001)<1e-6,'Actual palm/plate ray invalid')
  else:require(contact['rayGap'] is None,'Unexpected contact event')
  t=max(0,(n-18)/30);dur=16/30;acc=2.1;theta0=.5*acc*dur**2;omega0=acc*dur
  if n<=18:theta=omega=0
  elif n<=34:theta=.5*acc*t*t;omega=acc*t
  else:
   u=t-dur;theta=theta0+omega0*(1-math.exp(-.15*u))/.15;omega=omega0*math.exp(-.15*u)
  if theta>=math.pi/2:theta=math.pi/2;omega=0
  force=(22*.98*.98/3)*(acc+.15*omega)/.8 if 18<n<=34 else 0
  require(abs(h['theta']-theta)<1e-8 and abs(h['omega']-omega)<1e-8 and abs(h['contactForce']-force)<1e-8,'Changed bounded hinge profile')
  if x['ik']:require(x['ik']['error']<=.0001 and x['ik']['lengthError']<=1e-6 and x['ik']['reach']<1,'Actual hand IK anatomy mismatch')
  require(len(x['pose'])==80*7 and all(finite(v) for v in x['pose']),'Invalid actual pose')
  require(cam['maxX']<=.92 and cam['maxY']<=.92,'Actual camera cropping')
  if n:require(math.dist(r[n-1]['hip'],x['hip'])<=.075,'Actor pelvis teleported')
  if normalized:
   state=x['sceneState'];a=state['actor'];o=state['objects'][0]
   require(state['worldId']==WORLD and state['frame']==n and a['id']==ACTOR and a['sourceModelSha256']==MODEL and a['sourceAnimationSha256']==ANIM and a['root']==x['hip'] and finite(a['yaw']) and len(state['objects'])==1 and o['geometrySha256']==GEOM and o['anchor']==d['anchor'] and o['yaw']==d['yaw'] and o['plateCenter']==d['plateCenter'] and o['farEdge']==d['farEdge'],'Invalid normalized actual world/actor/hinge state')
 require(next(x['frame'] for x in r if x['door']['stop'])==72 and r[0]['hip'][2]<0 and r[-1]['hip'][2]>1.7,'Actual threshold was not crossed')
 return {'allNativeTicks':FRAMES,'actualPalmContactTicks':17,'maxActualRootStepM':max(math.dist(x['hip'],y['hip']) for x,y in zip(r,r[1:])),'sameDoorPivotAndGeometry':True,'actualThresholdCrossed':True,'allHardCollisionHits':0}
def image_check(data):
 from PIL import Image,ImageStat
 with Image.open(io.BytesIO(data)) as im:
  require(im.format=='JPEG' and im.size==(1080,1920),'Bad native smoke raster size');im.verify()
 with Image.open(io.BytesIO(data)) as im:require(max(ImageStat.Stat(im.convert('RGB').resize((32,32))).stddev)>4,'Blank actual image')
def audit(folder):
 require(read(folder/'spec.json')==spec(),'Changed smoke spec')
 d=read(folder/'numeric.json');c=read(folder/'camera.json');s=read(folder/'samples.json');proof=audit_rows(d,c)
 require(len(s)==len(SAMPLES),'Changed smoke count')
 used=set()
 for x,n in zip(s,SAMPLES):
  require(x['n']==n and x['row']==d['records'][n] and x['camera']==c[n],'Actual raster not from audited world tick')
  v=x['actorVisibility'];require(type(v['visiblePixels'])is int and type(v['actorPixels'])is int and v['actorPixels']>=35 and v['visiblePixels']<=v['actorPixels']+3 and abs(v['ratio']-min(1,v['visiblePixels']/v['actorPixels']))<1e-8 and v['ratio']>=.90,'Actor depth mask invalid')
  name=f'{n:03d}.jpg';require(x['file']==name,'Wrong JPEG filename');raw=read_file(folder/name,8_000_000);image_check(raw);h=digest(raw);require(x['sha256']==h and h not in used,'Image changed or duplicated');used.add(h)
 require(set(x.name for x in folder.iterdir())=={'spec.json','numeric.json','camera.json','samples.json',*(f'{n:03d}.jpg' for n in SAMPLES)},'Unexpected artifact set')
 return {**proof,'version':VERSION,'actualSamples':list(SAMPLES),'actualRasterHashes':sorted(used),'fullVideoRendered':False,'liveRouteAuthorized':False}
def render(folder):
 from playwright.sync_api import sync_playwright
 folder.mkdir(parents=True,exist_ok=False);save(folder/'spec.json',spec())
 server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)));Thread(target=server.serve_forever,daemon=True).start()
 try:
  with sync_playwright() as p:
   kw=dict(headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
   if os.environ.get('CHROMIUM_PATH'):kw['executable_path']=os.environ['CHROMIUM_PATH']
   b=p.chromium.launch(**kw)
   try:
    page=b.new_page(viewport={'width':1080,'height':1920});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{server.server_port}/rocketbox_door_push_chain.html');page.wait_for_function('window.ready',timeout=180000)
    d=page.evaluate('()=>window.setup()');c=page.evaluate('()=>window.auditCamera()');audit_rows(d,c);save(folder/'numeric.json',d);save(folder/'camera.json',c);samples=[]
    for n in SAMPLES:
     require(page.evaluate('n=>window.seek(n)',n)==d['records'][n],'Actual direct seek differs')
     x=page.evaluate('n=>window.draw(n)',n);raw=base64.b64decode(x.pop('jpeg'),validate=True);image_check(raw);x['file']=f'{n:03d}.jpg';x['sha256']=digest(raw);(folder/x['file']).write_bytes(raw);samples.append(x)
    require(not errors,'Native browser errors '+str(errors));save(folder/'samples.json',samples)
   finally:b.close()
 finally:server.shutdown()
 return audit(folder)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('command',choices=['render','audit']);p.add_argument('folder',type=Path);p.add_argument('--receipt',type=Path);a=p.parse_args();r=render(a.folder)if a.command=='render'else audit(a.folder)
 if a.receipt:save(a.receipt,r)
 print(json.dumps(r,indent=2))
