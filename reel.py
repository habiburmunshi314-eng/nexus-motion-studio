import math,json,sys,subprocess
from math import sin,cos,exp,pi
from PIL import Image,ImageFont,ImageDraw,ImageFilter,ImageChops
import numpy as np
from airflow import Air
def read(n):return json.load(open(n+'.json'))
def font(size):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',size)
shots=[
(0,'plate',1,1.1,540,820,'Is kamre mein waqt|kyun atak gaya?'),
(2.5,'dial',1.02,1.13,525,750,'Raat ke 3 bajne mein|bas kuch second...'),
(4.5,'macro',1,1.12,480,900,'Teen bajte hi|lau bujh gayi.'),
(6.45,'macro',1.45,1.18,450,650,'Phir dhuaan...|neeche lautne laga.'),
(8.1,'dial',1.18,1,540,800,'Ghadi bhi|ulti chal padi.'),
(10.7,'macro',1.1,1,460,880,'Aur lau bhi|wapas aa gayi.'),
(12.3,'plate',1.55,1.85,510,1720,'Kitaab par ek number tha.'),
(14.6,'plate',1.16,1,390,1040,'Wahi kamra.|Wahi paanch second.'),
(16.7,'dial',1.03,1.19,540,725,'Aur phir se...|raat ke 3.'),
(18,'macro',1.34,1,450,910,'Lau phir bujhi.'),
(19.45,'macro',1,1.24,470,840,'Dhuaan phir lauta.'),
(21.1,'dial',1.18,1,480,790,'Sab kuch pehle jaisa|ho raha tha...'),
(24.4,'plate',1,1.28,510,1450,'Siwaaye ek cheez ke.'),
(25.45,'plate',1.65,2.02,510,1660,'Ye 100va chakkar tha.'),
(27.45,'plate',1.26,1,510,1320,'Kya tum ye pehle bhi|dekh chuke ho?')]
plates={}
for n in ['plate','macro','dial']:
 im=Image.open(n+'.png').convert('RGB')
 if n=='plate':wick,scale,pts=read('wick'),1,read('face')
 else:
  wick,tip,pts,_=read(n);scale=(wick[1]-tip[1])/100
 A=[];B=[]
 for (x,y),(u,v) in zip([(-.35,.35),(.35,.35),(.35,-.35),(-.35,-.35)],pts):
  A.extend([[x,y,1,0,0,0,-x*u,-y*u],[0,0,0,x,y,1,-x*v,-y*v]])
  B.extend([u,v])
 H=np.r_[np.linalg.solve(A,B),1].reshape(3,3)
 cold=im.point(sum(([int(i*m) for i in range(256)] for m in (.36,.54,.81)),[]))
 plates[n]=im,cold,wick,scale,H
def ease(x):return .5-.5*cos(pi*max(0,min(1,x)))
def breeze(t):
 return .13*sin(8*t)+.06*sin(17*t)+1.69*exp(-((t-4.94)/.32)**2)
import airflow
airflow.gust=breeze
air=Air((470,1010));states=[]
for i in range(196):
 states.append((air.lean,[tuple(p) for p in air.dust]))
 for _ in range(4):air.step()
