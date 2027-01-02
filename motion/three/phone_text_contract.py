"""Exact already-held F01 device-reading/thumb motion; no literal typing."""
import math
ASSET='Female_Adult_01'
MODEL_SHA='7babb8654de360c819570a4e0ebf81484e23e81b00811f5ecd22917986fa83e7'
ANIM_SHA='325d452b39c233d428043fa6ba1b9a17338217e5a92532fdf411c66e390c2a76'
POSITION=[.11037738110406942,.024032446334135364,.029959273279461997]
QUATERNION=[-.004046052852419135,.05598968550529197,.07677779601111104,.995466701910722]
OUTER_HALF=[.058,.005,.027]
SOURCE_START=90
FRAMES=101
def num(x):return type(x) in (int,float) and math.isfinite(x)
def bound(x,a,b):return num(x) and a<=x<=b
def vector(v,n):return isinstance(v,list) and len(v)==n and all(num(x) for x in v)
def eligible_text_phone(q):
 return q.get('rocketbox_asset')==ASSET and q.get('rocketbox_prop')=='held-device-v1' and type(q.get('rocketbox_frames')) is int and q['rocketbox_frames']==FRAMES and type(q.get('rocketbox_source_start')) is int and q['rocketbox_source_start']==SOURCE_START
def apply_text_phone(q):
 out={**q,'rocketbox_prop':'held-device-v1','rocketbox_source_start':SOURCE_START}
 if not eligible_text_phone(out):raise ValueError('Device-reading accepts only exact F01 verified source window')
 return out
def verify_text_phone_meta(q,m):
 if not eligible_text_phone(q) or m.get('modelSha256')!=MODEL_SHA or m.get('animSha256')!=ANIM_SHA:raise ValueError('Changed device actor/animation pin')
 p=m.get('prop',{});b=p.get('bounds',{})
 exact={'version':'held-device-v1','sourceStart':SOURCE_START,'verifiedSourceFrames':FRAMES,'position':POSITION,'quaternion':QUATERNION,'outerHalf':OUTER_HALF,'hand':'right','thumbSamples':85,'otherSamples':5041,'bounds':b}
 if p!=exact or not isinstance(b,dict) or set(b)!=set(('min','max')) or not vector(b['min'],3) or not vector(b['max'],3):raise ValueError('Device grip calibration changed')
 for got,expected in [(b['min'],[-.058,-.0048,-.027]),(b['max'],[.058,.0037,.027])]:
  if any(abs(x-y)>1e-7 for x,y in zip(got,expected)):raise ValueError('Rendered device geometry changed')
def verify_text_phone_row(q,n,row,cam):
 e=row.get('propEvidence',{});s=e.get('summary',{});p=cam.get('propProjection',{});thumb=e.get('thumbPoint')
 if e.get('sourceFrame')!=SOURCE_START+n or e.get('handCount')!=522 or e.get('faceCount')!=2097 or e.get('thumbCount')!=85 or e.get('otherCount')!=5041 or type(e.get('near')) is not int or not 40<=e['near']<=522 or not bound(e.get('hPen'),0,.0045) or not bound(e.get('fPen'),0,.001) or not bound(e.get('otherPen'),0,.002) or not bound(e.get('handGap'),0,.004) or not bound(e.get('faceGap'),.08,2) or not bound(e.get('thumbScreenGap'),0,.015) or not vector(thumb,3) or thumb[1]<.0015 or not bound(e.get('screenTowardHead'),.65,1) or not bound(e.get('matrixError'),0,1e-8) or not vector(e.get('position'),3) or not bound(e.get('rawQuaternionNormError'),0,4e-6) or not vector(e.get('quaternion'),4) or abs(sum(x*x for x in e['quaternion'])-1)>1e-6:raise ValueError('Actual held-device mesh/pose invalid')
 gap=math.hypot(max(abs(thumb[0])-.054,0),max(abs(thumb[2])-.023,0),thumb[1]-.0037)
 if abs(gap-e['thumbScreenGap'])>1e-7:raise ValueError('Thumb near-screen distance inconsistent')
 if s.get('ticks')!=n+1 or not bound(s.get('minNearHand'),40,e['near']) or not bound(s.get('maxHandPen'),e['hPen'],.0045) or not bound(s.get('maxFacePen'),e['fPen'],.001) or not bound(s.get('maxOtherPen'),e['otherPen'],.002) or not bound(s.get('maxThumbGap'),e['thumbScreenGap'],.015) or not bound(s.get('minThumbGap'),0,e['thumbScreenGap']) or not bound(s.get('minScreenTowardHead'),.65,e['screenTowardHead']) or not bound(s.get('maxMatrixError'),e['matrixError'],1e-8) or not bound(s.get('maxRawQuaternionNormError'),e['rawQuaternionNormError'],4e-6) or type(s.get('nearThumbTicks')) is not int or not int(e['thumbScreenGap']<=.004)<=s['nearThumbTicks']<=n+1:raise ValueError('Missing continuous device evidence')
 if n==FRAMES-1 and (s['minThumbGap']>.004 or s['nearThumbTicks']<5):raise ValueError('Device thumb gesture lacks measured near-screen approach')
 if p.get('framing')!='upper-body-device-v1' or not bound(p.get('maxX'),0,.98) or not bound(p.get('maxY'),0,.98) or not bound(p.get('widthFraction'),0,1) or not bound(p.get('heightFraction'),0,1) or max(p['widthFraction'],p['heightFraction'])<.04 or not bound(p.get('headX'),0,.9) or not bound(p.get('headY'),0,.9) or not bound(p.get('handX'),0,.94) or not bound(p.get('handY'),0,.94):raise ValueError('Held device outside verified close framing')
 return e
