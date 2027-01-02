"""Exact pinned same-cast authored walking contract. Flat dry trail only.
Independent actual shoe contact, quantized pose, source-root cycle and
bounded contact median correction evidence. No slope/run/full-physics
or perfect zero-sliding claim."""
from __future__ import annotations
from pathlib import Path
import hashlib,json,math,re
try:
 from .bridge_selector import eligible_tag as bridge_tag
except ImportError:
 from bridge_selector import eligible_tag as bridge_tag
try:
 from .walk_alias_selector import eligible_tag as walk_alias_tag
except ImportError:
 from walk_alias_selector import eligible_tag as walk_alias_tag
PINS=json.loads(Path(__file__).with_name('rocketbox_pins.json').read_text())
WALK_VERSION='rocketbox-walk-v1'
CYCLE=36
def integer(v):return type(v) is int
def number(v):return type(v) in (float,int) and math.isfinite(v)
def bounded(v,a,b):return number(v) and a<=v<=b
def vec(v,n):return isinstance(v,list) and len(v)==n and all(number(x) for x in v)
def eligible_walk(q):
 a=q.get('actor_profile');r=PINS['models'].get(q.get('rocketbox_asset'));n=q.get('rocketbox_frames');start=q.get('start');group=q.get('rocketbox_group');count=q.get('frames')
 return bool(bridge_tag(q) and walk_alias_tag(q) and q.get('rocketbox_version')==WALK_VERSION and q.get('rocketbox_clip')=='walk' and q.get('scene')=='walk' and q.get('location')=='forest' and q.get('light')=='day' and q.get('wet') is False and q.get('parked') is False and integer(q.get('crowd_count')) and q['crowd_count']==0
    and not any(q.get(k) for k in ('stationary_version','stationary_track','gait','gait_track','textured_lead','tevy_forest','rocketbox_prop','rocketbox_source_start'))
    and q.get('action') in (None,'default') and isinstance(a,dict) and isinstance(a.get('id'),str) and re.fullmatch(r'[a-f0-9]{16}',a['id'])
    and integer(a.get('age')) and 18<=a['age']<=65 and a.get('wardrobe')=='modern_neutral'
    and r and type(a.get('female')) is bool and ('female' if a['female'] else 'male')==r['sex'] and 'walk' in PINS['approvedPairs'].get(q.get('rocketbox_asset'),[])
    and integer(q.get('layout')) and 0<=q['layout']<=0xffffffff and integer(n) and 3<=n<=181 and integer(group) and group>=0 and integer(start) and start>=group and integer(count) and 1<=count<=n and start+count<=group+n
    and q.get('camera') in ('push','arc','pull'))
def walking_world_key(q):
 if not eligible_walk(q):raise ValueError('Invalid exact Rocketbox walk')
 return (WALK_VERSION,q['layout'],q['rocketbox_group'],q['rocketbox_frames'],q['rocketbox_asset'],'walk',json.dumps(q['actor_profile'],sort_keys=True,separators=(',',':')),*([q['bridge_version'],q['bridge_clause']] if q.get('bridge_version') else []),*([q['walk_alias_version'],q['walk_alias_clause']] if q.get('walk_alias_version') else []))
def walk_pose(p):
 if not isinstance(p,list) or len(p)!=567 or not all(integer(v) and abs(v)<=100000000 for v in p):raise ValueError('Invalid actual walking pose values')
 return hashlib.sha256(json.dumps(p,separators=(',',':')).encode()).hexdigest()
