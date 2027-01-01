from pathlib import Path
exec(Path("study.py").read_text().split("s.render.filepath=")[0])
s.cycles.samples=14
def shoot(name,pos,aim,lens):
 c.location=pos
 c.rotation_euler=(Vector(aim)-c.location).to_track_quat('-Z','Y').to_euler()
 c.data.lens=lens
 c.data.dof.focus_distance=(Vector(aim)-c.location).length
 c.data.dof.aperture_fstop=1.2
 b.context.view_layer.update()
 def xy(pt):
  v=world_to_camera_view(s,c,Vector(pt));return [1080*v.x,1920*(1-v.y)]
 json.dump([xy((-.426,-.17,.496)),xy((-.426,-.17,.596)),[proj(x,z) for x,z in [(-.35,.35),(.35,.35),(.35,-.35),(-.35,-.35)]],[xy((x,y,.100)) for x,y in [(-.2,-.39),(.2,-.39),(.2,-.61),(-.2,-.61)]]],open(name+'.json','w'))
 s.render.filepath=name+'.png';b.ops.render.render(write_still=True)
shoot('macro',(-.20,-1.16,.65),(-.405,-.17,.53),65)
shoot('dial',(.48,-1.1,.56),(0,.2,.50),45)
