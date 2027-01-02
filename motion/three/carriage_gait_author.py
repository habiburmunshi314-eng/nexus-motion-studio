"""Original slow four-beat hoof stance schedule, exact source weighted vertices."""
import json,numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
from carriage_glb_accessor import load
from pathlib import Path
HERE=Path(__file__).resolve().parent
d,get=load(HERE/'assets'/'carriage'/'horse.glb'); ns=d['nodes']; J=d['skins'][0]['joints']; ibm=get(d['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
p=get(0); ids=get(3).astype(int); ws=get(4); parents={c:i for i,n in enumerate(ns) for c in n.get('children',[])}
sample=json.load(open(HERE/'carriage_hoof_samples.json'))
chains={'frontL':[20,19,18,17,16,15,14],'frontR':[28,27,26,25,24,23,22],'rearL':[6,5,4,3,2,1,0],'rearR':[13,12,11,10,9,8,7]}
phases={'rearL':0.,'frontL':.25,'rearR':.5,'frontR':.75}
# Slow .62 m/s walk; duty=.66 and cycle 1.4s yields .573m stance excursion.
speed=.62; cycle=1.4; duty=.66; bodyY=-.055
base=[]
for n in ns:
 m=np.eye(4);m[:3,:3]=Rotation.from_quat(n.get('rotation',[0,0,0,1])).as_matrix()@np.diag(n.get('scale',[1,1,1]));m[:3,3]=n.get('translation',[0,0,0]);base.append(m)
def worlds(angles,dy=0):
 mats=[m.copy()for m in base];mats[52][1,3]+=dy
 for i,a in angles.items():
  c,s=np.cos(a),np.sin(a);mats[i][:3,:3]=mats[i][:3,:3]@np.array([[1,0,0],[0,c,-s],[0,s,c]])
 W={}
 def mat(i):
  if i not in W:W[i]=mat(parents[i])@mats[i]if i in parents else mats[i]
  return W[i]
 for i in range(len(ns)):mat(i)
 return W
rest=worlds({}); binds={}
for key,ch in chains.items():
 ii=np.array(sample[key]);low=ii[p[ii,1]<p[ii,1].min()+.012];binds[key]=p[low].mean(0)
def vert(W,key):
 ii=np.array(sample[key]); sk=np.stack([W[i]for i in J])@ibm; pp=np.c_[p[ii],np.ones(len(ii))]
 return (np.einsum('nijk,nk->nij',sk[ids[ii]],pp)*ws[ii,:,None]).sum(1)[:,:3]
def targets(t,key):
 phase=(t/cycle+phases[key])%1.;half=speed*cycle*duty/2
 if phase<duty: z=half-speed*cycle*phase;lift=0;stance=True
 else:
  u=(phase-duty)/(1-duty);z=-half+2*half*(3*u*u-2*u*u*u);lift=.17*np.sin(np.pi*u)**2;stance=False
 return z,lift,stance,phase
def solve(t,key,prev=None):
 ch=chains[key];z,lift,stance,ph=targets(t,key)
 # compute weighted sole centroid over FIXED low sample indices to avoid moving min-selection.
 ii=np.array(sample[key]);low=p[ii,1]<p[ii,1].min()+.012
 goal=np.array([binds[key][0],lift+p[ii,1].min()+.003,binds[key][2]+z])
 # six pitch degrees, foot inverse cancels upper chain pitch in world.
 def anglemap(q):return dict(zip(ch[:-1],np.r_[q,-sum(q)]))
 def evaluate(q):
  W=worlds(anglemap(q),bodyY);v=vert(W,key);a=v[low].mean(0);a[1]=v[:,1].min()
  return a,W
 # favor natural front-knee/rear-hock bend, regularize source bind
 prior=np.array([.02,-.15,.22,-.03,.0]) if key.startswith('front')else np.array([.12,-.10,.16,-.08,.0])
 def cost(q):
  a,_=evaluate(q);return np.r_[(a[1:]-goal[1:])*40,(a[0]-goal[0])*10,(q-prior)*.025]
 starts=[prior]if prev is None else [prev]
 sol=min((least_squares(cost,q,bounds=(-1.15,1.15),max_nfev=40,ftol=1e-9,xtol=1e-9) for q in starts),key=lambda s:np.linalg.norm(s.fun))
 a,W=evaluate(sol.x)
 return sol.x,anglemap(sol.x),{'phase':ph,'stance':stance,'target':goal.tolist(),'actual':a.tolist(),'error':(a-goal).tolist(),'angles':sol.x.tolist()}
rows=[];prev={}
for tick in range(85):
 t=tick/60; leg={};allq={}
 for k in chains:
  q,a,stats=solve(t,k,prev.get(k));prev[k]=q;leg[k]=stats;allq.update(a)
 rows.append({'t':t,'angles':allq,'legs':leg})
json.dump({'bodyY':bodyY,'speed':speed,'cycle':cycle,'duty':duty,'rows':rows},open(HERE/'carriage_gait_regenerated.json','w'))
for k in chains:
 ss=[r['legs'][k]for r in rows];e=np.array([s['error']for s in ss]);qq=np.array([s['angles']for s in ss]);a=np.array([s['actual']for s in ss]);z=np.array([r['t']for r in rows])*speed+a[:,2];st=[s['stance']for s in ss];print(k,'max error mm',abs(e).max(0)*1000,'angle bounds',qq.min(0),qq.max(0),'joint speed jump',np.abs(np.diff(qq,axis=0)).max(),'ground min/max',a[:,1].min(),a[:,1].max())
