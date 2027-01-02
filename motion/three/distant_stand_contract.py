"""Bounded actual far-tree terrain evidence, shared by the native renderer and join."""
import math
def verify_stands(ev):
    if not isinstance(ev,dict):raise ValueError('Missing distant stand evidence')
    n=ev.get('standTrees')
    c=ev.get('standSpecies')
    t=ev.get('standTriangles')
    p=ev.get('standProbes')
    e=ev.get('standRootError')
    h=ev.get('standLayoutHash')
    if (type(n) is not int or not 250<=n<=1150 or not isinstance(c,list) or len(c)!=2 or any(type(x) is not int or x<10 for x in c) or sum(c)!=n or type(t) is not int or not n*100<=t<=900000 or type(p) is not int or not 24<=p<=30 or type(e) not in (int,float) or not math.isfinite(e) or not 0<=e<=.00015 or not isinstance(h,str) or len(h)!=8 or any(x not in '0123456789abcdef' for x in h)):
        raise ValueError('Invalid distant stand geometry/terrain/layout evidence')
    return (h,n,tuple(c),t,p)
