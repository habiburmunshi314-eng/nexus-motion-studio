"""Independent bounded static body/garment geometry diagnostic. No rendering.
Strict segment/triangle interior crossings detect non-coplanar penetration;
coplanar overlap and full contact/animation still require separate review.
"""
from __future__ import annotations
import argparse,hashlib,itertools,json,math,time
from pathlib import Path
import numpy as np
EPS=1e-9
CELL=.055
MAX_CHECKS=2_000_000

def read_obj(p):
    vs=[];faces=[]
    for line in p.read_text(errors="strict").splitlines():
        t=line.split()
        if not t:continue
        if t[0]=="v":
            if len(t)<4:raise ValueError("Malformed vertices")
            vs.append([float(x) for x in t[1:4]])
        elif t[0]=="f":
            q=[int(x.split("/")[0]) for x in t[1:]]
            if len(q)<3:raise ValueError("Malformed faces")
            idx=[x-1 if x>0 else len(vs)+x for x in q]
            faces.extend(([idx[0],idx[i],idx[i+1]] for i in range(1,len(idx)-1)))
    v=np.array(vs,dtype=np.float64);f=np.array(faces,dtype=np.int64)
    if v.ndim!=2 or f.ndim!=2 or v.shape[1]!=3 or f.shape[1]!=3 or not len(v) or not len(f) or len(f)>150000 or not np.isfinite(v).all() or f.min()<0 or f.max()>=len(v):raise ValueError("Invalid mesh")
    tri=v[f];area=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)*.5
    return v,f,tri,{"vertices":len(v),"triangles":len(f),"degenerate":int(np.sum(area<1e-11)),"bbox_m":[v.min(axis=0).tolist(),v.max(axis=0).tolist()]}

def cells(low,high):
    a=np.floor(low/CELL).astype(int);b=np.floor(high/CELL).astype(int)
    if np.prod(b-a+1)>300:raise ValueError("Triangle spatial bound exceeded")
    return itertools.product(*(range(x,y+1)for x,y in zip(a,b)))

def segment_cross(s,e,t):
    d=e-s;u=t[1]-t[0];v=t[2]-t[0];h=np.cross(d,v);det=float(np.dot(u,h))
    if abs(det)<EPS:return False
    inv=1/det;q=s-t[0];a=float(np.dot(q,h))*inv
    if a<=EPS or a>=1-EPS:return False
    r=np.cross(q,u);b=float(np.dot(d,r))*inv
    if b<=EPS or a+b>=1-EPS:return False
    z=float(np.dot(v,r))*inv
    return EPS<z<1-EPS

def cross(a,b):
    for i in range(3):
        if segment_cross(a[i],a[(i+1)%3],b) or segment_cross(b[i],b[(i+1)%3],a):return True
    return False

def crossing_count(a,b,*,self_mesh=False,faces=None):
    lows=b.min(axis=1); highs=b.max(axis=1);bins={}
    for j in range(len(b)):
        for cell in cells(lows[j],highs[j]):bins.setdefault(cell,[]).append(j)
    checked=hits=0
    for i,t in enumerate(a):
        lo=t.min(axis=0);hi=t.max(axis=0);candidates=set()
        for cell in cells(lo,hi):candidates.update(bins.get(cell,()))
        for j in candidates:
            if self_mesh and (j<=i or len(set(faces[i])&set(faces[j]))):continue
            if np.any(hi<lows[j]-EPS) or np.any(highs[j]<lo-EPS):continue
            checked+=1
            if checked>MAX_CHECKS:return {"status":"hold_pair_budget","checks":checked,"crossings":hits}
            if cross(t,b[j]):hits+=1
    return {"status":"checked_strict_noncoplanar_crossings","checks":checked,"crossings":hits}

def run(body,garment,report):
    bv,bf,bt,bm=read_obj(body);gv,gf,gt,gm=read_obj(garment)
    raw=json.loads(report.read_text());rows=raw.get("rows",[])
    if len(rows)!=1 or rows[0].get("id")!="civilian-linen-knee-tunic":raise ValueError("Expected exact one original civilian spec")
    row=rows[0];out={"scope":"static mannequin feasibility; no self/coplanar clearance, weights, animation, renderer or historical exactness claim",
             "body":bm,"garment":gm,"source_bench":{k:row.get(k)for k in ("pieces","seams_total","seams_open","max_gap_mm","inside_body","at_rest_s","simulated_s","wall_s","ok","error")},
             "body_sha256":hashlib.sha256(body.read_bytes()).hexdigest(),"garment_sha256":hashlib.sha256(garment.read_bytes()).hexdigest(),"native_render_authorized":False}
    # Units verification. Source geometry is metres; excessive scale or displaced garment holds.
    bh=float(bv[:,1].max()-bv[:,1].min())
    overlap=np.maximum(0,np.minimum(bv.max(axis=0),gv.max(axis=0))-np.maximum(bv.min(axis=0),gv.min(axis=0)))
    if not 1.3<=bh<=2.2 or overlap[1]<.3 or np.any(np.abs(gv)>5):
        out.update(status="hold_scale_or_alignment");return out
    out["body_cloth"]=crossing_count(bt,gt)
    passed=(row.get("ok") is True and row.get("seams_open")==0 and type(row.get("max_gap_mm")) in (int,float) and row["max_gap_mm"]<=2 and row.get("inside_body")==0 and row.get("at_rest_s") is not None and gm["degenerate"]==0 and out["body_cloth"]["status"]=="checked_strict_noncoplanar_crossings" and out["body_cloth"]["crossings"]==0)
    out["status"]="static_feasibility_pass_further_review_required" if passed else "hold_static_geometry"
    return out

if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--body",type=Path,required=True);ap.add_argument("--garment",type=Path,required=True);ap.add_argument("--report",type=Path,required=True);ap.add_argument("--receipt",type=Path,required=True)
    a=ap.parse_args()
    try:r=run(a.body,a.garment,a.report)
    except Exception as e:r={"status":"hold_invalid_or_missing_output","error_type":type(e).__name__,"native_render_authorized":False}
    a.receipt.write_text(json.dumps(r,indent=2,allow_nan=False)+"\n")
    print("Static geometry diagnostic:",r["status"],flush=True)
    if not r["status"].startswith("static_feasibility_pass"):raise SystemExit(1)
