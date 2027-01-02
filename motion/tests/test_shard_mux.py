"""Small real FFmpeg regression for exact non-aligned shard joins."""
import json,subprocess,tempfile,unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'three'))
from shard_contract import ranges
class ShardMuxTest(unittest.TestCase):
    def test_join_native_frames_and_audio(self):
        import shutil
        if not shutil.which('ffmpeg') or not shutil.which('ffprobe'):self.skipTest('ffmpeg required')
        try:from join_quality_shards import join
        except ImportError:self.skipTest('renderer dependencies required')
        plan=[{'frames':5,'scene':'walk','parked':False},{'frames':7,'scene':'walk','parked':False}]
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);dirs=[]
            for m in ranges(plan,5):
                d=root/str(m['index']);d.mkdir();dirs.append(d);n=m['end']-m['start']
                subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','color=blue:s=1080x1920:r=30','-frames:v',str(n),'-an','-c:v','libx264','-threads','2','-bf','0','-pix_fmt','yuv420p','-video_track_timescale','30000',str(d/'Nexus_Quality_Shard.mp4')],check=True)
                (d/'quality_manifest.json').write_text(json.dumps({**m,'fps':30,'size':[1080,1920],'frames':n,'status':'shard_rendered_lab'}))
            join(plan,dirs,root/'joined')
            result=json.loads((root/'joined'/'joined_manifest.json').read_text())
            self.assertEqual(result['frames'],12);self.assertEqual(result['ranges'],[[0,5],[5,10],[10,12]])
if __name__=='__main__':unittest.main()