def verify_walk_meta(q,m):
 if not eligible_walk(q) or not isinstance(m,dict):raise ValueError('Invalid exact walking setup')
 r=PINS['models'][q['rocketbox_asset']];a=PINS['animations'][r['sex']];spec=PINS['walkBySex'][r['sex']]
 if m.get('actor')!=q['actor_profile']['id'] or not isinstance(m.get('world'),str) or m.get('asset')!=q['rocketbox_asset'] or m.get('clip')!='walk' or m.get('modelSha256')!=r['sha256'] or m.get('animSha256')!=a['sha256'] or m.get('correctionMode')!='contact-median-v1':raise ValueError('Changed walking actor/model/clip')
 if m.get('triangles')!=r['triangles'] or m.get('bones')!=80 or not integer(m.get('skinned')) or m['skinned']<2 or m.get('matches')!=spec['tracks'] or m.get('rotMatches')!=spec['tracks']-1 or m.get('cycleFrames')!=36 or not bounded(m.get('maxRestAngle'),0,.025) or not bounded(m.get('maxSeamAngle'),0,.05) or not bounded(m.get('baseHeight'),1.5,1.95) or not number(m.get('clipDuration')) or abs(m['clipDuration']-spec['duration'])>1e-5:raise ValueError('Actual Biped cycle mismatch')
 s=m.get('stride');speed=m.get('speed')
 if not vec(s,3) or not number(speed) or abs(s[0])>.12 or abs(s[1])>.07 or s[2]<=0 or abs(speed-math.hypot(s[0],s[2])/m['clipDuration'])>1e-7 or abs(speed-spec['speed'])>.015:raise ValueError('Authored forward stride/speed mismatch')
 soles=m.get('soleSamples',{})
 if set(soles)!=set(('left','right')) or not all(integer(v) and 12<=v<=3000 for v in soles.values()):raise ValueError('Missing actual shoe vertices')
 if m.get('environment')!=('woodland-bridge-v1' if q.get('bridge_version') else 'woodland-clearing-v1') or m.get('license')!='CC0' or m.get('trees')!=48 or m.get('treeTriangles')!=317298 or m.get('grassClusters')!=8500 or m.get('terrainMeshes')!=3:raise ValueError('Missing exact woodland geometry')
 if q.get('bridge_version'):
  if m.get('bridgeExtraTrees')!=36 or m.get('bridgeExtraTriangles')!=69912 or not bounded(m.get('bridgeExtraRootError'),0,.013):raise ValueError('Missing grounded lateral bridge forest')
  b=m.get('source',{})
  if m.get('bridgeVersion')!=q['bridge_version'] or b.get('sha')!='db29a777f138da421350b15dfb3fbbcaa95c24e8a6650ab0837475ac152c5359' or b.get('triangles')!=2906 or b.get('offsetY')!=-.3995 or not vec(b.get('bounds'),3) or max(abs(a-b)for a,b in zip(b['bounds'],[1.506464388953554,1.4449012614069239,4.002458333969116]))>1e-6:raise ValueError('Changed exact rendered bridge')
 elif m.get('bridgeVersion') is not None:raise ValueError('Unexpected bridge proof')
 return m
def verify_summary(s,n):
 if not isinstance(s,dict) or s.get('ticks')!=n+1 or not bounded(s.get('maxCorrection'),0,.04) or not bounded(s.get('maxRootHorizontalCorrection'),0,.45) or not bounded(s.get('maxSupportGap'),0,.002) or not bounded(s.get('minGap'),-.002,0) or not bounded(s.get('maxSwingGap'),0,.13) or not bounded(s.get('maxStep'),0,.075) or not bounded(s.get('maxSlip'),0,.022) or not bounded(s.get('maxContactDrift'),0,.055):raise ValueError('Continuous gait support/slip bound failed')
 if not integer(s.get('commonContactSamples')) or s['commonContactSamples']<0:raise ValueError('Missing actual common sole vertex sample count')
 c=s.get('contactFrames');w=s.get('swingFrames')
 if not isinstance(c,dict) or not isinstance(w,dict) or set(c)!=set(('left','right')) or set(w)!=set(('left','right')) or any(not integer(c[k]) or not integer(w[k]) or min(c[k],w[k])<0 or c[k]+w[k]!=n+1 for k in c) or not integer(s.get('doubleSupport')) or not integer(s.get('singleSupport')) or min(s['doubleSupport'],s['singleSupport'])<0 or s['doubleSupport']+s['singleSupport']!=n+1 or sum(c.values())!=s['singleSupport']+2*s['doubleSupport']:raise ValueError('Actual gait support phase count mismatch')
 return s
