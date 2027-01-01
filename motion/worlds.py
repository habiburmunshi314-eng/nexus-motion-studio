"""Procedural world geometry, in metres. Positive depth points into the frame."""
from functools import lru_cache
from math import pi,sin,cos
import random
import numpy as np
from PIL import Image, ImageDraw,ImageFilter
from solids import raster
from locations import NEW
import weather
W,H=1080,1920

@lru_cache(4)
def sky(seed,place,light):
 r=np.random.default_rng(seed)
 top,base={'twilight':([17,34,66],[255,161,100]),'night':([3,8,25],[43,80,112]),'day':([40,116,178],[240,237,206])}[light]
 if place in ('mountain','ice') and light!='night':top,base=[12,47,85],[175,221,239]
 x,y=np.meshgrid(np.arange(540),np.arange(960))
 a=np.clip(y/564,0,1)**1.3
 l=np.zeros_like(a)
 for j in range(6):
  l+=np.asarray(Image.fromarray(r.standard_normal((11*2**j,4*2**j)).astype('f')).resize((540,960),Image.Resampling.BICUBIC))*.63**j
 s=np.array(top)+(np.subtract(base,top))*a[:,:,None]+l[:,:,None]*7
 dist=((x-r.uniform(100,440))**2+(y-r.uniform(240,375))**2)**.5
 s+=np.minimum(1,np.exp(-dist/62))[:,:,None]*[142,111,67]
 s[dist<34]=[255,239,181] if light!='night' else [212,228,250]
 if light=='night':
  for _ in range(580):s[r.integers(450),r.integers(540)]=r.integers(80,232)
 im=Image.fromarray(s.clip(0,255).astype('uint8')).resize((W,H),Image.Resampling.BICUBIC)
 d=ImageDraw.Draw(im)
 for j in range(5):
  z=np.arange(0,W+5,4)
  line=820+67*j+np.interp(z,np.linspace(0,W,8),r.normal(size=8))*68+r.normal(size=len(z))*3
  col=tuple((np.array(base)*(.76-.115*j)+np.array([9,13,24])*j*.32).astype(int))
  d.polygon(list(zip(z.tolist(),line.tolist()))+[(1080,1300),(0,1300)],col)
 return im

class Mesh:
 def __init__(self):
  self.p=[];self.c=[]
 def tri(self,a,b,c,color):
  self.p.append((a,b,c));self.c.append(color)
 def face(self,a,b,c,d,col):
  self.tri(a,b,c,col);self.tri(a,c,d,col)
 def block(self,x,y,z,w,h,l,col):
  p=[(x+i*w/2,y+j*h,z+k*l/2) for k in (-1,1) for j in (0,1) for i in (-1,1)]
  for ids in [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]:self.face(*(p[i] for i in ids),col)
 def arrays(self):
  p=np.asarray(self.p,dtype=float);c=np.asarray(self.c,dtype=float)
  n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
  n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-8)
  n*=np.sign((n*(-p.mean(axis=1)+[0,2,0])).sum(axis=1,keepdims=True))
  glow=c[:,0]>=250
  c*=.52+.63*np.maximum(0,(n@[-.65,.72,-.22]))[:,None]
  c[glow]=np.asarray(self.c)[glow]
  return p,c

