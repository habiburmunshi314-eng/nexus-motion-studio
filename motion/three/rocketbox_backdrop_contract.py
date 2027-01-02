"""Optional distant visual-only backdrop for exact stationary wave/held-phone."""
import math,re
VERSION='woodland-backdrop-v1'
PIN='56a64a57948d13d22ed859bcee0ce5e284159a069942d2ea0e3f0d2169a41a8b'
def eligible(q):
 return bool(q.get('rocketbox_version')=='rocketbox-stationary-v1' and q.get('rocketbox_clip') in ('wave','phone_talk') and q.get('scene')=='forest' and q.get('location')=='forest' and q.get('light')=='day' and q.get('wet') is False and q.get('parked') is True and q.get('crowd_count')==0 and q.get('actor_profile') and not any(q.get(k) for k in ('gait','gait_track','stationary_track','textured_lead','tevy_forest')))
def valid_tag(q):
 return q.get('rocketbox_background_depth') is None or (q.get('rocketbox_background_depth')==VERSION and eligible(q))
def select_backdrop(shots):
 for q in shots:
  if eligible(q):q['rocketbox_background_depth']=VERSION
 return shots
def validate_tag(q):
 if not valid_tag(q):raise ValueError('Unverified Rocketbox background context')
def verify_meta(q,m):
 validate_tag(q);want=q.get('rocketbox_background_depth')
 if m.get('backgroundDepth')!=want:raise ValueError('Missing or unrequested Rocketbox backdrop')
 if want is None:return
 n=m.get('backgroundTrees');err=m.get('backgroundTreeAnchorError');near=m.get('backgroundNearest');sig=m.get('backgroundLayoutHash')
 if type(n) is not int or not 65<=n<=125 or m.get('backgroundTreeTriangles')!=n*1942 or m.get('backgroundTreeRays')!=n or type(err) not in (float,int) or not 0<=err<=.001 or type(near) not in (float,int) or not 40<=near<=125 or not isinstance(sig,str) or not re.fullmatch('[0-9a-f]{8}',sig) or m.get('backgroundSourceSha')!=PIN or m.get('backgroundNoCastShadow') is not True or m.get('backgroundHillVertices')!=2718 or m.get('backgroundHillTriangles')!=5100:raise ValueError('Invalid exact distant woodland source/placement evidence')
