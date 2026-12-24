import sys, pathlib, tempfile, wave, unittest, threading, urllib.request, json, subprocess, numpy as np, urllib.error, os, time
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from app import server
from http.cookiejar import CookieJar
from urllib.request import build_opener, HTTPCookieProcessor
from playback import byte_range
import media
class Playback(unittest.TestCase):
 def test_ranges(self):
  for h,expected in [(None,(0,99,False)),('bytes=10-20',(10,20,True)),('bytes=90-200',(90,99,True)),('bytes=-20',(80,99,True)),('bytes=90-',(90,99,True))]:self.assertEqual(byte_range(h,100),expected)
  for h in ['bytes=-0','bytes=100-','bytes=12-2','bytes=0-1,4-5','bytes=-','bad']:
   with self.assertRaises(ValueError):byte_range(h,100)
 def test_resolver(self):
  self.assertTrue(pathlib.Path(media.tool('ffmpeg')).is_file());self.assertTrue(pathlib.Path(media.tool('ffprobe')).is_file())
 def test_decoded_audio_and_http(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d); root=p/'music';root.mkdir();sr=22050; t=np.arange(sr*4)/sr; data=(np.sin(2*np.pi*440*t)*10000).astype('<i2').tobytes(); wav=root/'تست.wav'
   with wave.open(str(wav),'wb') as f:f.setparams((1,2,sr,0,'NONE','not compressed'));f.writeframes(data)
   for ext in ['mp3','flac','m4a','aac','aiff','ogg','opus']:
    media.run('ffmpeg','-v','error','-y','-i',str(wav),str(root/('track.'+ext)),check=True)
   s,e=server(p/'db.sqlite');th=threading.Thread(target=s.serve_forever,daemon=True);th.start();url=f'http://127.0.0.1:{s.server_port}'
   client=build_opener(HTTPCookieProcessor(CookieJar()));client.open(s.launch_url,timeout=10).read()
   try:
    e.scan(root);deadline=time.monotonic()+60
    while e.state['running'] and time.monotonic()<deadline:time.sleep(.1)
    self.assertFalse(e.state['running']);self.assertEqual(e.state['errors'],[]);self.assertEqual(len(e.tracks()),8)
    for t in e.tracks():
     u=url+'/api/audio/'+str(t['id']);r=client.open(u,timeout=30);b=r.read();self.assertEqual(r.headers.get_content_type(),'audio/wav');self.assertEqual(len(b),int(r.headers['Content-Length']));self.assertEqual(b[:4],b'RIFF')
     import io
     with wave.open(io.BytesIO(b),'rb') as w:
      self.assertEqual(w.getsampwidth(),2);self.assertGreater(w.getnframes()/w.getframerate(),3.7);self.assertLess(w.getnframes()/w.getframerate(),4.3);self.assertGreater(np.max(np.abs(np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype('int32'))),1000)
     for header,expected in [('bytes=10-19',b[10:20]),('bytes=-32',b[-32:]),('bytes=32-',b[32:])]:
      with client.open(urllib.request.Request(u,headers={'Range':header})) as r:self.assertEqual(r.status,206);self.assertEqual(r.read(),expected)
     with client.open(urllib.request.Request(u,method='HEAD')) as r:self.assertEqual(int(r.headers['Content-Length']),len(b));self.assertEqual(r.read(),b'')
     with self.assertRaises(urllib.error.HTTPError) as err:client.open(urllib.request.Request(u,headers={'Range':'bytes=999999999-'}))
     self.assertEqual(err.exception.code,416);self.assertEqual(err.exception.headers['Content-Range'],f'bytes */{len(b)}')
    print('Decoded PCM + HEAD + byte ranges: 8 formats passed')
   finally:s.shutdown();s.server_close();s.audio_cache.cleanup()
if __name__=='__main__':unittest.main()
