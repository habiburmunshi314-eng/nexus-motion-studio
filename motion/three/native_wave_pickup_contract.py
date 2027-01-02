"""Independent exact native wave→foot-stance→slim carton proof adapter.
No production authorization. Validates actual native raw rows and normalizes
stable static fixture + one dynamic supported grasp for reusable audits.
"""
from __future__ import annotations
import math,statistics
from native_scene_track import VERSION as STATIC_VERSION,validate_track,vec3,number,integer,identifier,angle
from native_grasp_track import VERSION as GRASP_VERSION,validate_grasp_track,quat,rotation_delta
from native_continuous_scene import validate_continuous_scene
FRAMES=182;GRASP_FRAME=161
MODEL='3573078d5b3dbb76eb9f3ea17f702324b0df018bacf182680bde04884ea1c183'
WAVE='a561be52345e83d78f624c2ddc633feffb0c569a84cb0c4675c9666564dca887'
DONOR='5fdd3c2a8476c74119b4a5f1e56c74f5b3410338d8103144052a0fa7de41e2c4'
REST='3d1306e089f6374dc48fa6eb1354e94bd2ef4a8b1a90886ae23821cbfda93d3d'
RECIPE='2ff0376b29758ebf7d1f683c98fca61d522e5694bc99df4278eee2ce892c19ff'
TABLE_SHA='6283a0c87241c952b8a1a3605b055e13a8714adeb425dcc2ae96346448ddf1df'
CARTON_SHA='77d924ca6e18985f5238a48ab9c2a48ddf62ac1b0e0cffc5bb24edd089ed0d6c'
TABLE=[.2650198128914565,0,.7644494228787088]; TOP=.7267106722781135
CARTON=[.06584912786516153,.7767106722781135,.5721773052808249]
CARTON_Q=[0,-.8919915111242068,0,.4520521475254309]
DIMS=[.011170335052158139,.1,.042]
GRIP=[.12385950326266718,.08207585402510388,-.048999045651990744]
GRIP_Q=[-.9306802594365835,.3425298782435401,-.048177672982709696,.11910688070590282]
BIND_PELVIS_Q=[.5000004172325134,.500001072883606,.49999818205833435,.5000004172325134]
LEG_LENGTHS={2:.399034976959234,3:.3966890275478664,6:.399034827947673,7:.3966892361641193}
BRIDGE={'frames':60,'shift1':8,'leftEnd':23,'shift2':32,'rightEnd':47,'weightRight':.12,'weightLeft':.16,'weightZ':.09,'sag':.095,'lift':.085}
FIELDS={'frame','stage','sourceFrame','hip','headingYaw','pose','jointWorldPose','contacts','slipDistances','slipMax','soles','collisions','ownership','carton','cartonQuaternion','tablePose','tableLegs','ik','sceneState','cameraProof'}

def need(x,msg):
    if not x:raise ValueError(msg)
def near(x,y,e=1e-7):return type(x) in (int,float) and math.isfinite(x) and abs(x-y)<=e
def vnear(a,b,e=1e-7):return isinstance(a,list) and len(a)==len(b) and all(near(x,y,e) for x,y in zip(a,b))
def mod_angle(a,b):return abs(math.atan2(math.sin(a-b),math.cos(a-b)))
def unit(a):
    n=math.hypot(*a);need(n>1e-10,'Invalid zero vector');return [v/n for v in a]
def add(a,b):return [x+y for x,y in zip(a,b)]
def sub(a,b):return [x-y for x,y in zip(a,b)]
def scale(a,s):return [x*s for x in a]
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
def qmul(a,b):
    u,v=a[:3],b[:3];w,z=a[3],b[3];return add(add(scale(v,w),scale(u,z)),cross(u,v))+[w*z-dot(u,v)]
def inv(q):return [-q[0],-q[1],-q[2],q[3]]
def rotate(v,q):return qmul(qmul(unit(q),v+[0]),inv(unit(q)))[:3]
def sr(q,a):return rotation_delta(q,a)
def corners(center,q,dims):return [add(center,rotate([i*dims[0]/2,j*dims[1]/2,k*dims[2]/2],q)) for i in (-1,1) for j in (-1,1) for k in (-1,1)]
def stage(n):return ('wave',n) if n<=85 else ('bridge',n-85) if n<=145 else ('pickup',n-145)
def smooth(x):
    t=min(1,max(0,x));return t*t*(3-2*t)

