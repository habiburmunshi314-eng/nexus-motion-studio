exec(open('kit.py').read())
for j in range(28):
 box(0,-3+j*.195,-.026,7,.194,.052,oak)
 box(0,1.41,j*.148,7,.13,.146,oak)
blue=lit((.09,.28,.52),1.7)
for i in range(3):
 for j in range(3):box(-1.15+i*.39,1.33,1.15+j*.41,.37,.05,.39,blue)
for x in (-1.4,-.125):box(x,1.3,1.56,.08,.18,1.42,dark)
for z in (.89,2.22):box(-.76,1.25,z,1.4,.28,.07,oak)
box(0,0,.723,1.56,.88,.074,oak,.015)
for x in [-.68,.68]:
 for y in [-.34,.34]:box(x,y,.343,.085,.085,.686,oak)
def chair(x,y,z,w,d,h):
 a=-16*pi/180
 q=box(-.22+x*cos(a)-y*sin(a),-1.11+y*cos(a)+x*sin(a),z,w,d,h,oak,.009);q.rotation_euler.z=a
 assert q.location.y+(w*abs(sin(a))+d*cos(a))/2<-.44
chair(0,0,.444,.47,.46,.048)
for x in [-.19,.19]:
 chair(x,.18,.21,.05,.05,.42)
 chair(x,-.18,.51,.05,.05,1.02)
for i in range(5):chair((i-2)*.073,-.18,.69,.027,.03,.45)
chair(0,-.18,.945,.43,.045,.125)
for xx in [-.28,-.11]:
 for j in range(12):disk(xx+r.uniform(-.06,.06),-1.44+r.uniform(-.09,.09),.001,r.uniform(.009,.029),.002,dark)
for rad,z,h in [(.105,0,.021),(.082,.021,.022),(.043,.043,.07),(.017,.113,.277),(.053,.39,.025)]:disk(.51,.15,.76+z+h/2,rad,h,gold)
b.ops.mesh.primitive_cone_add(vertices=64,radius1=.194,radius2=.102,depth=.22,location=(.51,.15,1.22));obj(lit((1,.49,.119),3))
box(0,0,.761,.31,.214,.002,paper,.001)
for j in range(11):
 box(-.024,r.uniform(-.0006,.0006)+.046-j*.01,.7622,r.uniform(.13,.195),.001,.0002,ink,0)
disk(.122,.073,.769,.022,.014,dark);disk(.122,.073,.777,.012,.002,gold)
light((.48,.11,1.04),27,(1,.48,.14),.087)
light((-.86,1.1,1.5),64,(.15,.48,1),1.05,(0,0,.7))
light((-1,-2,2.5),46,(.24,.46,.79),2,(0,0,.4))
shoot('room',(-1.74,-2.65,1.65),(-.05,-.4,.81),39)
shoot('letter',(-.07,-.52,1.34),(0,.024,.76),40)
