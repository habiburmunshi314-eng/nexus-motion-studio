from weather import *
import worlds
from wheels import wheel
import subprocess,json,sys,wave,functools,textwrap
from multiprocessing import Pool
from pathlib import Path
out=Path('output')
plan=json.loads((out/'plan.json').read_text())
total=sum(s['frames'] for s in plan)
@functools.lru_cache(64)
def font(z):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',z)
@functools.lru_cache(4)
def plate(n):return I.open(n+'.png').convert('RGB')
stars=[(R.random()*W,R.random()*H,R.random()*2) for i in range(1600)]
space=I.new('RGB',(W,H),(3,8,19))
d=D.Draw(space)
for j in range(280):
 r=1470-j
 d.ellipse((510-r,2730-r,510+r,2730+r),(int(6+45*exp(-((j-45)/20)**2)),int(14+136*exp(-((j-45)/27)**2)),int(35+199*exp(-((j-45)/51)**2))))
def universe(n,t,f):
 im=space.copy();d=D.Draw(im)
 for x,y,r in stars:
  x=(x-t*11*r)%W
  if (x-510)**2+(y-2730)**2<1445**2:continue
  c=int(90+62*r+20*sin(3*t+x*.02))
  d.ellipse((x,y,x+r,y+r),(c,c,min(c+28,255)))
 if n=='satellite':solids.render(im,n,t,f)
 return im
def card(t):
 im=I.new('RGB',(W,H),'#091b27');d=D.Draw(im)
 for k in range(22):
  r=178+k*28+10*sin(2*t+.4*k)
  d.arc((540-r,960-r,540+r,960+r),k*12+t*14,k*12+t*14+167,(18,53+k,77+k),3)
 return im
shade=I.new('L',(1,H))
for y in range(H):shade.putpixel((0,y),round(155*min(1,max(0,(y-1120)/340))))
shade=shade.resize((W,H))
@functools.lru_cache(60)
def wrap(txt):
 for z in range(63,28,-2):
  lines=[];line=''
  for w in txt.split():
   if font(z).getlength((line+' '+w).strip())>870 and line:lines.append(line);line=''
   line=(line+' '+w).strip()
  lines.append(line)
  if len(lines)<=3 and all(font(z).getlength(l)<=870 for l in lines):return lines,z
 raise ValueError('Caption too wide')
def frame(q,i):
 n=q['scene'];t=i/30;duration=q['frames']/30
 f=i/max(1,q['frames']-1);f=f*f*(3-2*f)
 if 'location' not in q:
  q=dict(q,location=n,layout=0,camera='push',light='twilight',action='default')
 site=q['location']
 if n=='card':im=card(t)
 elif n=='blackhole':
  im=universe('space',t,f);worlds.hole(im,t)
 elif n=='ship':
  im=scene('sea',q['layout']%100+t,t,duration,False,False)
  worlds.transport(im,q,t,f)
  if q['wet']:rain(im,t)
 elif site in worlds.NEW and n not in ('wheel','letter','room','satellite'):
  im=worlds.landscape(q,f,t)
  if n=='plane':worlds.transport(im,q,t,f)
  if n=='book':worlds.book(im,f)
  if n=='walk':man(D.Draw(im,'RGBA'),t*min(1,4/duration),0)
  if n=='house':put(im,cabin,540,1380,875)
  if site=='ice':
   d=D.Draw(im,'RGBA')
   for x,y,r in stars[:650]:
    x=(x-74*r*t)%W;y=(y+82*r*t)%H
    d.ellipse((x,y,x+2*r,y+2*r),(236,247,255,144))
  elif q['wet'] and site!='library':rain(im,t)
 elif n=='plane':
  im=scene(site,q['layout']%90+t,t,duration,q['wet'],False)
  worlds.transport(im,q,t,f)
 elif n in ('room','letter'):im=plate(n).copy()
 elif n in ('space','satellite'):im=universe(n,t,f)
 elif n=='wheel':im=wheel(t)
 else:im=scene(n,(q['start']+i)/30,t,duration,q['wet'],q['parked'],q['layout'],q['camera'])
 if n not in ('card','wheel','truck','disc','satellite'):
  a=(.14 if n in ('room','letter','forest') else .075)*(f if q['start']%2==0 else 1-f)
  x=395*a;y=(320 if n=='forest' else 855)*a
  im=im.resize((W,H),I.Resampling.BILINEAR,(x,y,W*(1-a)+x,H*(1-a)+y))
 im.paste((2,7,15),(0,0,W,H),shade)
 d=D.Draw(im);lines,z=wrap(q['text'])
 for j,line in enumerate(lines):
  y=(970 if n=='card' else 480 if n in ('truck','disc','walk','house') else 1450)+(j-(len(lines)-1)/2)*(z+12)+16*exp(-t*18)
  d.text((510,y),line,font=font(z),anchor='mm',fill='#ffd492' if j==len(lines)-1 else 'white',stroke_width=4,stroke_fill='#09131d')
 return im
def audio():
 rng=np.random.default_rng(81);rate=48000
 with wave.open('fx.wav','wb') as wav:
  wav.setparams((1,2,rate,0,'NONE','NONE'))
  for q in plan:
   n=q['scene'];t=np.arange(q['frames']*1600)/rate
   noise=rng.standard_normal(len(t))
   def low(k):
    c=np.cumsum(np.r_[np.zeros(k),noise])
    return (c[k:]-c[:-k])/np.sqrt(k)
   a=low(127)*.008+low(27)*.047*np.exp(-8*t)
   if n in ('road','house','walk','forest','sea','truck','disc'):
    a+=low(95)*(.024+.01*np.sin(4*t))
    if q['wet']:a+=noise*.024
   if n=='truck' and not q['parked']:
    a+=(.07*np.sin(2*pi*(54*t+6*t*t))+.04*low(33))*np.exp(-.39*t)
   if n=='walk':a+=low(77)*.17*np.exp(-19*((t*1.43*min(1,4/t[-1]))%1))
   if n=='wheel':a+=low(24)*.13*np.exp(-11*(t%.61))
   if n=='plane':a+=low(52)*.064*np.sin(np.pi*t/t[-1])**2
   if n=='book':a+=low(9)*.036*np.exp(-((t-t[-1]/2)/.24)**2)
   if n in ('sea','ship'):a+=low(20)*.067*np.sin(t*2)**2
   if n=='letter':a+=noise*.019*np.exp(-5*t)
   a*=np.minimum(1,np.minimum(t,t[-1]-t)*22)
   wav.writeframes((np.tanh(1.7*a)*31000).astype('<i2').tobytes())
def segment(j):
 q=plan[j]
 p=subprocess.Popen(('ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -c:v libx264 -threads 2 -preset veryfast -crf 17 -pix_fmt yuv420p clip%d.mp4'%j).split(),stdin=subprocess.PIPE)
 for i in range(q['frames']):p.stdin.write(frame(q,i).tobytes())
 p.stdin.close()
 if p.wait():raise RuntimeError('encoding failed')
 print('Finished',j+1,len(plan),q['scene'],flush=True)
if __name__=='__main__':
 audio()
 with Pool(min(3,len(plan))) as pool:pool.map(segment,range(len(plan)),chunksize=1)
 Path('clips.txt').write_text(''.join('file clip%d.mp4\n'%j for j in range(len(plan))))
 subprocess.run('ffmpeg -loglevel error -y -f concat -safe 0 -i clips.txt -i fx.wav -c:v copy -video_track_timescale 90000 -af alimiter=limit=0.9:level=0:latency=1 -c:a aac -b:a 192k -movflags +faststart output/Nexus.mp4'.split(),check=True)
