"""Independent held-cup contact guard for exact two Rocketbox drink clips.
No liquid simulation, pickup, mouth/lip-sync or named person likeness.
"""
import math
try:
 from .door_contract import eligible_door,apply_door,verify_door_meta,verify_door_row
except ImportError:
 from door_contract import eligible_door,apply_door,verify_door_meta,verify_door_row
try:
 from .phone_contract import eligible_phone,apply_phone,verify_phone_meta,verify_phone_row
except ImportError:
 from phone_contract import eligible_phone,apply_phone,verify_phone_meta,verify_phone_row
try:
 from .phone_text_contract import eligible_text_phone,apply_text_phone,verify_text_phone_meta,verify_text_phone_row
except ImportError:
 from phone_text_contract import eligible_text_phone,apply_text_phone,verify_text_phone_meta,verify_text_phone_row
CUPS={
 'Female_Adult_01':{'sha256':'7babb8654de360c819570a4e0ebf81484e23e81b00811f5ecd22917986fa83e7','radius':.027,'height':.10,'delta':[-.026,-.014,-.010],'sourceStart':60,'verifiedSourceFrames':151,'handSamples':522,'faceSamples':2097},
 'Male_Adult_01':{'sha256':'3573078d5b3dbb76eb9f3ea17f702324b0df018bacf182680bde04884ea1c183','radius':.032,'height':.10,'delta':[-.028,.032,-.022],'sourceStart':90,'verifiedSourceFrames':181,'handSamples':467,'faceSamples':1749},
}
def num(x):return type(x) in (int,float) and math.isfinite(x)
def bound(x,a,b):return num(x) and a<=x<=b
def vector(v,n):return isinstance(v,list) and len(v)==n and all(num(x) for x in v)
def eligible_prop(q):
 if q.get('rocketbox_clip')=='phone_text':return eligible_text_phone(q)
 if q.get('rocketbox_clip')=='phone_talk':return eligible_phone(q)
 if q.get('rocketbox_clip')=='knock_door':return eligible_door(q)
 if q.get('rocketbox_clip')!='drink':return 'rocketbox_prop' not in q and 'rocketbox_source_start' not in q
 c=CUPS.get(q.get('rocketbox_asset'));n=q.get('rocketbox_frames')
 return bool(c and q.get('rocketbox_prop')=='held-cup-v1' and type(n) is int and 70<=n<=c['verifiedSourceFrames'] and q.get('rocketbox_source_start')==c['verifiedSourceFrames']-n)
def apply_prop(q):
 if q.get('rocketbox_clip')=='phone_text':return apply_text_phone(q)
 if q.get('rocketbox_clip')=='phone_talk':return apply_phone(q)
 if q.get('rocketbox_clip')=='knock_door':return apply_door(q)
 if q.get('rocketbox_clip')!='drink':return q
 c=CUPS.get(q.get('rocketbox_asset'))
 if not c:raise ValueError('No calibrated cup on this model')
 n=q.get('rocketbox_frames');
 if type(n) is not int:raise ValueError('Missing held-cup world frame count')
 out={**q,'rocketbox_prop':'held-cup-v1','rocketbox_source_start':c['verifiedSourceFrames']-n}
 if not eligible_prop(out):raise ValueError('Held cup route accepts 70 through verified cap frames per source window')
 return out
def verify_prop_meta(q,m):
 if q.get('rocketbox_clip')=='phone_text':return verify_text_phone_meta(q,m)
 if q.get('rocketbox_clip')=='phone_talk':return verify_phone_meta(q,m)
 if q.get('rocketbox_clip')=='knock_door':return verify_door_meta(q,m)
 if not eligible_prop(q):raise ValueError('Invalid held cup plan')
 if q['rocketbox_clip']!='drink':
  if 'prop' in m:raise ValueError('Unexpected prop for non-prop route')
  return
 c=CUPS[q['rocketbox_asset']];p=m.get('prop',{})
 expected={'version':'held-cup-v1','radius':c['radius'],'height':c['height'],'delta':c['delta'],'sourceStart':q['rocketbox_source_start'],'verifiedSourceFrames':c['verifiedSourceFrames'],'hand':'right'}
 if p!=expected or m.get('modelSha256')!=c['sha256']:raise ValueError('Held-cup model/grip changed')
def verify_prop_row(q,n,row,cam):
 if q.get('rocketbox_clip')=='phone_text':return verify_text_phone_row(q,n,row,cam)
 if q.get('rocketbox_clip')=='phone_talk':return verify_phone_row(q,n,row,cam)
 if q.get('rocketbox_clip')=='knock_door':return verify_door_row(q,n,row,cam)
 if q.get('rocketbox_clip')!='drink':
  if 'propEvidence' in row or 'propProjection' in cam:raise ValueError('Unexpected held prop on gesture')
  return None
 c=CUPS[q['rocketbox_asset']];e=row.get('propEvidence',{});s=e.get('summary',{});p=cam.get('propProjection',{})
 if e.get('sourceFrame')!=q['rocketbox_source_start']+n or e.get('handSamples')!=c['handSamples'] or e.get('faceSamples')!=c['faceSamples'] or type(e.get('nearHand')) is not int or not 35<=e['nearHand']<=c['handSamples'] or not bound(e.get('maxPen'),0,.004) or not bound(e.get('minHand'),0,.004) or not bound(e.get('minRim'),0,1) or not bound(e.get('matrixError'),0,1e-8) or not vector(e.get('position'),3) or not vector(e.get('quaternion'),4) or abs(sum(x*x for x in e['quaternion'])-1)>1e-6:raise ValueError('Actual cup contact/rigid pose invalid')
 if s.get('ticks')!=n+1 or not bound(s.get('minNearHand'),35,e['nearHand']) or not bound(s.get('maxPenetration'),e['maxPen'],.004) or not bound(s.get('minRim'),0,e['minRim']) or not bound(s.get('maxMatrixError'),e['matrixError'],1e-8):raise ValueError('Skipped intermediate cup evidence')
 if n==q['rocketbox_frames']-1 and s['minRim']>.012:raise ValueError('Drink action never approaches head surface')
 if not bound(p.get('maxX'),0,.98) or not bound(p.get('maxY'),0,.98) or not bound(p.get('heightFraction'),.012,1):raise ValueError('Cup outside verified camera')
 return e
