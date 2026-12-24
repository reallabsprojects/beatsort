import tempfile,unittest,subprocess,wave
from pathlib import Path
import numpy as np
from engine import Engine,analyze,tempo_band
from genres import evidence,acoustic_profile,folder
import media
class Genre(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.p=Path(self.tmp.name)
 def synth(self,name='pulse.wav'):
  r=11025;t=np.arange(r*18)/r; phase=t%(60/148)
  y=np.exp(-phase*34)*(.52*np.sin(2*np.pi*71*t)+.18*np.sin(2*np.pi*2580*t))
  y+=.1*np.sin(2*np.pi*340*t)*np.exp(-((phase-.18)/.06)**2)
  f=self.p/name
  with wave.open(str(f),'wb') as w:w.setparams((1,2,r,0,'NONE','not compressed'));w.writeframes((y*32767).astype('<i2').tobytes())
  return f,y
 def test_tag_wins_and_copies_genre_bpm(self):
  f,_=self.synth(); src=self.p/'source';src.mkdir();m=src/'[Tech House] tagged.flac'
  subprocess.run([media.tool('ffmpeg'),'-v','error','-i',str(f),'-metadata','genre=HardTechno',str(m)],check=True)
  d=analyze(m,src);self.assertEqual((d['genre'],d['genre_source']),('Hard Techno','tag'))
  e=Engine(self.p/'index.sqlite')
  import json
  with e.connect() as c:c.execute('INSERT INTO tracks(path,data) VALUES (?,?)',(str(m),json.dumps(d)))
  with self.assertRaises(ValueError):e.preview(str(src/'bad-output'))
  out=self.p/'sorted';plan=e.preview(str(out));self.assertFalse(out.exists())
  self.assertEqual(e.execute(plan['token'])['copied'],1)
  q=Path(plan['items'][0]['dst']);self.assertEqual(q.parent.parent,out);self.assertEqual(q.parent.name,"Hard Techno - "+tempo_band(d["bpm"])[0]);self.assertEqual(q.read_bytes(),m.read_bytes())
  self.assertFalse(list(out.rglob('.beatsort-copy-*'))); self.assertEqual(e.preview(str(out))['items'],[])
 def test_path_or_conflict_not_bpm(self):
  y=np.zeros(0)
  a=evidence('', 'track [Hard Groove]', [],y,11025,None,None)
  self.assertEqual((a['genre'],a['genre_source']),('Hard Groove','path'))
  a=evidence('', 'track (Tech House)', ['Hard Techno'],y,11025,None,None)
  self.assertEqual((a['genre'],a['genre_source']),('Review','conflict'))
  self.assertEqual(evidence('', 'groovy track', [],y,11025,148,1)['genre'],'Unknown')
  self.assertEqual(folder('CON'),'_CON')
 def test_actual_waveform_review_not_confident_genre(self):
  f,y=self.synth();self.assertEqual(acoustic_profile(y,11025,148,1)['label'],'Fast club rhythm')
  self.assertIsNone(acoustic_profile(np.zeros_like(y),11025,148,1))
  d=analyze(f,self.p);self.assertEqual((d['genre'],d['genre_source']),('Review','audio'))
 def test_mislabeled_playlist_rejected(self):
  f,_=self.synth();x=self.p/'indirection.mp3';x.write_text('ffconcat version 1.0\nfile '+str(f))
  with self.assertRaises(subprocess.CalledProcessError):analyze(x)
if __name__=='__main__':unittest.main()

