"""Optional Chromium integration smoke test (not a Windows/Qt test)."""
import sys, pathlib, tempfile, wave, threading, time, os, numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from app import server
from playwright.sync_api import sync_playwright
import media
def wait_until(pg,expr,timeout=30000):
 deadline=time.monotonic()+timeout/1000
 while time.monotonic()<deadline:
  if pg.evaluate('()=>('+expr+')'):return
  time.sleep(.10)
 raise AssertionError('Timed out waiting for '+expr)

with tempfile.TemporaryDirectory() as d:
 p=pathlib.Path(d); root=p/'music';root.mkdir();sr=22050;t=np.arange(sr*12)/sr
 with wave.open(str(root/'آهنگ.wav'),'wb') as f:f.setparams((1,2,sr,0,'NONE','not compressed'));f.writeframes((np.sin(2*np.pi*440*t)*10000).astype('<i2').tobytes())
 for ext in ['mp3','flac','m4a','aac','aiff','ogg','opus']:media.run('ffmpeg','-v','error','-y','-i',str(root/'آهنگ.wav'),str(root/('track.'+ext)),check=True)
 s,e=server(p/'db.sqlite');th=threading.Thread(target=s.serve_forever,daemon=True);th.start()
 try:
  e.scan(root);deadline=time.monotonic()+60
  while e.state['running'] and time.monotonic()<deadline:time.sleep(.1)
  assert not e.state['errors'],e.state['errors'];assert len(e.tracks())==8
  with sync_playwright() as pw:
   options={'headless':True,'args':['--no-sandbox','--autoplay-policy=no-user-gesture-required','--mute-audio']}
   if os.environ.get('CHROMIUM_PATH'):options['executable_path']=os.environ['CHROMIUM_PATH']
   browser=pw.chromium.launch(**options);pg=browser.new_page(viewport={'width':1440,'height':900});pg.goto(s.launch_url);pg.evaluate("localStorage.setItem('bs-lang','ltr')");pg.goto(f'http://127.0.0.1:{s.server_port}/library.html');wait_until(pg,'typeof tracks!=="undefined" && tracks.length===8')
   for track in e.tracks():
    pg.evaluate('(id)=>playTrack(tracks.find(t=>t.id===id))',track['id']);wait_until(pg,'!audio.paused && audio.currentTime>0.15 && audio.readyState>=2',timeout=20000)
    pg.locator('footer button[aria-label="Pause"]').click();wait_until(pg,'audio.paused');before=pg.evaluate('audio.currentTime');pg.wait_for_timeout(350);assert abs(pg.evaluate('audio.currentTime')-before)<.15
    wave=pg.locator('footer [role="slider"]');box=wave.bounding_box();assert box
    pg.mouse.move(box['x']+box['width']*.2,box['y']+box['height']/2);pg.mouse.down();pg.mouse.move(box['x']+box['width']*.5,box['y']+box['height']/2,steps=6);pg.mouse.up()
    wait_until(pg,'Math.abs(audio.currentTime-audio.duration*.5)<.2 && !audio.seeking');assert pg.evaluate('audio.paused')
    pg.locator('footer button[aria-label="Play"]').click();wait_until(pg,'!audio.paused && audio.currentTime>audio.duration*.5+.15')
    pg.locator('footer button[aria-label="Stop"]').click();wait_until(pg,'audio.paused && audio.currentTime<.1 && !audio.seeking');print('Browser play, pause, drag-seek, resume, stop:',track['format'])
   pg.evaluate('playTrack(tracks[0])');wait_until(pg,'!audio.paused && audio.currentTime>.1');pg.locator('footer button[aria-label="Next track"]').click();wait_until(pg,'selected.id===tracks[1].id && !audio.paused && audio.currentTime>.1');pg.locator('footer button[aria-label="Previous track"]').click();wait_until(pg,'selected.id===tracks[0].id && !audio.paused');print('Next/previous passed')
   pg.evaluate('player.pause();player.seekSeconds(5)');wait_until(pg,'!audio.seeking && Math.abs(audio.currentTime-5)<.1');pg.goto(f'http://127.0.0.1:{s.server_port}/bpm.html');wait_until(pg,'typeof player!=="undefined" && player.duration>0 && Math.abs(audio.currentTime-5)<.1 && audio.paused');print('Navigation restores paused position')
   # The actual organizer form, not a direct API shortcut.
   import hashlib
   output=p/'sorted';output.mkdir();before={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in root.iterdir()}
   pg.goto(f'http://127.0.0.1:{s.server_port}/organizer.html');wait_until(pg,'typeof tracks!=="undefined" && tracks.length===8')
   pg.locator('#wf-source').fill(str(root));pg.locator('#wf-dest').fill(str(output));pg.locator('#wf-band').select_option('10');pg.locator('#wf-start').click()
   pg.locator('#wf-copy').wait_for(state='visible',timeout=60000);wait_until(pg,"!document.querySelector('#wf-copy').disabled")
   assert not list(output.iterdir()), 'Preview wrote output files before confirmation'
   assert 'Ready: 8' in pg.locator('#wf-result').inner_text()
   pg.once('dialog',lambda dialog:dialog.accept());pg.locator('#wf-copy').click();pg.get_by_text('Copied: 8',exact=True).wait_for(timeout=30000)
   actual={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in output.rglob('*') if f.is_file()};assert actual==before;assert before=={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in root.iterdir()}
   print('Browser organizer form: preview (no writes), confirm copy, 8 exact SHA-256 files, original preserved')
   # Switching language must not break session or data.
   pg.evaluate("localStorage.setItem('bs-lang','rtl')");pg.goto(f'http://127.0.0.1:{s.server_port}/library.html');wait_until(pg,'typeof tracks!==\"undefined\" && tracks.length===8');assert pg.locator('html').get_attribute('dir')=='rtl'
   print('Browser Persian RTL navigation and authenticated library passed')
   browser.close()
 finally:s.shutdown();s.server_close();s.audio_cache.cleanup()