def validate_native_meta(q,m):
    need(isinstance(q,dict) and q.get('rocketbox_version')=='rocketbox-wave-pickup-chain-v1' and q.get('rocketbox_clip')=='wave_step_pickup' and q.get('rocketbox_asset')=='Male_Adult_01' and q.get('rocketbox_frames')==FRAMES and q.get('persistent_table_object_id')=='table-01' and q.get('persistent_carton_object_id')=='carton-01' and vnear(q.get('table_anchor_m'),TABLE) and vnear(q.get('carton_rest_anchor_m'),CARTON) and vnear(q.get('carton_rest_quaternion'),CARTON_Q),'Wrong fixed proof native plan')
    need(isinstance(m,dict) and m.get('world')==q.get('scene_state_world_id') and m.get('actor')==q.get('actor_profile',{}).get('id') and identifier(m['actor']) and m.get('modelSha256')==MODEL and m.get('waveAnimationSha256')==WAVE and m.get('donorSha256')==DONOR and m.get('mannequinSha256')==REST and m.get('motionRecipeSha256')==RECIPE and m.get('maxFrames')==FRAMES and m.get('stageEnds')==[85,145,181] and m.get('graspFrame')==GRASP_FRAME and m.get('bridge')==BRIDGE,'Changed exact native source metadata')
    o=m.get('objects',{});t=o.get('table',{});c=o.get('carton',{})
    need(t.get('id')=='table-01' and t.get('geometrySha256')==TABLE_SHA and vnear(t.get('anchor'),TABLE) and t.get('groundedLegs')==4 and c.get('id')=='carton-01' and c.get('geometrySha256')==CARTON_SHA and vnear(c.get('restPosition'),CARTON) and vnear(c.get('restQuaternion'),CARTON_Q) and vnear(c.get('dimensions'),DIMS),'Changed actual table/carton geometry and anchor')
    p=m.get('actualProof',{});need(p.get('ticks')==FRAMES and number(p.get('maxSlip'),0,.005) and p.get('sourceSeamsExact') is True and m.get('environment')=='woodland-clearing-v1' and m.get('license')=='CC0' and m.get('terrainMeshes')==3 and m.get('trees')==48 and m.get('treeTriangles')==317298 and m.get('grassClusters')==8500,'Incomplete native original-clock proof metadata');return m

def check_camera(n,row,size):
    c=row.get('cameraProof');st,sf=stage(n);need(isinstance(c,dict) and c.get('stage')==st and c.get('n')==sf and c.get('ab')==n,'Wrong original-camera clock')
    w,h=size;need((w,h) in ((432,768),(1080,1920)), 'Unsupported proof raster dimensions')
    p=smooth((n-85)/60);z=smooth((n-145)/36);az=math.radians(-30+4*p+42*z);d=3.65-.25*p-.85*z;target=[.15,.95+.18*z,.31+.03*z];pos=[target[0]+math.sin(az)*d,1.52-.09*z,target[2]+math.cos(az)*d]
    need(vnear(c.get('cameraPosition'),pos) and vnear(c.get('target'),target),'Changed exact continuous camera path')
    f=unit(sub(target,pos));x=unit(cross(f,[0,1,0]));y=cross(x,f);tan=math.tan(math.radians(43/2));aspect=w/h
    def project(v):
        s=sub(v,pos);dep=dot(s,f);need(dep>.04 and dep<260,'Native camera subject behind/over clipping');return [dot(s,x)/(dep*tan*aspect),dot(s,y)/(dep*tan),(260+.04)/(260-.04)-2*260*.04/(260-.04)/dep]
    wp=row['jointWorldPose'];bones=[project(wp[i:i+3]) for i in range(0,560,7)];carton=[project(v) for v in corners(row['carton'],row['cartonQuaternion'],DIMS)];table=[project([TABLE[0]+i*.44/2,TOP,TABLE[2]+j*.42/2]) for i in (-1,1) for j in (-1,1)]
    def mx(ps,i):return max(abs(v[i]) for v in ps)
    def span(ps,i):return max(v[i] for v in ps)-min(v[i] for v in ps)
    need(vnear(c.get('head'),bones[13]) and isinstance(c.get('hands'),list) and len(c['hands'])==2 and vnear(c['hands'][0],bones[45]) and vnear(c['hands'][1],bones[64]) and vnear(c.get('hip'),bones[0]),'Projected native joints disagree with actual world source pose')
    expected={'cartonMaxX':mx(carton,0),'cartonMaxY':mx(carton,1),'cartonWidthPx':span(carton,0)*w/2,'cartonHeightPx':span(carton,1)*h/2,'tableMaxX':mx(table,0),'tableMaxY':mx(table,1),'boneMaxX':mx(bones,0),'boneMaxY':mx(bones,1)}
    need(all(near(c.get(k),v,1e-5) for k,v in expected.items()) and mx(carton,0)<=.94 and mx(carton,1)<=.96 and mx(table,0)<=.94 and mx(table,1)<=.96 and expected['cartonWidthPx']*432/w>=10 and expected['cartonHeightPx']*768/h>=20,'Native prop projected framing changed/too small')
    need(all(abs(v[0])<=.94 and abs(v[1])<=.96 for v in (bones[13],bones[45],bones[64])) and (st=='pickup' or (mx(bones,0)<=.90 and mx(bones,1)<=.94)),'Native actual actor out of verified camera framing');return c

