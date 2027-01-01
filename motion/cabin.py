exec(open('kit.py').read())
s.render.film_transparent=True
s.cycles.samples=9
warm=lit((1,.43,.083),4)
for i in range(21):box(0,0,.11+i*.18,7.1,4.58,.175,oak)
for i in range(12):box(0,0,3.88+.165*i,7.1-.57*i,4.57,.17,oak)
for side in (-1,1):
 box(1.91*side,0,4.81,4.56,5.35,.21,ink).rotation_euler.y=side*.517
 box(1.91*side,-2.68,4.81,4.62,.12,.21,oak).rotation_euler.y=side*.517
for x,z in [(-1.91,2.11),(1.94,2.11),(0,4.5)]:
 box(x,-2.34,z,1.29,.11,1.21,dark)
 for i in [-1,1]:
  for j in [-1,1]:box(x+i*.287,-2.405,z+j*.269,.51,.04,.49,warm if x<0 else ink)
 box(x,-2.45,z-.63,1.48,.24,.09,oak)
box(0,-2.34,1.53,1.23,.14,2.3,dark)
for i in range(8):box(-.5+i*.145,-2.43,1.53,.14,.07,2.24,oak)
box(0,-2.49,2,.58,.06,.64,warm)
box(0,-2.86,.245,7.35,1.3,.49,oak)
for i in range(3):box(0,-3.62-i*.32,.2-i*.07,1.78,.33,.4-i*.14,oak)
for x in [-3.3,-1.08,1.08,3.3]:box(x,-3.43,1.88,.132,.132,2.83,oak)
box(0,-2.9,3.28,7.7,1.64,.2,ink).rotation_euler.x=.19
for side in [-1,1]:
 box(2.18*side,-3.42,1.38,2.28,.12,.12,oak)
 for i in range(9):box(side*(1.23+i*.23),-3.42,.91,.06,.06,.84,oak)
disk(-1.86,-.72,5.36,.16,2.27,ink)
disk(-1.86,-.72,6.48,.24,.099,ink)
light((-1.85,-2.85,2.06),185,(1,.38,.078),.5)
light((0,-2.93,2.46),105,(1,.48,.14),.3)
light((-4,-6,9),1190,(.29,.55,1),6,(0,0,2))
light((6,1,8),1600,(.23,.52,1),4,(0,0,2))
shoot('cabin',(2,-16,1.5),(0,0,3.1),30)
v=world_to_camera_view(s,s.camera,Vector((-1.86,-.72,6.53)));print('pipe',v.x*1080,1920*(1-v.y))
