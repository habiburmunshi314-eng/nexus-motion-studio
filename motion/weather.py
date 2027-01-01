from PIL import Image as I,ImageDraw as D,ImageFilter as F,ImageFont,ImageChops
import numpy as np,random,math
from math import sin,cos,pi,exp
R=random.Random(81)
W,H=1080,1920
rng=np.random.default_rng(456)
def fb(w,h):
 n=np.zeros((h,w),np.float32)
 for i in range(7):
  a=rng.standard_normal((4*2**i,7*2**i)).astype('f')
  n+=np.array(I.fromarray(a).resize((w,h),I.Resampling.BICUBIC))*0.71**i
 return n
mist=I.fromarray(np.clip(65+fb(1730,420)*34,0,170).astype('uint8')).filter(F.GaussianBlur(6))
fade=I.new('L',mist.size);g=D.Draw(fade)
for y in range(420):g.line((0,y,1730,y),int(255*sin(pi*y/420)**2))
mist=ImageChops.multiply(mist,fade)
def asset(name):
 a=I.open(name+'.png').convert('RGBA');return a.crop(a.getbbox())
import solids,os
cabin=asset("cabin") if os.path.isfile("cabin.png") else None
def mud():
 y,x=np.mgrid[0:710,0:1080]
 n=fb(W,710)
 a=14+n*3.8+rng.normal(0,3,x.shape)+13*np.sin(y*.014)
 a+=40*np.exp(-((y-122)/150)**2)
 img=I.fromarray(np.clip(a[...,None]*[.62,.85,1]+[4,10,14],0,255).astype('uint8'))
 d=D.Draw(img,'RGBA')
 for j in range(2100):
  yy=R.randrange(710);xx=R.randrange(1080)
  d.line((xx,yy,xx+R.randint(4,51),yy),(141,182,200,R.randint(4,37)),1)
 return img
ground=mud()
drops=[(R.randrange(1300),R.randrange(2070),R.uniform(.34,1.1)) for _ in range(790)]
def rain(im,t):
 d=D.Draw(im,'RGBA')
 for a,b,c in drops:
  x=(a-t*1452*c)%1300-100;y=(b+t*809*c)%2070-80
  d.line((x,y,x-58*c,y+32*c),(186,224,255,int(90*c)),1+int(c>1))
def fog(im,t,y,alpha):
 x=int((t*68)%640)
 im.paste((151,183,201),(0,y,1080,y+420),mist.crop((x,0,x+W,420)).point(lambda q:q*alpha))
def put(im,a,x,y,w):
 h=int(w*a.height/a.width);q=a.resize((w,h),I.Resampling.BILINEAR)
 im.paste(q,(int(x-w/2),int(y-h)),q)
