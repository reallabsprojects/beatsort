import sys, tempfile, pathlib, wave, numpy as np, time, shutil, threading, urllib.request, json, unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from app import server
from http.cookiejar import CookieJar
from urllib.request import build_opener, HTTPCookieProcessor
class Core(unittest.TestCase):
 def test_workflow(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d); root=p/'music'; root.mkdir(); (root/'sub').mkdir(); sr=22050;n=sr*12;rng=np.random.default_rng(42)
   for bpm in (90,120,150):
    y=np.zeros(n); length=sr//20
    for pos in np.arange(0,n,sr*60/bpm).astype(int):
     if pos+length<=n:y[pos:pos+length]=rng.normal(size=length)*np.exp(-np.arange(length)/150)*.35
    with wave.open(str(root/'sub'/f'{bpm}.wav'),'wb') as f:f.setparams((1,2,sr,0,'NONE','not compressed'));f.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes())
   shutil.copyfile(root/'sub'/'120.wav',root/'dupe.wav'); s,e=server(p/'db.sqlite');threading.Thread(target=s.serve_forever,daemon=True).start();self.addCleanup(s.server_close);self.addCleanup(s.shutdown);url=f'http://127.0.0.1:{s.server_port}'
   client=build_opener(HTTPCookieProcessor(CookieJar()));client.open(s.launch_url,timeout=10).read()
   def get(path):return client.open(url+path,timeout=10).read()
   token=json.loads(get('/api/bootstrap'))['token']
   def post(path,d):return json.loads(client.open(urllib.request.Request(url+path,data=json.dumps(d).encode(),headers={'X-BeatSort-Token':token,'Content-Type':'application/json'}),timeout=10).read())
   self.assertTrue(post('/api/scan',{'root':str(root)})['ok']);deadline=time.monotonic()+40
   while e.state['running'] and time.monotonic()<deadline:time.sleep(.1)
   self.assertFalse(e.state['running']);tracks=json.loads(get('/api/tracks'));print('BPM:',[(t['title'],t['bpm']) for t in tracks]);self.assertEqual(len(tracks),4);self.assertFalse(e.state['errors']);self.assertEqual(len({t['hash'] for t in tracks}),3)
   for t in tracks:
    expected=120 if t['title']=='dupe' else int(t['title']);self.assertLess(min(abs(t['bpm']-expected),abs(2*t['bpm']-expected),abs(t['bpm']/2-expected)),1)
   plan=post('/api/preview',{'dest':str(p/'sorted')});self.assertEqual(len(plan['items']),4);self.assertEqual(post('/api/execute',{'token':plan['token']})['copied'],4);self.assertEqual(post('/api/undo',{})['removed'],4);self.assertEqual(len(list(root.rglob('*.wav'))),4)
   req=urllib.request.Request(url+'/api/audio/'+str(tracks[0]['id']),headers={'Range':'bytes=0-31'});res=client.open(req);self.assertEqual(res.status,206);self.assertEqual(len(res.read()),32)
   for f in (pathlib.Path(__file__).resolve().parents[1]/'ui').glob('*.html'):self.assertIn(b'/authorized-import.js' if f.name=='authorized-import.html' else b'/app.js',get('/'+f.name))
   self.assertEqual(len(json.loads(get('/api/tracks'))),4)
if __name__=='__main__':unittest.main()
