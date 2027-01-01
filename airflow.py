"""Fixed-step stylised indoor air. Units: seconds, pixels, normalised gust strength."""
from math import sin,exp,cos
import random
from PIL import Image,ImageDraw,ImageFilter,ImageChops

def gust(t):
    return .09*sin(5*t)+.055*sin(13*t)+1.14*exp(-((t-1.6)/.45)**2)-.49*exp(-((t-2.8)/.43)**2)+1.32*exp(-((t-4.2)/.59)**2)

class Air:
    def __init__(self,wick):
        self.x,self.y=map(round,wick)
        self.t=self.lean=self.speed=0.
        rng=random.Random(31)
        self.dust=[[rng.uniform(-100,1180),rng.uniform(0,1690),0,0,rng.uniform(.35,1),rng.random()*6.28] for _ in range(128)]
        light=Image.new('L',(270,480))
        d=ImageDraw.Draw(light)
        for rad in range(180,0,-1):
            x,y=self.x//4,self.y//4
            d.ellipse((x-rad,y-rad,x+rad,y+rad),int(255*exp(-(rad/93)**2)))
        self.light=light.resize((1080,1920))
    def step(self):
        dt=1/120
        self.t+=dt
        wind=gust(self.t)
        self.speed+=dt*(245*(wind-self.lean)-21*self.speed)
        self.lean+=dt*self.speed
        for p in self.dust:
            x,y,u,v,m,q=p
            # Drag, gravity, small eddies, thermal updraft around the wick.
            hot=exp(-((x-self.x)/110)**2-((y-self.y+100)/320)**2)
            u+=dt*(180*wind+27*sin(3*self.t+q)-u)*4/m
            v+=dt*(55+(24*cos(self.t*2+q)-140*hot-v)*4/m)
            p[:4]=[(x+dt*u+100)%1280-100,(y+dt*v+100)%1790-100,u,v]
    def draw(self,im):
        for _ in range(4): self.step()
        t=self.t
        lean=self.lean
        pulse=.55+.23*sin(29*t)+.13*sin(47*t)-.24*abs(lean)
        mask=self.light.point(lambda a:int(a*abs(pulse)*.31))
        tint=Image.new('RGB',im.size,(116,54,13))
        lit=ImageChops.add(im,tint) if pulse>=0 else ImageChops.subtract(im,tint)
        im.paste(lit,(0,0),mask)
        d=ImageDraw.Draw(im,'RGBA')
        for x,y,_,_,m,q in self.dust:
            r=m*2.2
            d.ellipse((x-r,y-r,x+r,y+r),(255,222,150,int(m*(86+52*sin(t*3+q)))))
        fire=Image.new('RGB',(320,320))
        d=ImageDraw.Draw(fire)
        h=(98+8*sin(26*t)+4*sin(42*t))/(1+.27*lean**2)
        def edge(a,sign,width):
            return (150+(51*lean+4*sin(20*t*a))*a**1.55+sign*width*sin(a**.71*3.14159)**.85,207-h*a)
        for size,width,col in [(1,17,(245,91,4)),(.87,14,(255,194,43)),(.64,10,(255,241,177))]:
            d.polygon([edge(i*size/40,k,width) for k in [1,-1] for i in (range(41) if k==1 else range(40,-1,-1))],col)
        bloom=fire.filter(ImageFilter.GaussianBlur(23))
        fire=ImageChops.add(fire.filter(ImageFilter.GaussianBlur(1.6)),ImageChops.add(bloom,bloom))
        x,y=self.x-150,self.y-207
        im.paste(ImageChops.add(im.crop((x,y,x+320,y+320)),fire),(x,y))
if __name__=='__main__':
    a=Air((100,600))
    record=[]
    for i in range(720):
        a.step()
        record.append(a.lean)
        assert all(-100<=p[0]<1180 and -100<=p[1]<1690 for p in a.dust)
    assert -.8<min(record)<-.25 and 1<max(record)<1.65 and abs(record[-1])<.2
    print(min(record),max(record),record[-1])
