"""Exact F01 already-held phone at ear. No literal pickup, call, lip-sync."""
import math
ASSET='Female_Adult_01'
MODEL_SHA='7babb8654de360c819570a4e0ebf81484e23e81b00811f5ecd22917986fa83e7'
ANIM_SHA='325d452b39c233d428043fa6ba1b9a17338217e5a92532fdf411c66e390c2a76'
POSITION=[.1161240574503008,.03588864589689617,.014800475134802114]
QUATERNION=[-.000011944028234360277,.0068861897137807255,-.0584107989574016,.9982688810204013]
OUTER_HALF=[.058,.005,.027]
SOURCE_START=140
FRAMES=71
def num(x):return type(x) in (int,float) and math.isfinite(x)
def bound(x,a,b):return num(x) and a<=x<=b
def vector(v,n):return isinstance(v,list) and len(v)==n and all(num(x) for x in v)
def eligible_phone(q):
 return q.get('rocketbox_asset')==ASSET and q.get('rocketbox_prop')=='held-phone-v1' and type(q.get('rocketbox_frames')) is int and q['rocketbox_frames']==FRAMES and type(q.get('rocketbox_source_start')) is int and q['rocketbox_source_start']==SOURCE_START
def apply_phone(q):
 out={**q,'rocketbox_prop':'held-phone-v1','rocketbox_source_start':SOURCE_START}
 if not eligible_phone(out):raise ValueError('Held phone accepts only exact F01 verified source window')
 return out
def verify_phone_meta(q,m):
 if not eligible_phone(q) or m.get('modelSha256')!=MODEL_SHA or m.get('animSha256')!=ANIM_SHA:raise ValueError('Changed held-phone model/animation pin')
 p=m.get('prop',{});b=p.get('bounds',{})
 exact={'version':'held-phone-v1','sourceStart':SOURCE_START,'verifiedSourceFrames':FRAMES,'position':POSITION,'quaternion':QUATERNION,'outerHalf':OUTER_HALF,'hand':'right','bounds':b}
 if p!=exact or not isinstance(b,dict) or set(b)!=set(('min','max')) or not vector(b['min'],3) or not vector(b['max'],3):raise ValueError('Held-phone calibration changed')
 # Actual rendered body + screen + camera bump geometry, not nominal size.
 for got,expected in [(b['min'],[-.058,-.0048,-.027]),(b['max'],[.058,.0037,.027])]:
  if any(abs(x-y)>1e-7 for x,y in zip(got,expected)):raise ValueError('Rendered phone geometry changed')
def verify_phone_row(q,n,row,cam):
 e=row.get('propEvidence',{});s=e.get('summary',{});p=cam.get('propProjection',{})
 if e.get('sourceFrame')!=SOURCE_START+n or e.get('handCount')!=522 or e.get('faceCount')!=2097 or type(e.get('near')) is not int or not 20<=e['near']<=522 or not bound(e.get('hPen'),0,.004) or not bound(e.get('fPen'),0,.002) or not bound(e.get('handGap'),0,.004) or not bound(e.get('faceGap'),0,.025) or not bound(e.get('matrixError'),0,1e-8) or not vector(e.get('position'),3) or not vector(e.get('quaternion'),4) or abs(sum(x*x for x in e['quaternion'])-1)>1e-6:raise ValueError('Actual held-phone surface/pose invalid')
 if s.get('ticks')!=n+1 or not bound(s.get('minNearHand'),20,e['near']) or not bound(s.get('maxHandPen'),e['hPen'],.004) or not bound(s.get('maxFacePen'),e['fPen'],.002) or not bound(s.get('maxFaceGap'),e['faceGap'],.025) or not bound(s.get('maxMatrixError'),e['matrixError'],1e-8):raise ValueError('Missing continuous phone contact evidence')
 if not bound(p.get('maxX'),0,.98) or not bound(p.get('maxY'),0,.98) or not bound(p.get('heightFraction'),.035,1) or p.get('framing')!='upper-body-phone-v1' or not bound(p.get('headX'),0,.85) or not bound(p.get('headY'),0,.85) or not bound(p.get('handX'),0,.90) or not bound(p.get('handY'),0,.90):raise ValueError('Phone or head/hand outside verified close framing')
 return e
