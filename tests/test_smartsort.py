
import hashlib,subprocess,tempfile,time,unittest,wave
from pathlib import Path
import numpy as np
from engine import Engine
from exports import export
import media
class Smart(unittest.TestCase):
 def test_matrix(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d); s=p/'Audio'; R=11025
   files=[]
   for sub,bpm,genre,amp in [('A',124,'TechHouse',.42),('B',124,'Tech House',.62),('C',148,'Hard Techno',.5),('D',132,'Minimal / Deep Tech',.45),('E',126,'Tech House;Hard Techno',.41),('F',128,'Groove',.55)]:
    q=s/sub;q.mkdir(parents=True)
    t=np.arange(R*12)/R;y=np.exp(-(t%(60/bpm))*35)*amp*np.sin(2*np.pi*71*t)
    f=q/'آهنگ.wav';out=q/'آهنگ.flac'
    with wave.open(str(f),'wb') as w:w.setparams((1,2,R,0,'NONE','not compressed'));w.writeframes((y*32767).astype('<i2').tobytes())
    subprocess.run([media.tool('ffmpeg'),'-v','error','-i',str(f),'-metadata',f'genre={genre}','-metadata',f'BPM={bpm}',str(out)],check=True)
    f.unlink();files.append(out)
   e=Engine(p/'index.db')
   def scan():
    e.scan(s);until=time.monotonic()+35
    while e.state['running'] and time.monotonic()<until:time.sleep(.03)
    self.assertFalse(e.state['running'])
   scan();self.assertEqual(e.state['errors'],[])
   results=[(t['genre'],round(t['bpm'])) for t in e.tracks()]
   self.assertEqual(results,[('Tech House',124),('Tech House',124),('Hard Techno',148),('Minimal / Deep Tech',132),('Review',126),('Groove',128)])
   scan();self.assertEqual(len(e.tracks()),6)
   q=e.preview(p/'Output');self.assertEqual(sum(x['collision_renamed'] for x in q['items']),1)
   self.assertEqual(e.execute(q['token'])['copied'],6)
   for x in q['items']:
    self.assertEqual(hashlib.sha256(Path(x['src']).read_bytes()).hexdigest(),x['hash'])
    self.assertEqual(hashlib.sha256(Path(x['dst']).read_bytes()).hexdigest(),x['hash'])
   again=e.preview(p/'Output');self.assertFalse(again['items']);self.assertEqual(len(again['skipped']),6)
   e.execute(again['token']);self.assertEqual(e.undo()['removed'],6)
   for k in ['csv','tsv','json','xml','m3u8']:self.assertIn('آهنگ'.encode(),export(e.tracks(),k)[0])
   future=e.preview(p/'Output')
   changed=files[0];changed.write_bytes(b'changed source')
   existing=Path(next(i['dst'] for i in future['items'] if Path(i['src'])==files[1]));existing.parent.mkdir(parents=True,exist_ok=True);existing.write_bytes(b'preserve existing')
   result=e.execute(future['token']);self.assertEqual(result['copied'],4);self.assertEqual(len(result['errors']),2);self.assertEqual(existing.read_bytes(),b'preserve existing')
   files[-1].unlink();scan();self.assertEqual(len(e.tracks()),4);self.assertEqual(len(e.state['errors']),1)



