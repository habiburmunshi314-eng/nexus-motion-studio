from PIL import Image as I,ImageDraw as D,ImageFilter as F
import numpy as np, random, math
rng=np.random.default_rng(455)
W=1400
def noise(h,ax,ay):
 a=rng.normal(size=(ay,ax)).astype('f')
 return np.array(I.fromarray(a).resize((W,h),I.Resampling.BICUBIC))
def fb(h,n,stretch=1):
 return sum(noise(h,n*2**i,max(2,int(n*2**i/stretch)))*.56**i for i in range(7))
h=1240
y,x=np.mgrid[:h,:W]
lum=24+93*np.exp(-((y-390)/271)**2)+22*fb(h,5,.48)
out=np.clip(lum[...,None]*[.81,1.12,1.37]+[0,7,12],0,255).astype('uint8')
for j in range(3):
 H=480
 z,X=np.mgrid[:H,:W];Y=(z-195)/155
 ridge=np.interp(np.arange(W),[0,155,362,443,547,631,775,940,1170,1400],[[305,335,473,425,532,470,315,257,345,485],[260,350,216,135,175,142,220,201,310,228],[188,108,83,100,80,122,85,120,198,297]][j])
 field=fb(H,6,1.3)
 heights=(ridge[None,:]+field*39-abs(fb(H,12,2.6))*19)*np.exp(-Y**2*.67)
 gradz,gradx=np.gradient(heights)
 light=(1.1+gradx*.77-gradz*.49)/np.sqrt(1+gradx**2+gradz**2)
 yy=(757+j*24+Y*146-heights).astype(int)
 snow=np.clip((heights-298+field*33-abs(gradx)*8)*.015,0,1)
 l=57-j*15+np.maximum(0,light+.1)*(23+snow*88)+np.clip(Y,0,1)*20+field*3
 colors=np.clip(l[...,None]*[.83,1.08,1.27]+[-9,5,13],1,255).astype('uint8')
 prev=yy[0];ix=np.arange(W)
 for row,col in zip(yy,colors):
  for step in range(max(1,(row-prev).max())):
   out[np.maximum(row-step,prev).clip(0,h-1),ix]=col
  prev=row
im=I.fromarray(out);d=D.Draw(im)
for j in range(5):
 line=(np.interp(np.arange(W),[0,300,634,890,1400],[630,727,807,715,566])+j*90+noise(1,11,1)[0]*17).astype(int)
 c=(28-5*j,55-9*j,68-10*j)
 d.polygon([(0,h)]+list(enumerate(line.tolist()))+[(W,h)],c)
 for x in range(W):
  y=int(line[x]);k=int(rng.uniform(5,17+10*j))
  d.polygon([(x-k*.13,y+6),(x,y-k),(x+k*.15,y+5)],c)
im.save('alpine.png')
