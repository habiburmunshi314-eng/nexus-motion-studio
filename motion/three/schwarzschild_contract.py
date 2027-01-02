"""Independent Schwarzschild numerical and actual GPU ray evidence validation.
Normalized illustrative scene, not an observational reconstruction or ray-tracing precision guarantee.
"""
from math import sin,cos,tan,asin,sqrt,hypot,isfinite,pi
import hashlib,json
VERSION='schwarzschild-disk-v1'
SOURCE='3f11f729741bc62966dfbb029b9db633febb9b26'
UV=[[0,0],[.025,0],[.11,0],[-.12,0],[0,.18],[0,-.18],[.24,.24],[-.24,-.24],[.05,.13]]
def number(x):return type(x) in (int,float) and isfinite(x)
def almost(a,b,tol=1e-7):return number(a) and number(b) and abs(a-b)<=tol
def vector(a,b,tol=1e-7):return isinstance(a,list) and len(a)==len(b) and all(almost(x,y,tol) for x,y in zip(a,b))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def norm(a):return hypot(*a)
def scale(a,k):return [x*k for x in a]
def add(a,b):return [x+y for x,y in zip(a,b)]
def unit(a):return scale(a,1/norm(a))
def cross(a,b):return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
def expected_camera(seed,n,style):
 if type(seed) is not int or not 0<=seed<=0xffffffff or type(n) is not int or not 0<=n<180 or style not in ('push','arc','pull'):raise ValueError('Invalid Schwarzschild camera')
 f=n/179;e=f*f*(3-2*f);yaw=(seed%129-64)*.006+(e*.45 if style=='arc' else e*.1)
 r=28+(-2.2*e if style=='push' else 2*e if style=='pull' else 0);elev=.16+(seed%11-5)*.004+e*.095
 pos=[r*cos(elev)*sin(yaw),r*sin(elev),r*cos(elev)*cos(yaw)]
 fwd=unit(scale(pos,-1));br=unit(cross(fwd,[0,1,0]));bu=unit(cross(br,fwd));roll=.62+(.12*e if style=='arc' else -.08*e)
 return {'frame':n,'time':n/30,'seed':seed,'style':style,'r':r,'yaw':yaw,'elev':elev,'roll':roll,'focal':1.48,'pos':pos,'fwd':fwd,'right':add(scale(br,cos(roll)),scale(bu,sin(roll))),'up':add(scale(bu,cos(roll)),scale(br,-sin(roll)))}
def camera_digest(p,seed,n,style):
 e=expected_camera(seed,n,style)
 for k in ('frame','seed','style'):
  if p.get(k)!=e[k]:raise ValueError('Schwarzschild camera identity mismatch')
 for k in ('time','r','yaw','elev','roll','focal'):
  if not almost(p.get(k),e[k]):raise ValueError('Schwarzschild camera clock mismatch')
 for k in ('pos','fwd','right','up'):
  if not vector(p.get(k),e[k]):raise ValueError('Schwarzschild camera orientation mismatch')
 return hashlib.sha256(json.dumps([n,seed,style]+[round(e[k]*1e8) for k in ('time','r','yaw','elev','roll','focal')]+[round(v*1e8) for k in ('pos','fwd','right','up') for v in e[k]],separators=(',',':')).encode()).hexdigest()
def trace_reference(p,uv,dt=.015,all_crossings=False):
 vel=unit(add(p['fwd'],scale(add(scale(p['right'],uv[0]),scale(p['up'],uv[1])),p['focal'])))
 e1=unit(p['pos']);radial=dot(vel,e1);h=norm(cross(p['pos'],vel));r0=norm(p['pos'])
 if h<1e-10:return ('escape' if radial>0 else 'capture',[],0.)
 e2=unit(add(vel,scale(e1,-radial)));u=1/r0;w=-radial*sqrt(1-u)/h
 def f(x):return -x+1.5*x*x
 def inv(u,w):return w*w+u*u-u*u*u
 initial=inv(u,w);error=0.;angle=0.;y0=p['pos'][1];hits=[];status='limit'
 for _ in range(2000):
  if angle>=4*pi:break
  a,b=w,f(u);c,d=w+dt*b/2,f(u+dt*a/2);e,g=w+dt*d/2,f(u+dt*c/2);h,j=w+dt*g,f(u+dt*e)
  un=u+dt*(a+2*c+2*e+h)/6;wn=w+dt*(b+2*d+2*g+j)/6;an=angle+dt
  error=max(error,abs(inv(un,wn)-initial))
  if not number(un) or un>=1:status='capture';break
  if un<=0 or (un<1/90 and wn<0):status='escape';break
  y=(cos(an)*e1[1]+sin(an)*e2[1])/un
  if y*y0<0:
   frac=y0/(y0-y);rc=1/(u+(un-u)*frac)
   if all_crossings or 3<=rc<=14:hits.append(rc)
  u,w,angle,y0=un,wn,an,y
 return status,hits,error
