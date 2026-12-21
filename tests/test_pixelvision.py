import unittest
import numpy as np
from src.pixelvision.core import PixelVisionCamera, PixelVisionConfig
from src.pixelvision.timeline import RecordingTimeline

class PixelVisionTests(unittest.TestCase):
    def test_resolution_and_cache(self):
        c=PixelVisionCamera(PixelVisionConfig(grain=0,jitter=0,scanlines=0,dropouts=0))
        s=np.full((180,240,3),128,np.uint8)
        a=c.update(s,0); self.assertEqual(a.shape,(90,120))
        self.assertIs(a,c.update(s,.01)); self.assertEqual(c.capture_count,1)

    def test_15fps_independent_of_game_rate(self):
        for rate in (30,60,120):
            c=PixelVisionCamera(PixelVisionConfig(grain=0,jitter=0,scanlines=0,dropouts=0))
            s=np.full((90,120,3),128,np.uint8)
            for i in range(rate*2): c.update(s,i/rate)
            self.assertEqual(c.capture_count,30)

    def test_determinism_and_border(self):
        cfg=PixelVisionConfig(seed=42)
        s=np.full((90,120,3),100,np.uint8)
        a,b=PixelVisionCamera(cfg),PixelVisionCamera(cfg)
        self.assertTrue(np.array_equal(a.update(s,0),b.update(s,0)))
        self.assertEqual(a.compose(800,600).shape,(600,800))
        self.assertEqual(int(a.compose(800,600)[0,0]),0)

    def test_timeline(self):
        t=RecordingTimeline(); t.start(1)
        t.add_frame(1,np.zeros((90,120),np.uint8))
        t.add_audio(1,np.zeros(4800,np.float32)); t.stop(1.2)
        self.assertAlmostEqual(t.audio_duration(),.1)

if __name__ == "__main__": unittest.main()
