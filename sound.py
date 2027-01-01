import numpy as np,wave
R=48000
a=np.zeros(30*R)
rng=np.random.default_rng(19)
def noise(t,k):
 return np.convolve(rng.normal(size=len(t)),np.ones(k)/np.sqrt(k),'same')
def add(at,s):
 i=int(at*R);n=min(len(s),len(a)-i);a[i:i+n]+=s[:n]
t=np.arange(len(a))/R
a+=noise(t,90)*.006
for start in [0,13,26]:
 for j in range(6):
  t=np.arange(8400)/R
  s=(.25*noise(t,2)+.3*np.sin(t*2*np.pi*(1200+230*(j%2))))*np.exp(-64*t)
  if start+j<30:add(start+j,s)
  if start<26:add(start+8+j*.99,s[::-1])
 if start==26:break
 t=np.arange(3*R)/R
 for at in (start+5,start+8):
  w=noise(t,89)-noise(t,250)*.36
  add(at-1.5,w*.08*np.exp(-((t-1.5)/.58)**2))
  add(at,.32*np.sin(2*np.pi*(42*t-17*np.exp(-6*t)))*np.exp(-3*t))
 add(start+5,noise(t,5)*.09*np.exp(-6*t))
for at in [12.55,25.55]:
 t=np.arange(R)/R
 add(at,(noise(t,8)*.25+np.sin(t*2650)*.21)*np.exp(-26*t))
a[:700]*=np.linspace(0,1,700);a[-9600:]*=np.linspace(1,0,9600)
with wave.open('foley.wav','wb') as out:
 out.setparams((1,2,R,0,'NONE','NONE'));out.writeframes((a/np.max(abs(a))*29000).astype('<i2').tobytes())