def man(d,t,cam):
 # planted feet and two-link knees
 u=t*1.43; X=94+u*91-cam*1.65; y=1374; hip=(X,y-121+4*cos(2*pi*u))
 for j in (0,1):
  p=(u+j)%2;f=int((u+j)//2)*2-j
  s=max(0,p-1);x=94-cam*1.65+91*(f+.5+2*(s*s*(3-2*s)));z=y-29*sin(pi*s)
  dx=x-X;dy=z-hip[1];L=math.hypot(dx,dy);h=math.sqrt(max(0,70**2-L**2/4))
  knee=((X+x)/2+dy*h/L,(hip[1]+z)/2-dx*h/L)
  d.line([hip,knee,(x,z-10)],(6,12,18),21,joint='curve')
  d.rounded_rectangle((x-11,z-16,x+28,z),5,(4,8,12))
 x=X+19;v=hip[1]-109
 d.polygon([(x-24,v),(x+23,v+7),(X+34,v+134),(X-45+6*sin(t*19),v+132)],(10,19,27))
 d.ellipse((x-21,v-44,x+21,v+6),(8,15,21))
 d.line([(x-21,v-18),(x-17,v-35),(x,v-43)],(107,137,146),3)
 d.line([(x-20,v+4),(x-46,v+113)],(45,65,73),4)
 d.line([(x-12,v+19),(x+9,v+61),(x+21,v+9)],(27,41,52),17)
 b=t%1.45
 if b<.32:d.ellipse((x+17-b*171,v-19-40*b,x+36-b*120,v-9),(215,241,255,int(110*(1-b/.32))))
import ctypes
surf=ctypes.CDLL('./sea.so').waves
surf.argtypes=[ctypes.c_double,ctypes.c_void_p]
surf.restype=None
vista=I.open("alpine.png").convert("RGB").point(lambda x: x if x<75 else 75+(x-75)*.61)
def water(im,t):
 a=np.zeros((1080,1080,3),dtype='uint8')
 surf(t,a.ctypes.data)
 im.paste(I.fromarray(a),(0,840))
 fog(im,t,610,.53)
def forest():
 a=I.new('RGBA',(1440,1240));d=D.Draw(a)
 r=random.Random(270)
 for x,h in [(153,1140),(360,720),(1170,930),(963,701),(555,540),(744,460),(1284,1195),(267,895)]:
  c=(7,20,28)
  d.polygon([(x-10,1240),(x,1240-h),(x+11,1240)],c)
  for i in range(140):
   u=r.uniform(.008,.87);y=1240-h+h*u
   for k in [-1,1]:
    w=k*h*(.001+u*.18)*r.uniform(.42,1.12)
    for j in range(19):
     s=j/19;xx=x+w*s;yy=y+abs(w)*(.65*s-.23*s*s)+r.uniform(-3,3)
     cc=r.choice([(7,21,27),(9,24,31),(11,27,34),(6,17,22)])
     sz=(1-s)*.021*h*min(1,u*4)+2
     d.line((xx,yy,xx+w*.09,yy-sz*.23),cc,max(1,int(sz*.45)))
     for g in [-1,1]:
      d.polygon([(xx,yy-sz*.33),(xx+w*.05,yy),(xx+sz*k*r.uniform(.43,1.35),yy+sz*g*r.uniform(.25,1.5))],cc)
 return a
cedar=forest()
bend=[];pos=.06;vel=0
for k in range(2400):
 t=k/120;force=.058+.043*sin(2.8*t)+.013*sin(5.2*t)
 vel+=(49*(force-pos)-7*vel)/120;pos+=vel/120;bend.append(pos)
def firs(t,cam):
 amt=bend[round(t*120)%2400]
 def dx(y):return 180+cam+amt*1300*(1-y/1240)**2
 patches=[]
 for y in range(0,1240,40):
  x=dx(y);u=dx(y+40)
  patches.append(((0,y,1080,y+40),(x,y,u,y+40,u+1080,y+40,x+1080,y)))
 return cedar.transform((1080,1240),I.Transform.MESH,patches,I.Resampling.BILINEAR)
def scene(n,t,l,duration,wet,parked,seed=0,camera="push"):
 dur=duration
 f=min(1,l/dur);cam=90*(f*f*(3-2*f)-.5)
 cam*=(-1 if camera=="pull" else 1)
 off=int(15+seed%285+cam*.22)
 im=I.new('RGB',(W,H));im.paste(vista,(-off,0))
 fog(im,l,168,.39);fog(im,l+1,503,.62)
 d=D.Draw(im,'RGBA')
 if n=='sea':water(im,l+seed%16)
 else:
  q=firs(l+1.7+(seed%100)/10,cam+(seed%35)-17)
  im.paste(q,(0,0),q);im.paste(ground,(0,1210))
  fog(im,l,862,.72)
  if n in ["house","walk"]:
   x=490 if n=='house' else 382 if n!='disc' else -240
   x-=cam*1.42
   w=1080 if n=='house' else 710
   put(im,cabin,x,1250,w)
   a=x-w*.5+w*.343;b=1250-w*.735
   cloud=I.new('L',(540,960));c=D.Draw(cloud)
   for j in range(64):
    f=j/64;xx=(a-(441+45*sin(l*3-f*3))*f)/2;yy=(b-16*(1-exp(-f*34))-93*f+31*f*sin(10*f-l*4))/2;r=6+31*f
    c.ellipse((xx-r,yy-r,xx+r,yy+r),int(141*(1-f)))
   im.paste((172,186,197),(0,0,W,H),cloud.filter(F.GaussianBlur(8)).resize(im.size))
   for j in range(180 if wet else 0):
    v=(j*83)%520;y=1250+v;xx=x-w*.262+sin(j*15+l*3)*(30+v*.21)
    d.line((xx,y,xx+12+41*sin(j),y),(255,150,45,int(143*(1-v/530))),3)
   
   if n=='walk':
    man(d,l*min(1,4/duration),cam)
  if n=="disc":solids.render(im,n,l,f,wet)
  if n in ['road','track','truck']:
   for k in [-1,1]:
    for i in range(144):
     z=i/144;v=1198+z*z*711;xx=520+k*(29+z*z*418)
     d.line((xx-46*z*z,v,xx+39*z*z,v-12*z),(8,15,19,173),max(1,int(8*z)))
   if n=='truck':
    solids.render(im,n,l,f,wet,parked)
    fog(im,l,915,.24 if parked else min(1.55,.21+l*.36))
  for j in range(70 if wet else 0):
   x=(j*361)%1080;y=1320+(j*127)%595;r=(l*49+j*7)%39
   d.ellipse((x-r,y-r*.15,x+r,y+r*.15),outline=(170,221,245,int(80-2*r)))
 if wet:rain(im,t)
 return im
