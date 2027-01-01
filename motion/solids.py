import numpy as np,ctypes,math
from math import sin,cos,pi
from PIL import Image,ImageDraw
from functools import lru_cache
raster=ctypes.CDLL('./sea.so').mesh
raster.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p]
raster.restype=None
R=.42
def motion(t):
 # 0 to 6 m/s over 2s, then coast. Body settles on damped springs.
 s=1.5*t*t if t<=2 else 6*(t-1)
 return s,s/R,.022*sin(11*t)*math.exp(-1.8*t)
def check():
 for i in range(900):
  s,a,b=motion(i/30)
  assert abs(s-a*R)<1e-7 and abs(b)<.03
@lru_cache(None)
def build(kind):
 tris=[];colors=[];groups=[]
 def quad(a,b,c,d,col,g=None):
  tris.extend([[a,b,c],[a,c,d]]);colors.extend([col,col]);groups.extend([g,g])
 def box(x,y,z,w,h,l,col):
  p=[(x+i*w/2,y+j*h/2,z+k*l/2) for k in (-1,1) for j in (-1,1) for i in (-1,1)]
  for ids in [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]:
   quad(*(p[i] for i in ids),col)
 def lathe(profile,col,origin=(0,0,0),wheel=None,N=40):
  def pt(r,h,k):
   a=2*pi*k/N;u=r*cos(a);v=r*sin(a)
   x,y,z=origin
   return (x+h,y+u,z+v) if wheel else (x+u,y+h,z+v)
  for (r,h),(q,d) in zip(profile,profile[1:]):
   for k in range(N):quad(pt(r,h,k),pt(r,h,k+1),pt(q,d,k+1),pt(q,d,k),col,wheel)
 steel=(158,180,191);dark=(18,26,36);blue=(31,86,147);glass=(26,49,68)
 if kind=='disc':
  # Bottom ring bears directly on four posts at radius 1.25 m.
  for x in (-1,1):
   for z in (-.75,.75):
    box(x,.75,z,.16,1.5,.16,(117,74,46))
    box(x,1.46,z,.24,.08,.24,steel)
  lathe([(0,1.5),(1.45,1.5),(2.13,1.66),(2.48,1.94),(2.45,2),(1.66,2.22),(1.39,2.64),(.92,2.91),(.4,3.02),(0,3.04)],steel,N=84)
  lathe([(2.48,1.92),(2.49,1.96),(2.48,1.99)],dark,N=84)
  for j in range(16):
   a=j*pi/8
   lathe([(0,-.16),(.13,-.09),(.17,0),(.12,.1),(0,.16)],glass,(1.46*sin(a),2.47,1.46*cos(a)),N=16)
 elif kind=='satellite':
  box(0,0,0,1.5,1.4,1.5,(194,141,61))
  box(0,0,0,6,.08,.08,steel)
  for side in [-1,1]:
   for j in range(7):
    for k in range(4):
     box(side*(1.22+j*.39),-.63+.42*k,0,.37,.4,.063,(47,97,170))
  lathe([(0,.69),(.13,1),(.74,1.3),(.77,1.35),(0,1.07)],steel)
 else:
  box(0,.72,0,1.50,.24,4.51,dark)
  box(0,1.00,0,1.91,.26,4.68,blue)
  box(0,1.17,1.57,1.91,.16,1.44,blue)
  box(0,1.45,.13,1.79,.74,1.51,glass)
  box(0,1.84,.13,1.97,.092,1.68,blue)
  box(0,1.14,-1.46,1.75,.06,1.64,dark)
  box(0,1.23,-2.29,1.85,.38,.1,blue)
  box(0,.739,-2.39,1.98,.13,.15,steel)
  box(0,.735,-2.48,.41,.13,.01,(218,209,176))
  for side in [-1,1]:
   x=side*.9
   for z in [-.62,.86]:box(x,1.47,z,.092,.7,.087,blue)
   box(x,1.17,.11,.14,.27,1.6,blue)
   box(x,1.23,-1.46,.13,.38,1.64,blue)
   box(x,1.42,-1.46,.14,.025,1.64,steel)
   box(side*.96,1.017,0,.023,.033,4.62,steel)
   box(side*.977,1.21,-.33,.035,.042,.22,steel)
   box(side*1.024,1.46,.67,.26,.145,.107,dark)
   for j in range(3):box(x,1.013+j*.127,-2.355,.13,.107,.04,(255,80 if j<2 else 170,38))
   for z in (-1.43,1.47):
    pivot=(R,z);center=(x,R,z)
    lathe([(0,-.115),(R-.04,-.115),(R,-.09),(R,.09),(R-.04,.115),(0,.115)],(20,25,32),center,pivot)
    for rad,offset,col in [(.273,.126,steel),(.202,.14,dark),(.092,.16,steel)]:
     lathe([(rad,0),(rad,side*offset),(0,side*offset)],col,center,pivot)
    for k in range(6):
     a=k*pi/3
     lathe([(.031,side*.141),(0,side*.145)],steel,(x,R+.15*cos(a),z+.15*sin(a)),pivot,10)
 p=np.asarray(tris,float)
 if kind!='satellite':
  assert abs(p[:,:,1].min())<1e-6
  if kind=='disc':assert abs(p[96:,:,1].min()-1.5)<1e-6
 return p,np.asarray(colors),[(g,np.array([a==g for a in groups])) for g in set(groups) if g]
