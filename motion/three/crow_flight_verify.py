from pathlib import Path
import math,json,sys
D=0.4333333373069763;DT=1/60;V=7.2;W=.055;R=V/W
N=['hips','head','tail','upperwing_L','forewing_L','hand_L','upperwing_R','forewing_R','hand_R','wing_folded_L','wing_folded_R','toe_L','toe_R']
def near(a,b,t=1e-6):assert abs(a-b)<t,(a,b)
def verify(rows):
 assert len(rows)==301;mins=100;maxMirror=maxLength=maxCycle=maxSpeed=0;heights=[];prev=None
 for k,r in enumerate(rows):
  t=k*DT;assert r['tick']==k;near(r['t'],t);near(r['phase'],t%D);near(r['x'],R*(1-math.cos(W*t)));near(r['z'],-10+R*math.sin(W*t));near(r['y'],46+.12*math.sin(.75*t));near(r['yaw'],W*t);near(r['pitch'],-math.atan(.09*math.cos(.75*t)/V));near(r['bank'],-math.atan(V*W/9.81));
  if prev:maxSpeed=max(maxSpeed,abs(math.hypot(r['x']-prev['x'],r['z']-prev['z'])/DT-V))
  pts=r['localPoints'];assert set(pts)==set(N);assert pts['head'][2]-pts['tail'][2]>.16;assert all(abs(s-.0010004043579101562)<1e-6 for a in r['wingFoldScale'] for s in a)
  for side in 'LR':
   for a,b,l in [('upperwing','forewing',.08856235),('forewing','hand',.12536705)]:
    e=abs(math.dist(pts[a+'_'+side],pts[b+'_'+side])-l);maxLength=max(maxLength,e);assert e<.000018
  for n in ['upperwing','forewing','hand']:
   a=pts[n+'_L'];b=pts[n+'_R'];err=math.dist(a,[-b[0],b[1],b[2]]);maxMirror=max(maxMirror,err);assert err<.0002
  assert pts['hand_L'][0]>.17 and pts['hand_R'][0]<-.17
  if k>=26:
   for n in N:
    e=math.dist(pts[n],rows[k-26]['localPoints'][n]);maxCycle=max(maxCycle,e);assert e<.00001
  for q in r['wingQ']:near(math.sqrt(sum(a*a for a in q)),1,5e-5)
  bb=r['bounds'];assert 0.50<bb[1][0]-bb[0][0]<1.1 and .15<bb[1][1]-bb[0][1]<.5 and .40<bb[1][2]-bb[0][2]<.65
  near(r['clearance'],bb[0][1]-max(r['ground'],r['canopy']));mins=min(mins,r['clearance']);assert r['clearance']>3
  heights.append(pts['hand_L'][1]-pts['upperwing_L'][1]);prev=r
 assert max(heights)-min(heights)>.24 and maxSpeed<.00001
 return {'ticks':len(rows),'wingbeatHz':1/D,'speedMps':V,'turnBankDeg':math.degrees(rows[0]['bank']),'maxPlanarSpeedErrorMps':maxSpeed,'minTerrainCanopyClearanceM':mins,'handRelativeFlapRangeM':[min(heights),max(heights)],'maxMirrorErrorM':maxMirror,'maxBoneLengthDeviationM':maxLength,'maxLoopPoseDeviationM':maxCycle,'travelArcM':V*5}
if __name__=='__main__':print(json.dumps({p:verify(json.loads(Path(p).read_text()))for p in sys.argv[1:]},indent=2))
