import json,sys,subprocess
from pathlib import Path
from planner import plan
import solids
def tests():
 solids.check()
 assert [s['scene'] for s in plan('Truck aaya. Satellite dish thi. Satellite orbit mein tha.')] == ['truck','disc','satellite']
 assert plan('Koi truck nahi tha.')[0]['scene']=='card'
 assert plan('Gaadi khadi hai.')[0]['parked']
 assert not plan('Rain. Rain stopped.')[1]['wet']
 assert plan('[disc] Dhoop mein rakhi thi.')[0]['scene']=='disc'
 assert plan('Ajeeb sawaal.')[0]['scene']=='card'
 assert plan('Space mein taare.')[0]['scene']=='space'
 assert plan('Samundar mein lehrein.')[0]['scene']=='sea'
 assert plan('Ped hawa mein jhuke.')[0]['scene']=='forest'
 from render import frame,wrap
 for k in ('disc','truck','satellite','sea','space','forest','road','wheel','card'):
  q=plan('['+k+'] Test scene.')[0]
  assert frame(q,23).size==(1080,1920)
 print('Motion and routing checks passed')
def check_output():
 out=Path('output');film=str(out/'Nexus.mp4')
 data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',film]))['streams']
 v,a=data
 shots=json.loads((out/'plan.json').read_text());n=sum(q['frames'] for q in shots)
 assert v['width']==1080 and v['height']==1920 and int(v['nb_frames'])==n
 assert abs(float(a['duration'])-n/30)<.04 and abs(float(v['duration'])-n/30)<.04
 subprocess.run(['ffmpeg','-loglevel','error','-xerror','-i',film,'-f','null','-'],check=True)
 stats=dict(frames=n,seconds=n/30,shots=len(shots),decoded=True,text_only=[i+1 for i,q in enumerate(shots) if q['scene']=='card'])
 (out/'checks.json').write_text(json.dumps(stats,indent=2))
 print(stats)
if __name__=='__main__':
 if '--test' in sys.argv:tests()
 else:check_output()