def render(im,kind,t,f,wet=False,parked=False):
 p,c,parts=build(kind);p=p.copy()
 drive=kind=='truck';orbit=kind=='satellite'
 dist,angle,bounce=motion(0 if parked else t)
 yaw=(.59-.45*f if drive else -.48+.9*f)
 if drive:
  body=np.ones(len(p),bool)
  for (y,z),mask in parts:
   body[mask]=False
   a=p[mask,:,1]-y;b=p[mask,:,2]-z
   p[mask,:,1]=y+a*cos(angle)-b*sin(angle)
   p[mask,:,2]=z+a*sin(angle)+b*cos(angle)
   assert abs(p[mask,:,1].min())<.0015
  p[body,:,1]+=bounce
 if orbit:
  a=.4*sin(t*.65)
  p=p@np.array([[cos(a),sin(a),0],[-sin(a),cos(a),0],[0,0,1]])
 p=p@np.array([[cos(yaw),0,-sin(yaw)],[0,1,0],[sin(yaw),0,cos(yaw)]])
 depth=(11 if parked else 7.5+dist) if drive else (12 if orbit else 8.9)
 camY=0 if orbit else (1.8 if drive else 2.5)
 center=540+69*sin(2*pi*(f-.5)) if orbit else 540
 horizon=880+60*cos(2*pi*f) if orbit else 1180 if drive else 946
 focus=1510 if not orbit else 1320
 def project(q):
  x,y,z=np.moveaxis(q,-1,0);iz=1/(depth+z)
  return np.stack((center+focus*x*iz,horizon+focus*(camY-y)*iz,iz),axis=-1)
 if not orbit:
  d=ImageDraw.Draw(im,'RGBA')
  for j in range(12):
   theta=np.linspace(0,pi*2,45);r=1.21-j*.052
   path=project(np.stack((np.cos(theta)*r*(1.57 if drive else 2.42),theta*0,np.sin(theta)*r*2.19),axis=-1))
   d.polygon([tuple(a[:2]) for a in path],(1,4,9,18))
  if not drive:
   for a in project(p[:96].reshape(-1,3)):
    if a[1]>horizon+310:d.ellipse((a[0]-12,a[1]-3,a[0]+12,a[1]+3),(4,9,11,90))
  elif wet:
   for side in (-1,1):
    u=side*.9;v=-2.36
    px,py,_=project(np.array([u*cos(yaw)+v*sin(yaw),0,-u*sin(yaw)+v*cos(yaw)]))
    for j in range(55):
     xx=px+sin(32*j+t*8)*122/depth;yy=py+j*24/depth
     d.line((xx,yy,xx+170/depth,yy),(255,64,23,103-j*1),2)
    if not parked:
     for j in range(90):
      s=(t*2.9+j*.618)%1
      x=px+side*(.32*s+.2*s*sin(j))*focus/depth
      y=py+focus/depth*(.14*s-1.2*s*(1-s)*abs(cos(j)))
      d.line((x,y,x+2,y+1),(174,207,232,int(146*(1-s))),2)
 normal=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
 normal/=np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),1e-8)
 normal*=np.sign((normal*(np.array([0,camY,-depth])-p.mean(axis=1))).sum(axis=1,keepdims=True))
 lum=np.maximum(0,normal@[-.45,.75,-.38])
 spec=np.maximum(0,normal@[.38,.56,-.73])**20
 col=c*(.42+.79*lum[:,None])*[.85,1,1.11]+spec[:,None]*85
 col[c[:,0]==255]=c[c[:,0]==255]
 a=np.ascontiguousarray(np.column_stack([project(p).reshape(-1,9),np.clip(col,0,255)]),dtype='f')
 out=np.array(im)
 raster(a.ctypes.data,len(a),out.ctypes.data)
 im.paste(Image.fromarray(out))
