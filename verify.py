import json,subprocess,sys
video=sys.argv[1]
def probe(*opts):
 return json.loads(subprocess.check_output(['ffprobe','-v','error',*opts,'-of','json',video]))
streams=probe('-show_streams')['streams']
v,a=streams
assert (v['width'],v['height'],v['avg_frame_rate'],v['nb_frames'])==(1080,1920,'30/1','900')
assert a['codec_type']=='audio' and abs(float(a['duration'])-30)<.01
ts=sorted(float(p['pts_time']) for p in probe('-select_streams','v','-show_entries','packet=pts_time')['packets'])
assert len(ts)==900 and all(abs(s-i/30)<.0001 for i,s in enumerate(ts))
subprocess.run(['ffmpeg','-v','error','-xerror','-i',video,'-f','null','-'],check=True)
print('900 frames, uniform PTS, 30 seconds, 1080x1920, audio and video decoded.')
