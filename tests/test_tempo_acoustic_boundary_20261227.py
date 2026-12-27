"""Regression for actual FFmpeg/FFT on deterministic non-musical pulse trains."""
from pathlib import Path
import tempfile,unittest,wave
import numpy as np
from engine import analyze

class TestAcousticBoundary(unittest.TestCase):
    def test_numeric_tempo_and_endpoints(self):
        sr=22050
        pulse=np.random.default_rng(42).uniform(-1,1,220)*np.exp(-np.arange(220)/25)*.75
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            for bpm in (65,72,96,120,150,200):
                with self.subTest(bpm=bpm):
                    y=np.zeros(sr*18,dtype=np.float32)
                    i=0
                    while True:
                        start=round((.3+i*60/bpm)*sr)
                        if start+len(pulse)>=len(y):break
                        y[start:start+len(pulse)]+=pulse
                        i+=1
                    file=root/'synthetic-pulse.wav'
                    with wave.open(str(file),'wb') as w:
                        w.setparams((1,2,sr,len(y),'NONE','not compressed'))
                        w.writeframes((y*32767).astype('<i2').tobytes())
                    row=analyze(file,root)
                    self.assertEqual(row['tempo_source'],'audio')
                    self.assertAlmostEqual(row['measured_bpm'],bpm,delta=.6)
    def test_silence_unknown(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);file=root/'silence.wav'
            with wave.open(str(file),'wb') as w:
                w.setparams((1,2,11025,11025*5,'NONE','not compressed'))
                w.writeframes(bytes(11025*5*2))
            row=analyze(file,root)
            self.assertIsNone(row['measured_bpm'])
            self.assertEqual(row['tempo_source'],'unknown')

if __name__=='__main__':unittest.main()