def validate_native_row(q,m,row,n,previous=None,size=(1080,1920)):
    st,sf=stage(n);need(isinstance(row,dict) and set(row)==FIELDS and type(row['frame']) is int and row['frame']==n and row['stage']==st and type(row['sourceFrame']) is int and row['sourceFrame']==sf,'Missing/reordered original-clock native row')
    wp=row['jointWorldPose'];fp=row['pose'];need(isinstance(wp,list) and len(wp)==560 and all(number(x,-1000,1000) for x in wp) and all(quat(wp[i+3:i+7]) for i in range(0,560,7)) and isinstance(fp,list) and len(fp)==560 and all(type(x)is int and abs(x-v*10000)<=.500001 for x,v in zip(fp,wp)),'Invalid actual source joint geometry/pose fingerprint')
    hip=row['hip'];need(vnear(hip,wp[:3],1e-8),'Actual pelvis/world pose mismatch');basis=rotate([0,0,1],inv(unit(BIND_PELVIS_Q)));heading=rotate(basis,wp[3:7]);yaw=math.atan2(heading[0],heading[2]);need(number(row['headingYaw'],-math.pi,math.pi) and mod_angle(row['headingYaw'],yaw)<1e-6,'Actor yaw not native calibrated world pelvis')
    for i,length in LEG_LENGTHS.items():need(near(math.dist(wp[i*7:i*7+3],wp[(i+1)*7:(i+1)*7+3]),length,1e-6),'Native leg geometry length changed')
    if previous is not None:
        need(previous['frame']==n-1 and math.dist(hip,previous['hip'])<=.052 and mod_angle(row['headingYaw'],previous['headingYaw'])<=.12,'Native actor root/heading discontinuity')
        if st=='bridge':need(max(math.dist(wp[i:i+3],previous['jointWorldPose'][i:i+3]) for i in range(0,560,7))<=.055 and max(sr(wp[i+3:i+7],previous['jointWorldPose'][i+3:i+7]) for i in range(0,560,7))<=.105,'Native stance transition joint snap')
    sols=row['soles'];cs=row['contacts'];need(isinstance(sols,dict) and set(sols)=={'left','right'} and isinstance(cs,dict) and set(cs)==set(sols),'Missing actual deformed sole contacts')
    for side,s in sols.items():
        need(isinstance(s,dict) and set(s)=={'point','ground','gap'} and vec3(s['point']) and vec3(s['ground']) and near(s['ground'][0],s['point'][0]) and near(s['ground'][2],s['point'][2]) and near(s['ground'][1],0,1e-5) and near(s['point'][1]-s['ground'][1],s['gap'],1e-8) and number(s['gap'],-.002,.10),'Native sole actual ray mismatch')
        contacts=cs[side];need(isinstance(contacts,list) and len(contacts)<=290,'Malformed deformed sole contacts');ids=set()
        for p in contacts:
            need(isinstance(p,dict) and set(p)=={'id','x','y','z'} and identifier(p['id']) and p['id'] not in ids and all(number(p[k],-1000,1000) for k in ('x','y','z')) and s['gap']-.000001<=p['y']-s['ground'][1]<=.00900001,'Invalid actual contact vertex');ids.add(p['id'])
        if s['gap']<=.009000001:need(any(vnear([p['x'],p['y'],p['z']],s['point'],1e-7) for p in contacts),'Missing actual lowest sole contact vertex')
        else:need(not contacts,'Airborne sole incorrectly marked contact')
    need(abs(min(s['gap'] for s in sols.values()))<=.003 and any(cs.values()),'No actual supporting sole')
    slip=[]
    if previous is not None:
        for side in ('left','right'):
            old={p['id']:p for p in previous['contacts'][side]}
            for p in cs[side]:
                if p['id'] in old:
                    a=old[p['id']];slip.append(math.hypot(a['x']-p['x'],a['z']-p['z']))
    need(vnear(row['slipDistances'],slip,1e-8) and near(row['slipMax'],max(slip,default=0),1e-8) and max(slip,default=0)<=.005,'Changed actual planted vertex displacement evidence')
    if st=='bridge' and 1<=sf<60:
        ik=row['ik'];need(isinstance(ik,dict) and set(ik)=={'l','r'},'Missing actual stance IK support')
        for side,ind,ss in [('l',4,'left'),('r',8,'right')]:
            e=ik[side];need(isinstance(e,dict) and set(e)=={'target','desiredGap','actualGap','maxErr','maxLen'} and vec3(e['target']) and math.dist(e['target'],wp[ind*7:ind*7+3])<=.0001 and near(e['actualGap'],sols[ss]['gap'],1e-7) and number(e['desiredGap'],-1e-6,.086) and abs(e['desiredGap']-e['actualGap'])<=.001 and number(e['maxErr'],0,.0001) and number(e['maxLen'],0,1e-6),'Actual stance IK target/length/ground mismatch')
    else:need(row['ik'] is None or (st=='bridge' and sf==60 and row['ik']=={}),'Unexpected IK outside exact stance bridge')
    need(isinstance(row['collisions'],list) and len(row['collisions'])==6 and all(type(x)is int and x==0 for x in row['collisions']),'Actual table/carton hard overlap')
    need(vnear(row['tablePose'],TABLE+[0,0,0,1]),'Persistent table actual world pose changed');legs=row['tableLegs'];expected=[[TABLE[0]+sx*.187,0,TABLE[2]+sz*.177] for sx in (-1,1) for sz in (-1,1)];need(isinstance(legs,list) and len(legs)==4,'Missing four actual ground legs')
    for l,p in zip(legs,expected):need(isinstance(l,dict) and set(l)=={'point','ground','gap'} and vnear(l['point'],p) and vnear(l['ground'],p) and near(l['gap'],0,1e-6),'Static table leg lacks actual grounded support')
    pos=row['carton'];qbox=row['cartonQuaternion'];need(vec3(pos) and quat(qbox),'Invalid actual carton pose');o=row['ownership'];need(isinstance(o,dict) and set(o)=={'owner','supports','event','contactSides','boxBottom','tableTop','localGrip','localGripQuat'} and near(o['tableTop'],TOP),'Missing actual measured grasp support')
    bottom=min(v[1] for v in corners(pos,qbox,DIMS));need(near(o['boxBottom'],bottom,1e-7),'Actual carton base/pose inconsistency');need(isinstance(o['contactSides'],dict) and set(o['contactSides'])=={'thumb','index'} and all(isinstance(a,list) and len(a)==2 and all(integer(x,0,64) for x in a) for a in o['contactSides'].values()),'Invalid actual opposing surface contact counts')
    hand=wp[45*7:46*7];local=rotate(sub(pos,hand[:3]),inv(unit(hand[3:7])));lq=qmul(inv(unit(hand[3:7])),unit(qbox));need(vnear(o['localGrip'],local,1e-6) and quat(o['localGripQuat']) and sr(o['localGripQuat'],lq)<=1e-5,'Reported grip-local transform differs from actual world hand/object')
    if n<GRASP_FRAME:need(o['owner']=='table' and o['supports']==['table'] and o['event'] is None,'Premature ownership change')
    elif n==GRASP_FRAME:need(o['owner']=='left-hand' and o['supports']==['table','left-hand'] and o['event']=='grasp','Missing actual supported acquisition')
    else:need(o['owner']=='left-hand' and o['supports']==['left-hand'] and o['event'] is None,'Unexpected release or support change')
    if n<=GRASP_FRAME:need(vnear(pos,CARTON,1e-8) and sr(qbox,CARTON_Q)<=1e-6 and near(bottom,TOP,1e-8),'Carton moved before actual latch')
    if n>=GRASP_FRAME:need(o['contactSides']['thumb'][0]>=4 and o['contactSides']['index'][1]>=6 and vnear(o['localGrip'],GRIP,1e-7) and sr(o['localGripQuat'],GRIP_Q)<=1e-6,'Actual opposing contacts or exact grip transform missing')
    state=row['sceneState'];a=state.get('actor',{}) if isinstance(state,dict) else {};need(isinstance(state,dict) and set(state)=={'worldId','frame','actor','objects'} and state['worldId']==m['world'] and state['frame']==n and a.get('id')==m['actor'] and a.get('sourceModelSha256')==MODEL and a.get('sourceWaveAnimationSha256')==WAVE and a.get('sourcePickupAnimationSha256')==DONOR and a.get('sourceRetargetRestSha256')==REST and vnear(a.get('root'),hip,1e-8) and near(a.get('yaw'),row['headingYaw']),'Actual world/actor source state inconsistent')
    objects=state['objects'];need(isinstance(objects,list) and len(objects)==2,'Persistent object lifetime/identity changed');t,c=objects;need(t=={'id':'table-01','kind':'table','mobility':'static','geometrySha256':TABLE_SHA,'anchor':TABLE,'yaw':0,'groundedLegs':4},'Persistent table normalized state changed');owner='table-01' if o['owner']=='table' else m['actor']+':left-hand';supports=['table-01' if s=='table' else m['actor']+':left-hand' for s in o['supports']]
    expected={'id':'carton-01','kind':'carton','mobility':'dynamic','geometrySha256':CARTON_SHA,'owner':owner,'position':pos,'quaternion':qbox,'bottomY':o['boxBottom'],'supports':supports,'event':o['event'],'gripLocal':o['localGrip'],'gripLocalQuaternion':o['localGripQuat'],'supportGapM':o['boxBottom']-o['tableTop'],'thumbContacts':o['contactSides']['thumb'][0],'opposedFingerContacts':o['contactSides']['index'][1],'hardHits':0};need(c==expected,'Normalized dynamic state differs from actual geometry/contact/owner')
    check_camera(n,row,size);return row

