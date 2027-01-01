import json
from airflow import Air, gust
air=Air(json.load(open("wick.json"))) 
import json,math,subprocess,wave
from PIL import Image,ImageDraw,ImageFont
import numpy as np
base=Image.open('plate.png').convert('RGB')
pts=json.load(open('face.json'))
A=[];B=[]
for (x,y),(u,v) in zip([(-.35,.35),(.35,.35),(.35,-.35),(-.35,-.35)],pts):
 A.extend([[x,y,1,0,0,0,-x*u,-y*u],[0,0,0,x,y,1,-x*v,-y*v]])
 B.extend([u,v])
H=np.r_[np.linalg.solve(A,B),1].reshape(3,3)
def point(x,y):
 u,v,w=H@[x,y,1];return round(u/w),round(v/w)
rate=48000
rng=np.random.default_rng(42)
audio=np.zeros(rate*6)
for i in range(12):
 t=np.arange(6000)/rate
 audio[i*24000:i*24000+6000]+=(.14*rng.normal(size=len(t))+.32*np.sin(2*np.pi*(1380+i%2*330)*t))*np.exp(-80*t)
t=np.arange(len(audio))/rate
audio+=.06*np.sin(2*np.pi*(42*t+7*t*t))*np.exp(-((t-3)*2)**2)
noise=rng.normal(size=len(t))
wind=np.convolve(noise,np.ones(100)/10,mode="same")-np.convolve(noise,np.ones(500)/50,mode="same")
audio+=.048*wind*np.interp(t,np.arange(721)/120,[abs(gust(j/120)) for j in range(721)])*np.minimum(1,np.minimum(t,6-t)*10)
with wave.open('tick.wav','wb') as out:
 out.setparams((1,2,rate,0,'NONE','NONE'));out.writeframes((audio.clip(-1,1)*32000).astype('<i2').tobytes())
p=subprocess.Popen('ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i tick.wav -c:v libx264 -threads 5 -preset veryfast -crf 16 -pix_fmt yuv420p -c:a aac -movflags +faststart preview.mp4'.split(),stdin=subprocess.PIPE)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',52)
for i in range(180):
 im=base.copy();d=ImageDraw.Draw(im)
 k=min(i//15,12-i//15)
 for deg,L,width,color in [(300,.156,.014,'#211911'),(52,.227,.009,'#211911'),(156+6*k,.294,.004,'#911615')]:
  a=math.radians(deg)
  def polar(l,w):return point(l*math.sin(a)+w*math.cos(a),l*math.cos(a)-w*math.sin(a))
  assert math.hypot(L,width)<.305
  d.polygon([polar(-.045,width),polar(.79*L,width),polar(L,0),polar(.79*L,-width),polar(-.045,-width)],fill=color)
 x,y=point(0,0);d.ellipse((x-11,y-11,x+11,y+11),'#d59c48','#362114',3)
 air.draw(im)
 f=.36*(1-math.cos(i*math.pi/179))/2
 im=im.resize(base.size,Image.Resampling.BICUBIC,box=(68*f,100*f,1080-68*f,1920-142*f))
 d=ImageDraw.Draw(im)
 d.text((540,1760),'Ghadi aage badhi...' if i<90 else 'Phir waqt palat gaya.',font=font,anchor='mm',fill='#fff1cc',stroke_width=4,stroke_fill='#180f09')
 p.stdin.write(im.tobytes())
p.stdin.close()
assert p.wait()==0
