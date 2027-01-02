"""Measured fixed wooden cabin door knock (not opening), two pinned adults."""
import math
DOORS={
 'Female_Adult_01':{'sha256':'7babb8654de360c819570a4e0ebf81484e23e81b00811f5ecd22917986fa83e7','x':-.27616584414481327,'z':.5362844553451781,'samples':{'rightHand':522,'leftHand':522,'body':4519}},
 'Female_Adult_08':{'sha256':'aa224d151f61740dacb5b49c7c47b0eb7934ddb277a79c32b8030cdd99108d0f','x':-.2761443600546033,'z':.5363136169130401,'samples':{'rightHand':505,'leftHand':505,'body':4377}},
}
def num(x):return type(x) in (int,float) and math.isfinite(x)
def bound(x,a,b):return num(x) and a<=x<=b
def vector(v,n):return isinstance(v,list) and len(v)==n and all(num(x) for x in v)
def eligible_door(q):
 return q.get('rocketbox_asset') in DOORS and q.get('rocketbox_prop')=='fixed-door-v1' and type(q.get('rocketbox_frames')) is int and q['rocketbox_frames']==95 and 'rocketbox_source_start' not in q
def apply_door(q):
 out={**q,'rocketbox_prop':'fixed-door-v1'}
 if not eligible_door(out):raise ValueError('Fixed door only supports pinned female actors and complete 95-frame source window')
 return out
def verify_door_meta(q,m):
 if not eligible_door(q):raise ValueError('Invalid fixed-door plan')
 d=DOORS[q['rocketbox_asset']];p=m.get('prop',{});samples=p.get('samples',{})
 if samples!=d['samples'] or not all(type(x) is int for x in samples.values()):raise ValueError('Missing actual fixed-door skinned mesh samples')
 geometry=p.get('geometry',{})
 expected={'frontZ':d['z'],'centerX':d['x'],'width':.88,'height':2.06,'depth':.065}
 if not isinstance(geometry,dict) or set(geometry)!=set(expected) or not all(num(geometry[k]) and abs(geometry[k]-v)<=1e-7 for k,v in expected.items()):raise ValueError('Actual rendered door mesh geometry changed')
 if p!={'version':'fixed-door-v1','x':d['x'],'z':d['z'],'hand':'right','samples':samples,'closed':True,'geometry':geometry} or p['closed'] is not True or m.get('modelSha256')!=d['sha256']:raise ValueError('Fixed-door calibrated source or plane changed')
def verify_door_row(q,n,row,cam):
 d=DOORS[q['rocketbox_asset']];e=row.get('propEvidence',{});s=e.get('summary',{});p=cam.get('propProjection',{})
 for k,lo,hi in [('right',-.002,2),('body',.049,2),('left',.46,2)]:
  pt=e.get(k+'Point');gap=e.get(k+'Gap')
  if not vector(pt,3) or not bound(gap,lo,hi) or abs(d['z']-pt[2]-gap)>1e-7:raise ValueError('Actual fixed-door mesh/plane mismatch')
 if e['rightGap']<=.015 and (not num(e.get('rayGap')) or abs(e['rayGap']-e['rightGap'])>1e-7):raise ValueError('Actual rendered door mesh ray misses contact')
 if e['rightGap']>.015 and e.get('rayGap') is not None:raise ValueError('Unexpected near-contact ray')
 if e['rightGap']<=.015 and (abs(e['rightPoint'][0]-d['x'])>.30 or not 1.30<=e['rightPoint'][1]<=1.80):raise ValueError('Knock not on door contact zone')
 if not bound(e.get('knobClearance'),.002,2):raise ValueError('Actual knocking hand intersects knob sphere')
 if s.get('ticks')!=n+1 or not bound(s.get('minRightGap'),-.002,e['rightGap']) or not bound(s.get('minBodyGap'),.049,e['bodyGap']) or not bound(s.get('minLeftGap'),.46,e['leftGap']) or not bound(s.get('minKnobClearance'),.002,e['knobClearance']) or type(s.get('contactTicks')) is not int or not int(e['rightGap']<=.015)<=s['contactTicks']<=n+1:raise ValueError('Missing continuous door evidence')
 if n==94 and (s['minRightGap']>.005 or s['contactTicks']<5):raise ValueError('No measured full clip knock')
 if p.get('frontView') is not True or not bound(p.get('maxX'),0,.90) or not bound(p.get('maxY'),0,.90) or not bound(p.get('heightFraction'),.35,.98) or not bound(p.get('contactDepth'),-1,1) or not bound(p.get('handX'),0,.95) or not bound(p.get('handY'),0,.95) or not bound(p.get('handDepth'),-1,1) or not vector(cam.get('position'),3) or cam['position'][2]>=d['z']:raise ValueError('Actual door contact region outside camera')
 return e
