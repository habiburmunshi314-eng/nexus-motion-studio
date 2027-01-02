"""Join exact native shard ranges, verify frame counts and attach one continuous SFX track."""
import json,subprocess,sys,hashlib
from pathlib import Path
from shard_contract import validate_manifests
from quality_render import sfx,stationary_landings,rocketbox_steps
def probe(p):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(p)]))['streams']
def join(plan,dirs,out):
    manifests=[];paths={}
    for d in map(Path,dirs):
        m=json.loads((d/'quality_manifest.json').read_text());m['directory']=str(d.resolve())
        vid=d/'Nexus_Quality_Shard.mp4'
        ss=probe(vid);v=next(s for s in ss if s['codec_type']=='video')
        if len(ss)!=1 or (v['width'],v['height'])!=(1080,1920) or v['avg_frame_rate']!='30/1' or int(v['nb_frames'])!=m['frames']:
            raise ValueError('Shard stream mismatch')
        manifests.append(m);paths[m['directory']]=vid.resolve()
    ordered=validate_manifests(plan,manifests)
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    lst=out/'concat.txt';lst.write_text(''.join("file '"+str(paths[m['directory']]).replace("'", "'\\''")+"'\n" for m in ordered))
    reports=[r for m in ordered for r in m.get('shots',[])]
    sfx(plan,out/'fx.wav',stationary_landings(plan,reports),rocketbox_steps(plan,reports))
    dest=out/'Nexus_Quality_Lab.mp4'
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(lst),'-i',str(out/'fx.wav'),'-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart',str(dest)],check=True)
    ss=probe(dest);v=next(s for s in ss if s['codec_type']=='video');a=next(s for s in ss if s['codec_type']=='audio')
    total=sum(q['frames'] for q in plan)
    if (v['width'],v['height'])!=(1080,1920) or int(v['nb_frames'])!=total or v['avg_frame_rate']!='30/1' or abs(float(v['duration'])-float(a['duration']))>.05:
        raise ValueError('Joined stream mismatch')
    subprocess.run(['ffmpeg','-v','error','-i',str(dest),'-f','null','-'],check=True)
    (out/'joined_manifest.json').write_text(json.dumps({'status':'lab_shards_joined_not_production_approved','fps':30,'size':[1080,1920],'frames':total,'duration':total/30,'ranges':[[m['start'],m['end']] for m in ordered],'plan_id':ordered[0]['plan_id'],'backend':ordered[0].get('backend','procedural'),'segments':[r for m in ordered for r in m.get('shots',[])],'audio':'original procedural SFX only','sha256':hashlib.sha256(dest.read_bytes()).hexdigest()},indent=2))
    print(dest)
if __name__=='__main__':
    join(json.loads(Path(sys.argv[1]).read_text()),sys.argv[3:],sys.argv[2])
