import sys, pathlib, tempfile, wave, unittest, threading, urllib.request, json, csv, io, time, subprocess, numpy as np
from xml.etree import ElementTree as ET
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from app import server
from http.cookiejar import CookieJar
from urllib.request import build_opener, HTTPCookieProcessor
from dsp import descriptors
from exports import export
class Upgrade(unittest.TestCase):
 def test_keys_and_silence(self):
  sr=11025;t=np.arange(sr*8)/sr
  for tones,key,cam in [([60,64,67],'C major','8B'),([57,60,64],'A minor','8A'),([54,58,61],'F# major','2B'),([50,53,57],'D minor','7A')]:
   y=sum(.2*np.sin(2*np.pi*440*2**((m-69)/12)*t) for m in tones);d=descriptors(y,sr);self.assertEqual((d['key'],d['camelot']),(key,cam));print(key,cam,d['key_confidence'])
  self.assertEqual(descriptors(np.zeros(sr*8),sr)['key'],'')
 def test_exports_and_playback(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d); root=p/'music';root.mkdir();sr=22050;t=np.arange(sr*6)/sr
   for name,tones in [('آهنگ',[60,64,67]),('close',[60,64,67]),('other',[54,58,61])]:
    y=sum(.2*np.sin(2*np.pi*440*2**((m-69)/12)*t) for m in tones)
    if name=='close':y*=.8
    with wave.open(str(root/(name+'.wav')),'wb') as f:f.setparams((1,2,sr,0,'NONE','not compressed'));f.writeframes((y*32767).astype('<i2').tobytes())
   for ext in ['flac','m4a','aiff','ogg','mp3','aac','opus']:
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(root/'آهنگ.wav'),str(root/('encoded.'+ext))],check=True)
   s,e=server(p/'db.sqlite');th=threading.Thread(target=s.serve_forever,daemon=True);th.start();url=f'http://127.0.0.1:{s.server_port}'
   client=build_opener(HTTPCookieProcessor(CookieJar()));client.open(s.launch_url,timeout=10).read()
   def get(path):return client.open(url+path,timeout=20).read()
   try:
    token=json.loads(get('/api/bootstrap'))['token'];req=urllib.request.Request(url+'/api/scan',data=json.dumps({'root':str(root)}).encode(),headers={'X-BeatSort-Token':token,'Content-Type':'application/json'});client.open(req).read()
    deadline=time.monotonic()+60
    while e.state['running'] and time.monotonic()<deadline:time.sleep(.1)
    self.assertFalse(e.state['running']);self.assertFalse(e.state['errors']);rows=json.loads(get('/api/tracks'));self.assertEqual(len(rows),10)
    seed=next(t for t in rows if t['title']=='آهنگ');close=next(t for t in rows if t['title']=='close');other=next(t for t in rows if t['title']=='other');self.assertEqual(seed['camelot'],'8B')
    matches={m['track']['id']:m['score'] for m in json.loads(get('/api/similar/'+str(seed['id'])))};self.assertGreater(matches[close['id']],matches[other['id']]);print('similar scores:',matches[close['id']],matches[other['id']])
    for t in rows:
     req=urllib.request.Request(url+'/api/audio/'+str(t['id']),headers={'Range':'bytes=0-127'});r=client.open(req);self.assertEqual(r.status,206);self.assertEqual(len(r.read()),128)
     self.assertEqual(r.headers.get_content_type(),'audio/wav')
    print('HTTP range playback tested:', ', '.join(sorted(set(t['format'] for t in rows))))
    for kind in ['csv','tsv','json','xml','m3u8']:
     b=get('/api/export/'+kind);self.assertIn('آهنگ',b.decode('utf-8-sig'))
     if kind=='csv':self.assertEqual(len(list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))),10)
     if kind=='tsv':self.assertEqual(len(list(csv.DictReader(io.StringIO(b.decode('utf-8-sig')),delimiter='\t'))),10)
     if kind=='json':self.assertEqual(len(json.loads(b)),10)
     if kind=='xml':self.assertEqual(len(ET.fromstring(b).find('COLLECTION')),10)
     if kind=='m3u8':self.assertEqual(b.count(b'#EXTINF:'),10)
    b,_=export([dict(title='=CMD()',path='/a')],'csv');self.assertIn("'=CMD()",b.decode('utf-8-sig'))
   finally:s.shutdown();s.server_close();s.audio_cache.cleanup()
if __name__=='__main__':unittest.main()