@lru_cache(5)
def geometry(place,seed,light):
 m=Mesh();r=random.Random(seed)
 sand=place in ('desert','pyramid')
 cold=place in ('mountain','ice')
 ground=(191,132,82) if sand else (175,206,226) if cold else (51,64,54) if place=='village' else (42,51,69)
 m.face((-95,0,2),(95,0,2),(95,0,145),(-95,0,145),ground)
 if place in ('city','village'):
  urban=place=='city'
  m.face((-3,.01,2),(3,.01,2),(3,.01,100),(-3,.01,100),(36,42,53))
  for z in range(3,89,4):m.face((-.044,.015,z),(.044,.015,z),(.044,.015,z+1.8),(-.044,.015,z+1.8),(224,181,109))
  for side in [-1,1]:
   for j in range(12):
    z=7+j*6.5;x=side*(5.6+r.uniform(0,1));w=4.2
    h=r.uniform(6,19) if urban else r.uniform(2.2,3.4)
    m.block(x,0,z,w,h,5,r.choice([(75,88,111),(86,97,103),(50,69,94)]) if urban else r.choice([(176,105,65),(188,154,120),(130,83,54)]))
    if urban:
     m.block(x,h,z,3,r.uniform(.25,2),3,(47,68,82))
     m.block(x,h,z,.065,3,.065,(27,42,58))
    else:
     for k in [-1,1]:
      a=(x+k*2.5,h,z-2.8);b=(x+k*2.5,h,z+2.8)
      m.face(a,b,(x,h+1.7,z+2.8),(x,h+1.7,z-2.8),(113,53,34))
     m.tri((x-2.1,h,z-2.5),(x+2.1,h,z-2.5),(x,h+1.7,z-2.5),(166,101,56))
     m.block(x,h,z,.42,2.09,.45,(85,57,41))
    for level in range(int(h)-1):
     for k in range(5):
      col=(255,r.randrange(161,215),104) if r.random()<.4 else (34,53,72)
      a=x-side*2.11;b=z-2+k
      m.face((a,.72+level,b),(a,1.34+level,b),(a,1.34+level,b+.52),(a,.72+level,b+.52),col)
      a=x-1.85+k*.8;b=z-2.51
      m.face((a,.72+level,b),(a,1.34+level,b),(a+.49,1.34+level,b),(a+.49,.72+level,b),col)
    if j%2==0:
     a=side*3.27
     m.block(a,0,z,.07,3.6,.07,(41,44,51))
     m.block(a-side*.36,3.6,z,.8,.07,.08,(40,44,51))
     m.block(a-side*.7,3.51,z,.37,.08,.23,(255,211,129))
   for k in range(32):
    x=side*r.uniform(9,47);h=r.uniform(12,49) if urban else r.uniform(3,9)
    m.block(x,0,r.uniform(47,85),4,h,5,(85,99,125))
 elif place=='library':
  for side in [-1,1]:
   x=side*2.1
   for j in range(7):
    y=j*.68
    m.block(x,y,12,.65,.067,20,(117,61,23))
    for k in range(98):
     z=2.3+k*.194
     col=r.choice([(108,31,20),(34,84,77),(120,67,36),(42,56,81),(137,86,27)])
     h=r.uniform(.42,.59);m.block(x,y+.067,z,.53,h,.183,col)
     if j<5:m.block(x,y+h-.06,z,.54,.021,.18,(221,161,69))
   for j in range(6):m.block(x,0,2.4+j*3.6,.72,6,.14,(81,44,24))
  m.block(0,0,22,8,10,.2,(53,32,27))
  for j in range(7):
   m.block(0,4.73,3+3*j,5,.16,.2,(103,65,41))
   m.block(0,4.33,3+3*j,.24,.3,.24,(255,192,93))
  for j in range(23):m.block((j-11)*.2,0,12,.197,.025,20,(103+j%3*8,65,39))
 else:
  for side in (-1,1):
   for k in range(110):
    x=side*r.uniform(2.7,21);z=r.uniform(4.4,58);w=r.uniform(.09,.77)
    if cold:
     h=r.uniform(.7,6)*(1 if place=='ice' else .52)
     col=(r.randint(104,165),190,224) if place=='ice' else (42,80,84)
     for j in range(3):
      a=2*pi*j/3;b=a+2*pi/3
      m.tri((x+w*cos(a),0,z+w*sin(a)),(x+w*cos(b),0,z+w*sin(b)),(x+w*.35,h,z),col)
    else:m.block(x,0,z,w,w*.47,w*.74,(148,84,40))
  if place=='pyramid':
   for x,z,w in [(-5.8,28,10),(7,39,8),(-14,52,12)]:
    for j in range(44):
     sw=w*(1-j/44);h=w*1.42/44
     m.block(x,j*h,z,2*sw,h,2*sw,(r.randint(191,224),151,82))
  if sand:
   for j in range(430):
    z=r.uniform(4,42);x=r.uniform(-12,12)
    m.block(x,0,z,r.uniform(.08,.66),.006,.025,(160,100,52))
 return m.arrays()
def draw(im,p,c,x,y,z,focal,hy,light='twilight'):
 a=p-[x,y,z];depth=a[:,:,2]
 assert depth.min()>.05
 screen=np.stack([540+focal*a[:,:,0]/depth,hy-focal*a[:,:,1]/depth,1/depth],axis=2)
 if light=='night':c=c*np.where((c[:,0]>=250)[:,None],1,[.38,.49,.68])
 haze=np.clip((depth.mean(axis=1)-17)/96,0,.76)[:,None]
 colors=c*(1-haze)+haze*([56,77,104] if light=='night' else [156,151,149])
 tris=np.ascontiguousarray(np.column_stack([screen.reshape(-1,9),colors.clip(0,255)]),dtype='f')
 out=np.array(im);raster(tris.ctypes.data,len(tris),out.ctypes.data);im.paste(Image.fromarray(out))
def landscape(q,f,t):
 site=q['location'];seed=q['layout'];light=q['light']
 im=sky(seed,site,light).copy()
 if site in ('ice','mountain'):
  im.paste(weather.vista,(-int(seed%245+35*f),0))
 if site=='library':im=Image.new('RGB',(W,H),'#251c18')
 travel={'push':f,'pull':1-f,'arc':sin(f*pi)}[q['camera']]
 camera_x=.57*(2*f-1)*(-1 if seed%2 else 1)
 active=q['scene'] in ('truck','disc')
 hy=1180 if q['scene']=='truck' else 946 if q['scene']=='disc' else 1110
 if active:
  draw(im,*geometry(site,seed,light),0,1.8 if q['scene']=='truck' else 2.5,0,1510,hy,light)
 else:
  draw(im,*geometry(site,seed,light),camera_x,1.8 if site!='library' else 2.35,1.37*travel,910+115*travel,hy,light)
 if active:weather.solids.render(im,q['scene'],t,f,q['wet'],q['parked'])
 return im