def verify_rays(q,n,rays):
 p=expected_camera(q['layout'],n,q['blackhole_style']);c=3*sqrt(3)/2
 uvs=UV+[[tan(asin(k*c*sqrt(1-1/p['r'])/p['r']))/p['focal'],0] for k in (.9,1.1)]
 if not isinstance(rays,list) or len(rays)!=len(uvs):raise ValueError('Missing actual shader ray probes')
 captures=escapes=hits=edge_probes=0;radius_error=0.
 for a,uv in zip(rays,uvs):
  if not vector(a.get('uv'),uv):raise ValueError('Actual GPU probe direction mismatch')
  status,ref,error=trace_reference(p,uv)
  gpu=a.get('gpu',{});cpu=a.get('cpu',{})
  if gpu.get('status')!=status or cpu.get('status')!=status or not number(cpu.get('invariantError')) or cpu['invariantError']>1e-7 or error>1e-7:raise ValueError('Ray capture/escape or conserved quantity mismatch')
  captures+=status=='capture';escapes+=status=='escape'
  gr=gpu.get('firstHit')
  if not number(gr) or not vector(cpu.get('hits'),ref,.0001):raise ValueError('Disk intersection mismatch')
  if bool(gr)!=bool(ref):
   # At a sharp disk edge a finite shader step/8-bit framebuffer can
   # classify an actual boundary crossing on the opposite side. Require
   # an independently traced crossing within .15 rs of the exact edge.
   _,crossings,_=trace_reference(p,uv,all_crossings=True)
   if not any(min(abs(rv-3),abs(rv-14))<=.15 for rv in crossings) or (gr and min(abs(gr-3),abs(gr-14))>.15) or (ref and min(abs(ref[0]-3),abs(ref[0]-14))>.15):raise ValueError('Disk intersection mismatch')
   edge_probes+=1
  elif ref:
   hits+=1;radius_error=max(radius_error,abs(gr-ref[0]))
   if not 3-.055<=gr<=14.06 or abs(gr-ref[0])>.13:raise ValueError('Actual GPU disk radius error')
 if rays[-2]['gpu']['status']!='capture' or rays[-1]['gpu']['status']!='escape' or captures<2 or escapes<2 or hits<1:raise ValueError('Critical impact parameter or disk evidence missing')
 return {'rayProbes':len(rays),'capture':captures,'escape':escapes,'diskHits':hits,'edgeProbes':edge_probes,'maxRadiusError':radius_error}
def verify_meta(q,m):
 expect={'actor':None,'world':VERSION+'-'+str(q['layout'])+'-'+str(q['blackhole_group']),'seed':q['layout'],'version':VERSION,'style':q['blackhole_style'],'source':SOURCE,'shader':'schwarzschild-orbit-rk4','normalizedRs':1,'disk':[3,14],'raySteps':600}
 if any(m.get(k)!=v for k,v in expect.items()):raise ValueError('Wrong Schwarzschild illustration source/world')
 return (m['world'],m['seed'],m['style'],m['source'])
def render_row(q,n,res,meta):
 verify_meta(q,meta)
 if res.get('world')!=meta['world'] or res.get('seed')!=q['layout'] or res.get('frame')!=n or res.get('actor') is not None or res.get('illustration') is not True or res.get('renderer')!='webgl2-fullscreen':raise ValueError('Wrong rendered Schwarzschild scene')
 pose=res.get('pose',{});digest=camera_digest(pose,q['layout'],n,q['blackhole_style'])
 if not vector([res.get('pos',{}).get(k) for k in ('x','y','z')],pose['pos']):raise ValueError('Camera position mismatch')
 metrics=verify_rays(q,n,res.get('rays'))
 return {'frame':n,'pose':digest,'camera':pose,'rays':res['rays'],'metrics':metrics}
def verify_row(q,n,row):
 if row.get('frame')!=n or row.get('pose')!=camera_digest(row.get('camera',{}),q['layout'],n,q['blackhole_style']) or row.get('metrics')!=verify_rays(q,n,row.get('rays')):raise ValueError('Schwarzschild shard row mismatch')
 return row['pose']