def normalized_tracks(q,m,rows):
    a={'id':m['actor'],'sourceModelSha256':MODEL,'sourceAnimationSha256':WAVE};static={'version':STATIC_VERSION,'frames':FRAMES,'worldId':m['world'],'actor':a,'objects':[{'id':'table-01','kind':'table','geometrySha256':TABLE_SHA,'anchor':TABLE,'yaw':0,'minGroundedLegs':4,'lifetime':[0,FRAMES]}],'maxRootStepM':.06,'maxYawStepRad':.10};hand=m['actor']+':left-hand';grasp={'version':GRASP_VERSION,'worldId':m['world'],'frames':FRAMES,'actorId':m['actor'],'objectId':'carton-01','geometrySha256':CARTON_SHA,'supportId':'table-01','gripId':hand,'graspFrame':GRASP_FRAME,'rest':{'pos':CARTON,'quat':CARTON_Q},'maxStepM':.055,'maxRotationRad':.115,'minThumb':4,'minFingers':6};static_rows=[];grasp_rows=[]
    for r in rows:
        s=r['sceneState'];actor=dict(s['actor']);actor['sourceAnimationSha256']=WAVE;actor['motionRecipeSha256']=RECIPE;t=dict(s['objects'][0]);t.pop('mobility');static_rows.append({'worldId':s['worldId'],'frame':s['frame'],'actor':actor,'objects':[t]});o=s['objects'][1];grasp_rows.append({'frame':s['frame'],'worldId':s['worldId'],'actorId':actor['id'],'objectId':o['id'],'geometrySha256':o['geometrySha256'],'pos':o['position'],'quat':o['quaternion'],'owner':o['owner'],'supports':o['supports'],'event':o['event'],'supportGapM':float(o['supportGapM']),'thumbContacts':o['thumbContacts'],'opposedFingerContacts':o['opposedFingerContacts'],'gripLocal':{'pos':o['gripLocal'],'quat':o['gripLocalQuaternion']},'hardHits':o['hardHits']})
    return {'staticSpec':static,'staticRows':static_rows,'graspSpec':grasp,'graspRows':grasp_rows,'staticReceipt':validate_track(static,static_rows),'graspReceipt':validate_grasp_track(grasp,grasp_rows),'continuousReceipt':validate_continuous_scene(static,static_rows,grasp,grasp_rows)}

def validate_native_ticks(q,m,rows,size=(1080,1920)):
    validate_native_meta(q,m);need(isinstance(rows,list) and len(rows)==FRAMES,'Missing full actual original-clock rows');prev=None
    for n,r in enumerate(rows):validate_native_row(q,m,r,n,prev,size);prev=r
    need(near(m['actualProof']['maxSlip'],max(x['slipMax'] for x in rows),1e-8),'Native summary slip inconsistent with actual rows');return normalized_tracks(q,m,rows)

def validate_native_sample(q,m,raw,row):
    need(isinstance(raw,dict) and raw.get('actor')==m['actor'] and raw.get('modelSha256')==MODEL and raw.get('waveAnimationSha256')==WAVE and raw.get('donorSha256')==DONOR and raw.get('chain')==row and raw.get('sceneState')==row['sceneState'] and raw.get('pose')==row['pose'] and raw.get('cameraProof')==row['cameraProof'] and raw.get('pos')==dict(zip(('x','y','z'),row['hip'])) and integer(raw.get('triangles'),7440,10_000_000),'Actual native raster mismatched cached original state');return raw
