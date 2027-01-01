from PIL import Image,ImageDraw,ImageFont
from math import cos,sin,pi
import subprocess
def wheel(t):
 a=Image.new('RGB',(1080,1920),'#102639')
 d=ImageDraw.Draw(a)
 for x in range(0,1920,45):
  c='#224053' if x%180 else '#2f5063'
  d.line((0,x,1080,x),c);d.line((x,0,x,1920),c)
 def text(x,y,txt,size,color='#f3ede0'):
  d.text((x,y),txt,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',size),anchor='mm',fill=color)
 text(520,332,'STEAM LOCOMOTIVE',68)
 text(520,409,'DRIVING WHEELS     /     ILLUSTRATION',26,'#99c8dd')
 def box(x,y,w,h,c='#173448',edge='#c5e0e7',k=3):
  d.rectangle((x,y,x+w,y+h),c,edge,k)
 def circ(x,y,r,c='#173448',e='#b7d2da',w=3):
  d.ellipse((x-r,y-r,x+r,y+r),fill=c,outline=e,width=w)
 box(-8,580,1120,196)
 for x in [161,452,743,1034]:
  box(x,580,29,196)
  for j in range(7):circ(x+14,596+j*27,5)
 box(-20,742,1200,50)
 for i in range(38):circ(32*i,768,6)
 box(-20,1284,1200,18)
 box(-20,1302,1200,38)
 for i in range(10):
  x=(i*160+655*t)%1600-220
  box(x,1340,116,31)
 phase=-2.61*t+.2
 for x in [-53,530,1113]:
  y=1031
  circ(x,y,253,'#091b2c','#cee6eb',10)
  circ(x,y,231);circ(x,y,217,'#0c2232')
  for k in range(16):
   u=phase+k*pi/8
   for col,w in [('#badbe6',21),('#27526a',15)]:d.line((x,y,x+216*cos(u),y+216*sin(u)),col,w)
  circ(x,y,62);circ(x,y,39);circ(x,y,12)
  px=x+132*cos(phase);py=y+132*sin(phase)
  d.line((x,y,px,py),'#d19b56',29)
  circ(px,py,51,'#58381f','#ffc77d',6)
 box(-10,py-16,1160,32,'#a06938','#ffce80',5)
 for x in [-53,530,1113]:circ(x+132*cos(phase),py,28,'#765334','#ffda8e',7)
 return a
