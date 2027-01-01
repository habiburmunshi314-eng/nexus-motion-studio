"""Metre units. Static tabletop checks and swept box clearance for linear blocking."""
def clear(start,end,half,low,high,margin=0.0001):
    t0,t1=0.,1.
    for a,b,r,l,h in zip(start,end,half,low,high):
        left,right=l-r+margin,h+r-margin
        if a==b:
            if not left<a<right: return True
        else:
            u,v=sorted(((left-a)/(b-a),(right-a)/(b-a)))
            t0,t1=max(t0,u),min(t1,v)
            if t0>=t1: return True
    return False

def check(scene):
    scene.view_layers[0].update()
    desk=scene.objects['desk']
    top=desk.location.z+desk.dimensions.z/2
    for name in ['volume','footL','footR','candle','stack']:
        a=scene.objects[name]
        assert abs(a.location.z-a.dimensions.z/2-top)<.0001,name
        for j in (0,1):
            assert abs(a.location[j]-desk.location[j])+a.dimensions[j]/2<=desk.dimensions[j]/2,name
    print('Five support contacts passed')
if __name__=='__main__':
    desk=((-1.5,-.85,-.13),(1.5,.85,0))
    assert not clear((0,0,.5),(0,0,-.5),(.05,)*3,*desk)
    assert clear((0,0,.5),(0,0,.05),(.05,)*3,*desk)
    assert clear((2,0,.5),(2,0,-.5),(.05,)*3,*desk)
