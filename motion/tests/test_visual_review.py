import tempfile,unittest
from pathlib import Path
from PIL import Image
from three.visual_review import review_frame

class VisualReviewTests(unittest.TestCase):
    def test_detail_roi_flags_black_and_not_ordinary_dark(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'a.png';im=Image.new('RGB',(100,100),(90,100,110))
            for y in range(30,70):
                for x in range(30,70):im.putpixel((x,y),(0,0,0))
            im.save(p)
            box=[.32,.32,.68,.68]
            a=review_frame(p,[{'name':'reflection','box':box,'expected_detail':True}])
            self.assertTrue(a['needs_visual_review'])
            self.assertIn('near_black_flat_detail_region',a['regions'][0]['warnings'])
            b=review_frame(p,[{'name':'night shadow','box':box}])
            self.assertFalse(b['needs_visual_review'])
            for y in range(30,70):
                for x in range(30,70):im.putpixel((x,y),(20+x,30+y,45+x))
            im.save(p)
            c=review_frame(p,[{'name':'reflection','box':box,'expected_detail':True}])
            self.assertFalse(c['needs_visual_review'])
            self.assertFalse(c['semantic_or_aesthetic_quality_verified'])
    def test_validation(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'a.png';Image.new('RGB',(100,100)).save(p)
            for box in ([-.1,0,.5,.5],[.5,.5,.4,.7],[0,0,.01,.01]):
                with self.assertRaises(ValueError):review_frame(p,[{'name':'x','box':box}])
if __name__=='__main__':unittest.main()