def frame(i):
 t=i/30; q=t%13; u=min(q,13-q)
 j=max(k for k,x in enumerate(shots) if x[0]<=t)
 start,n,z0,z1,cx,cy,txt=shots[j];end=shots[j+1][0] if j+1<len(shots) else 30
 frac=ease((t-start)/(end-start))
 im,cold,(wx,wy),scale,H=plates[n]
 lean,dust=states[round(u*30)]
 off=ease((u-4.96)/.23)
 dark=off*.93+(1-off)*(.068+.034*sin(27*u)+.027*sin(52*u))
 im=Image.blend(im,cold,dark)
 d=ImageDraw.Draw(im,'RGBA')
 def xy(x,y):
  a,b,c=H@[x,y,1];return round(a/c),round(b/c)
 if n!='macro':
  sec=min(5,int(u)+ease((u%1-.88)*9))
  for deg,L,w,col in [(90,.16,.013,'#251a13'),(359.5+.1*sec,.221,.009,'#38231b'),(330+6*sec,.30,.004,'#b52016')]:
   a=math.radians(deg)
   def pol(l,v):return xy(l*sin(a)+v*cos(a),l*cos(a)-v*sin(a))
   d.polygon([pol(-.043,w),pol(.8*L,w),pol(L,0),pol(.8*L,-w),pol(-.043,-w)],fill=col)
  x,y=xy(0,0);r=round(abs(xy(.014,0)[0]-x));d.ellipse((x-r,y-r,x+r,y+r),'#e3af59','#553822',3)
 if n=='plate':
  count=98+(t>=12.55)+(t>=25.55)
  stamp=Image.new('RGBA',(240,130))
  ImageDraw.Draw(stamp).text((120,65),str(count),anchor='mm',font=font(96),fill='#ffe79b',stroke_width=3,stroke_fill='#622006')
  stamp=stamp.resize((139,56)).rotate(-2,resample=Image.Resampling.BICUBIC)
  im.paste(stamp,(436,1414),stamp)
 for x,y,_,_,m,phase in dust:
  rr=m*(3 if n=='macro' else 1.8)
  d.ellipse((x-rr,y-rr,x+rr,y+rr),(255,236,189,int(m*(72+53*sin(u*3+phase)))))
 if n!='dial':
  if off<1:
   fire=Image.new('RGB',(360,320));f=ImageDraw.Draw(fire)
   h=(101+6*sin(26*u)+5*sin(42*u))*(1-off)/(1+.28*lean**2)
   def edge(v,side,width):
    return (170+(49*lean+5*sin(17*u*v))*v**1.7+side*width*sin(v**.66*pi)**.88*(1-off),240-h*v)
   for size,w,col in [(1,16,(249,82,2)),(.86,13,(255,180,30)),(.61,9,(255,238,172))]:
    f.polygon([edge(k*size/40,side,w) for side in [1,-1] for k in (range(41) if side==1 else range(40,-1,-1))],col)
   glow=fire.filter(ImageFilter.GaussianBlur(21))
   fire=ImageChops.add(fire.filter(ImageFilter.GaussianBlur(1.2)),ImageChops.add(glow,glow))
   fire=fire.resize((round(360*scale),round(320*scale)),Image.Resampling.BICUBIC)
   x,y=round(wx-170*scale),round(wy-240*scale)
   im.paste(ImageChops.add(im.crop((x,y,x+fire.width,y+fire.height)),fire),(x,y))
  if u>5:
   sm=Image.new('L',(540,960));p=ImageDraw.Draw(sm)
   for k in range(int((u-5)*160)):
    age=k/160;temp=u-age
    x=(wx+scale*(19*age+28*age*sin(9*age-4*u)+19*age*sin(5*temp)))/2
    y=(wy-scale*(135*age+37*age**2))/2
    r=scale*(.8+age*5)
    p.ellipse((x-r,y-r,x+r,y+r),int(190*exp(-1.1*age)*ease((temp-5)*9)))
   im.paste((185,204,222),(0,0,1080,1920),sm.filter(ImageFilter.GaussianBlur(3)).resize(im.size))
 z=z0+(z1-z0)*frac;w,h=1080/z,1920/z
 x=cx*(1-1/z);y=cy*(1-1/z)
 im=im.resize(im.size,Image.Resampling.BICUBIC,(x,y,min(1080,x+w),min(1920,y+h)))
 lines=txt.split('|')
 for k,line in enumerate(lines):
  size=66 if len(line)<16 else 57
  ft=font(size)
  while ft.getlength(line)>880:size-=2;ft=font(size)
  ImageDraw.Draw(im).text((515,(330 if n=='plate' and j not in [6,13] else 1470)+76*k+round(12*(1-ease((t-start)*6)))),line,font=ft,anchor='mm',fill='#ffd272' if k==len(lines)-1 else 'white',stroke_width=5,stroke_fill='#100c0c')
 return im
if __name__=='__main__':
 if 'sample' in sys.argv:
  for j,i in enumerate([18,104,147,187,290,343,422,803]):
   frame(i).resize((216,384)).save('/tmp/reel%d.jpg'%j)
 else:
  from multiprocessing import Pool
  def part(j):
   p=subprocess.Popen(('ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -c:v libx264 -threads 2 -preset veryfast -crf 16 -pix_fmt yuv420p chunk%d.mp4'%j).split(),stdin=subprocess.PIPE)
   for i in range(j*90,(j+1)*90):p.stdin.write(frame(i).tobytes())
   p.stdin.close()
   assert p.wait()==0
   print(j,flush=True)
  with Pool(3) as pool:pool.map(part,range(10))
  open('clips.txt','w').writelines('file chunk%d.mp4\n'%i for i in range(10))
  subprocess.run('ffmpeg -loglevel error -y -f concat -safe 0 -i clips.txt -i foley.wav -c:v copy -c:a aac -b:a 192k -movflags +faststart Loop-100.mp4'.split(),check=True)