@lru_cache(2)
def vehicle(kind):
 m=Mesh()
 if kind=='ship':
  for s in (-1,1):
   m.face((-3.2,-.4,s*.47),(2.4,-.4,s*.47),(3.8,.78,s*.91),(-3.4,.78,s*.91),(132,46,33))
   m.face((-3.4,.78,s*.91),(3.8,.78,s*.91),(3.8,.98,s*.91),(-3.4,.98,s*.91),(34,56,71))
  m.block(.2,.92,0,7.2,.13,1.85,(188,172,141))
  m.block(-.6,1,0,3.4,.85,1.45,(216,213,184))
  m.block(.25,1.85,0,1.5,.55,1.39,(201,195,168))
  m.block(-1.45,1.85,0,.58,1.19,.49,(171,51,26))
  m.block(-1.45,2.88,0,.62,.18,.52,(42,48,57))
  m.block(1.78,1,0,.062,2.7,.062,(42,48,57))
  for k in range(9):m.block(-2+k*.34,1.3,-.74,.19,.31,.05,(255,189,79))
  for k in range(4):m.block(-.34+k*.34,2.02,-.7,.26,.22,.05,(25,57,77))
 else:
  for j in range(24):
   a=j*pi/12;b=a+pi/12
   for x,r,z,h in [(-4,.1,-2.5,.55),(-2.5,.55,2.2,.55),(2.2,.55,3.3,.34),(3.3,.34,3.7,.03)]:
    m.face((x,r*sin(a),r*cos(a)),(z,h*sin(a),h*cos(a)),(z,h*sin(b),h*cos(b)),(x,r*sin(b),r*cos(b)),(224,231,234))
  for s in (-1,1):
   m.face((.97,0,0),(-1.9,.18,4.2*s),(-2.64,.18,4.2*s),(-.91,0,0),(145,172,190))
   m.block(-1.04,-.37,s*1.75,1.47,.51,.55,(71,99,131))
   m.tri((-2.4,.21,0),(-4,1.76,0),(-3.75,0,0),(199,64,31))
   for j in range(13):m.block(2.04-j*.34,.14,.52*s,.13,.13,.04,(27,47,68))
 return m.arrays()
def transport(im,q,t,f):
 n=q['scene'];p,c=vehicle(n)
 sink=max(0,(f-.23)/.77) if q['action']=='sink' else 0
 a=.052*sin(t*2.7)+1.22*sink if n=='ship' else .089+.072*sin(3*f)
 p=p@np.array([[cos(a),sin(a),0],[-sin(a),cos(a),0],[0,0,1]])
 if n=='plane':
  a=-.36+.42*f;p=p@np.array([[1,0,0],[0,cos(a),sin(a)],[0,-sin(a),cos(a)]])
  draw(im,p,c,2.95-5.9*f,0,-13+1.4*sin(pi*f),1040,830-205*f)
 else:
  before=im.copy()
  draw(im,p,c,1.44-2.88*f,1.2+5*sink+.12*sin(3*t),-10,1030,1020)
  d=ImageDraw.Draw(im)
  for x in range(0,1080,3):
   y=int(1130+8*sin(x/38+3*t)+4*cos(x/13+4*t))
   im.paste(before.crop((x,y,x+3,H)),(x,y))
   if 120<x<955 and sin(x/45+t*4)>.6:d.line((x,y,x+3,y-2),(177,212,221),2)
def book(im,f):
 m=Mesh()
 # Desk and binding use a shared plane. Page hinge sits on the spine.
 m.block(0,-1.08,0,8,.22,5.35,(128,70,33))
 for j in range(24):
  m.block(0,-.866,-2.55+j*.22,8,.005,.012,(66,32,16))
 m.block(0,-.861,0,5.63,.001,3.65,(65,32,22))
 m.block(0,-.86,0,5.4,.15,3.55,(116,33,20))
 for k in [-1,1]:
  m.block(k*1.32,-.71,0,2.54,.42,3.38,(224,192,143))
  for j in range(14):m.block(k*1.32,-.284,-1.29+j*.21,1.94,.012,.025,(64,46,33))
 a=.05+3.04*f
 for j in range(18):
  def pt(k,s):
   u=2.49*k/18
   return u*cos(a),-.25+u*sin(a)+.27*sin(pi*u/2.49)*sin(a),s*1.66
  m.face(pt(j,1),pt(j,-1),pt(j+1,-1),pt(j+1,1),(234,208,164))
 p,c=m.arrays();a=.81
 p=p@np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])
 draw(im,p,c,0,0,-7.7,1190,990)
def hole(im,t):
 d=ImageDraw.Draw(im,'RGBA')
 for j in range(126):
  r=250+j*2;d.ellipse((540-r,925-r,540+r,925+r),outline=(255,144,64,max(0,220-j*2)),width=3)
 d.ellipse((283,668,797,1182),(0,0,4))
 for i in range(260):
  r=275+i*1.91;a=(t*142*(275/r)**1.5+i*79)%180
  d.arc((540-r,930-.23*r,540+r,930+.23*r),a,min(180,a+67),(255,max(94,245-i),130,160),3)
