"""Loopback authorization regressions on an isolated synthetic index."""
import http.client, json, tempfile, threading, unittest, wave
from pathlib import Path
from urllib.parse import urlparse
from app import server

class SessionSecurity(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
  root=Path(self.tmp.name);self.s,self.engine=server(root/'index.sqlite');self.addCleanup(self.s.audio_cache.cleanup);self.addCleanup(self.s.server_close)
  threading.Thread(target=self.s.serve_forever,daemon=True).start();self.addCleanup(self.s.shutdown)
  self.origin=f'http://127.0.0.1:{self.s.server_port}'
 def request(self, method, route, headers=None, body=None):
  c=http.client.HTTPConnection('127.0.0.1',self.s.server_port,timeout=5)
  try:
   c.request(method,route,body=body,headers=headers or {});r=c.getresponse();return r.status,dict(r.getheaders()),r.read()
  finally:c.close()
 def launch(self):
  status,headers,_=self.request('GET',urlparse(self.s.launch_url).path)
  self.assertEqual(status,303);self.assertEqual(headers['Location'],'/dashboard.html');self.assertIn('HttpOnly',headers['Set-Cookie']);self.assertIn('SameSite=Strict',headers['Set-Cookie']);self.assertEqual(headers['Referrer-Policy'],'no-referrer')
  self.cookie=headers['Set-Cookie'].split(';')[0];return {'Cookie':self.cookie}
 def test_no_session_no_data_or_capability(self):
  for method,route in [('GET','/'),('GET','/dashboard.html'),('GET','/api/bootstrap'),('GET','/api/tracks'),('GET','/api/export/csv'),('GET','/api/audio/1'),('HEAD','/api/audio/1'),('GET','/api/state'),('GET','/api/similar/1'),('POST','/api/scan'),('OPTIONS','/api/scan')]:
   with self.subTest(method=method,route=route):self.assertEqual(self.request(method,route)[0],403)
  self.assertEqual(self.request('GET','/launch/not-the-capability')[0],403)
  self.assertEqual(self.request('HEAD',urlparse(self.s.launch_url).path)[0],403)
 def test_launch_single_use_and_cookie_required(self):
  route=urlparse(self.s.launch_url).path
  self.assertEqual(self.request('GET',route,{'Origin':'https://example.invalid','Sec-Fetch-Site':'cross-site'})[0],403)
  self.assertEqual(self.request('GET',route,{'Host':'example.invalid'})[0],403)
  headers=self.launch()
  self.assertEqual(self.request('GET',route)[0],403)
  self.assertEqual(self.request('GET','/api/bootstrap',{'Cookie':'invalid=1'})[0],403)
  status,h,b=self.request('GET','/api/bootstrap',headers);self.assertEqual(status,200);self.assertEqual(h['Cache-Control'],'no-store');self.assertIn('token',json.loads(b))
  self.assertEqual(self.request('GET','/api/tracks',headers)[0],200)
  self.assertEqual(self.request('GET','/api/export/csv',headers)[0],200)
  self.assertEqual(self.request('GET','/api/not-an-endpoint',headers)[0],404)
 def test_cross_origin_denials_even_with_valid_session_and_csrf(self):
  h=self.launch();token=json.loads(self.request('GET','/api/bootstrap',h)[2])['token']
  for headers in [{'Origin':'http://127.0.0.1:99'},{'Origin':'null'},{'Sec-Fetch-Site':'same-site'},{'Sec-Fetch-Site':'cross-site'},{'Host':'127.0.0.1:1'}]:
   with self.subTest(headers=headers):
    joined=h|headers|{'X-BeatSort-Token':token,'Content-Type':'application/json'}
    self.assertEqual(self.request('GET','/api/tracks',joined)[0],403)
    self.assertEqual(self.request('HEAD','/api/audio/1',joined)[0],403)
    self.assertEqual(self.request('POST','/api/glass',joined,'{"transparency":20}')[0],403)
  self.assertEqual(self.request('POST','/api/glass',h|{'Content-Type':'application/json'},'{}')[0],403)
  self.assertEqual(self.request('POST','/api/glass',{'X-BeatSort-Token':token,'Content-Type':'application/json'},'{}')[0],403)
  self.assertEqual(self.request('POST','/api/glass',h|{'X-BeatSort-Token':token,'Content-Type':'text/plain'},'{}')[0],415)
  allowed=h|{'X-BeatSort-Token':token,'Content-Type':'application/json','Origin':self.origin,'Sec-Fetch-Site':'same-origin'}
  self.assertEqual(self.request('POST','/api/glass',allowed,'{"transparency":20}')[0],200)
  self.assertEqual(json.loads(self.request('GET','/api/bootstrap',h)[2])['transparency'],20)
if __name__=='__main__':unittest.main()