def verify_walk_row(q,i,offset,res,m):
 verify_walk_meta(q,m);n=i+offset;r=res.get('walk',{});camera=res.get('cameraProof',{})
 if offset!=q['start']-q['rocketbox_group'] or not integer(i) or not 0<=i<q['frames'] or r.get('frame')!=n or r.get('cycles')!=n//36 or not number(r.get('phase')) or abs(r['phase']-n%36/30)>1e-7 or res.get('actor')!=m['actor'] or res.get('modelSha256')!=m['modelSha256'] or res.get('animSha256')!=m['animSha256']:raise ValueError('Changed exact walking frame or actor')
 p=r.get('position');hip=r.get('hip');c=r.get('correction');step=r.get('step');sc=r.get('stepCorrection');tc=r.get('totalHorizontalCorrection')
 if not vec(p,3) or not vec(hip,3) or not bounded(c,-.04,.04) or abs(p[1]-c)>1e-7 or not vec(sc,2) or math.hypot(*sc)>.014001 or not vec(tc,2) or math.hypot(*tc)>.45 or not bounded(hip[0],-.9,.9) or not bounded(hip[2],-3.3,7.3) or not bounded(step,0,.075) or res.get('pos')!={'x':hip[0],'y':c,'z':hip[2]}:raise ValueError('Invalid bounded authored root placement')
 if r.get('pose')!=res.get('pose'):raise ValueError('Changed Biped pose')
 digest=walk_pose(r['pose']);contact=r.get('contact')
 if not isinstance(contact,dict) or set(contact)!=set(('left','right')):raise ValueError('Missing real shoe ray contact')
 gaps=[];support=0
 for side,v in contact.items():
  point,gp,gap=v.get('minPoint'),v.get('groundPoint'),v.get('minGap');phase=v.get('phase');count=v.get('contactVertices')
  if not vec(point,3) or not vec(gp,3) or not bounded(gap,-.002,.13) or abs(point[0]-gp[0])>1e-7 or abs(point[2]-gp[2])>1e-7 or abs(gp[1])>(.015 if q.get('bridge_version') else 1e-7) or abs(point[1]-gp[1]-gap)>1e-7 or m['soleSamples'][side]!=v.get('samples') or phase not in ('contact','swing') or not integer(count) or not 0<=count<=v['samples'] or ((phase=='contact')!=(count>0)):raise ValueError('Real sole ray geometry/support mismatch')
  if q.get('bridge_version'):
   if v.get('source') not in ('source-wooden-footbridge','riverbank-approach') or not integer(v.get('rayHits')) or not 1<=v['rayHits']<=v['samples'] or not bounded(v.get('rayError'),0,1e-6):raise ValueError('Missing actual bridge/approach vertex ray evidence')
   if v['source']=='source-wooden-footbridge' and (abs(gp[2])>2.01 or abs(gp[0])>.60):raise ValueError('Bridge contact outside deck')
   if v['source']=='riverbank-approach' and abs(gp[2])<1.90:raise ValueError('Fake approach support inside stream')
  if phase=='contact':
   support+=1
   if gap>.014:raise ValueError('Planted shoe too high')
  gaps.append(gap)
 if support not in (1,2) or support!=r.get('supportCount') or abs(min(gaps))>.002:raise ValueError('No actual supporting shoe')
 if not integer(r.get('slipSamples')) or r['slipSamples']<0 or not bounded(r.get('slipMax'),0,.022) or not bounded(r.get('slipMedian'),0,r['slipMax']) or not bounded(r.get('contactDrift'),0,.055):raise ValueError('Actual common contact vertex slip malformed')
 summary=verify_summary(r.get('summary'),n)
 if summary['maxCorrection']+1e-8<abs(c) or summary['maxRootHorizontalCorrection']+1e-8<math.hypot(*tc) or summary['maxStep']+1e-8<step or summary['maxSlip']+1e-8<r['slipMax'] or summary['maxContactDrift']+1e-8<r['contactDrift'] or summary['commonContactSamples']<r['slipSamples']:raise ValueError('Walking aggregate disagrees with actual frame')
 if not vec(camera.get('position'),3) or camera.get('target')!=[hip[0],.8 if q.get('bridge_version') else 1.075,hip[2]] or not bounded(camera.get('maxBoneX'),0,.90) or not bounded(camera.get('maxBoneY'),0,.91) or camera.get('visibleBones')!=80 or not integer(res.get('triangles')) or res['triangles']<100000:raise ValueError('Actual walking camera/framing mismatch')
 if q.get('bridge_version'):
  side={'push':0,'arc':1,'pull':2}[q['camera']];a=math.radians((31,-35,75)[side]);d=6.8 if side==2 else 5.5
  expected=[hip[0]+math.sin(a)*d,2.45,hip[2]+math.cos(a)*d]
  if max(abs(x-y)for x,y in zip(camera['position'],expected))>1e-6:raise ValueError('Changed exact bridge camera')
  if n==0 and not all(v['source']=='riverbank-approach' and v['groundPoint'][2]<-2 for v in contact.values()):raise ValueError('Bridge crossing does not start on approach bank')
  if n==154 and not all(v['source']=='riverbank-approach' and v['groundPoint'][2]>2 for v in contact.values()):raise ValueError('Bridge crossing did not reach the other bank')
 return {'frame':n,'pose':digest,'poseValues':r['pose'],'phase':r['phase'],'cycles':r['cycles'],'hip':hip,'position':p,'correction':c,'stepCorrection':sc,'totalHorizontalCorrection':tc,'contact':contact,'supportCount':support,'slipSamples':r['slipSamples'],'slipMax':r['slipMax'],'slipMedian':r['slipMedian'],'contactDrift':r['contactDrift'],'step':step,'summary':summary,'camera':camera,'triangles':res['triangles']}
