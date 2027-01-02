"""No-render independent stable-camera envelope test on actual skinned vertex bounding boxes."""
import math,json,sys
from pathlib import Path
O=[[.85,.30,1.65],[-1.58,.23,.7],[.2,.85,-1.7],[-.94,-.14,1.7],[1.5,.36,-.75]]
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def normal(a):d=math.sqrt(dot(a,a));return [x/d for x in a]
def cross(a,b):return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
def verify(r,aspect):
 out=[];scale=1.6
 for o in O:
  mx=0
  for a in r:
   t=(a['x'],a['y']+.12,a['z']);y=a['yaw'];dx=(o[0]*math.cos(y)+o[2]*math.sin(y))*scale;dz=(-o[0]*math.sin(y)+o[2]*math.cos(y))*scale;dy=o[1]*scale
   c=[t[0]+dx,t[1]+dy,t[2]+dz];forward=normal([-dx,-dy,-dz]);right=normal(cross(forward,[0,1,0]));up=cross(right,forward);f=math.tan(math.radians(46/2))
   for i in range(8):
    p=[a['bounds'][1 if i&(1<<j) else 0][j]-c[j]for j in range(3)];z=dot(p,forward);assert z>.025;mx=max(mx,abs(dot(p,right)/(z*f*aspect)),abs(dot(p,up)/(z*f)))
  assert mx<.86;out.append(mx)
 return out
if __name__=='__main__':print(json.dumps({p:{'scale':1.6,'portraitNDCPerView':verify(json.loads(Path(p).read_text()),9/16),'landscapeNDCPerView':verify(json.loads(Path(p).read_text()),16/9)}for p in sys.argv[1:]},indent=2))