def verify_compact_walk_row(q,i,offset,row,m):
 r={k:v for k,v in row.items() if k not in ('pose','poseValues','camera','triangles')};r['pose']=row.get('poseValues')
 hip=r.get('hip')
 if not vec(hip,3):raise ValueError('Missing actual walking hip')
 res={'actor':m.get('actor'),'modelSha256':m.get('modelSha256'),'animSha256':m.get('animSha256'),'walk':r,'pose':r['pose'],'pos':{'x':hip[0],'y':r['correction'],'z':hip[2]},'cameraProof':row.get('camera'),'triangles':row.get('triangles')}
 out=verify_walk_row(q,i,offset,res,m)
 if out!=row:raise ValueError('Persisted walking frame changed')
 return out
def verify_walk_step(a,b):
 if b['frame']!=a['frame']+1:raise ValueError('Discontinuous fixed walking tick')
 p=a['hip'];q=b['hip'];step=math.hypot(q[0]-p[0],q[2]-p[2]);d=math.hypot(*(b['totalHorizontalCorrection'][j]-a['totalHorizontalCorrection'][j] for j in (0,1)))
 if abs(step-b['step'])>1e-7 or d>.014001 or any(abs(b['totalHorizontalCorrection'][j]-a['totalHorizontalCorrection'][j]-b['stepCorrection'][j])>1e-7 for j in (0,1)):raise ValueError('Walking fixed step or correction discontinuity')
 x,y=a['summary'],b['summary']
 if y['commonContactSamples']!=x['commonContactSamples']+b['slipSamples'] or y['singleSupport']-x['singleSupport']!=int(b['supportCount']==1) or y['doubleSupport']-x['doubleSupport']!=int(b['supportCount']==2) or any(y['contactFrames'][s]-x['contactFrames'][s]!=int(b['contact'][s]['phase']=='contact') for s in ('left','right')):raise ValueError('Walking evidence skipped intermediate support tick')
def verify_audit(a,row,m):
 s=verify_summary(a,row['frame'])
 if any(a[k]!=row['summary'][k] for k in row['summary']) or a.get('stabilize') is not True or a.get('hip')!=row['hip']:raise ValueError('Walking aggregate differs from actual rendered end')
 samples=s['commonContactSamples']
 if samples:
  limit=.004 if row['frame']>=36 else .022
  drift_limit=.03 if row['frame']>=36 else .055
  if not bounded(a.get('slipP95'),0,limit) or not bounded(a.get('slipMean'),0,limit) or not bounded(a.get('contactDriftP95'),0,drift_limit):raise ValueError('Excess measured support sliding')
 elif a.get('slipP95') is not None or a.get('slipMean') is not None:raise ValueError('No contact sample statistics expected')
 if row['frame']>=36:
  z=row['hip'][2]+2.4
  if abs(z-row['frame']*m['speed']/30)>.45:raise ValueError('Walking progression deviates from authored root motion')
  if min(s['contactFrames'].values())<5 or min(s['swingFrames'].values())<5:raise ValueError('No alternating gait')
 return a
