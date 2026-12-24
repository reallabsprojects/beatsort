"""Private offscreen QtWebEngine regression: compact workspace and safe copy, no audio playback."""
import pathlib,sys,tempfile,threading,time,hashlib,json
from PySide6.QtCore import QEventLoop,QTimer,QUrl
from PySide6.QtWidgets import QApplication
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEnginePage
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from app import server
import media
def spin(ms=80):
 loop=QEventLoop();QTimer.singleShot(ms,loop.quit);loop.exec()
def wait(fn,seconds=30):
 end=time.monotonic()+seconds
 while time.monotonic()<end:
  r=fn()
  if r:return r
  spin()
 raise AssertionError('timed out')
class Page(QWebEnginePage):
 def javaScriptConsoleMessage(self,level,message,line,source):
  if 'Uncaught' in message:print('JS_ERROR',message,line,flush=True)
 def javaScriptConfirm(self,*args):return True
q=QApplication([])
view=QWebEngineView(); view.resize(1138,577); page=Page(view);view.setPage(page);view.show()
def js(code):
 loop=QEventLoop();out=[]
 def done(v):
  out.append(v);loop.quit()
 page.runJavaScript(code,done);QTimer.singleShot(3000,loop.quit);loop.exec()
 return out[0] if out else None
def load(url):
 result=[];f=lambda ok:result.append(ok)
 view.loadFinished.connect(f);view.setUrl(QUrl(url));wait(lambda:result);view.loadFinished.disconnect(f);assert result[-1]
with tempfile.TemporaryDirectory(prefix='beatsort-rc4-offscreen-') as tmp:
 p=pathlib.Path(tmp);source=p/'source';source.mkdir();dest=p/'out';dest.mkdir()
 f=source/'metadata-only.flac'
 media.run('ffmpeg','-v','error','-f','lavfi','-i','anullsrc=r=44100:cl=mono','-t','2','-metadata','genre=N/A; TechHouse','-metadata','bpm=140','-y',str(f),check=True)
 before=hashlib.sha256(f.read_bytes()).hexdigest()
 s,e=server(p/'db.sqlite');threading.Thread(target=s.serve_forever,daemon=True).start()
 try:
  load(s.launch_url);url=f'http://127.0.0.1:{s.server_port}'
  for lang in ['ltr','rtl']:
   js(f"localStorage.setItem('bs-lang','{lang}')")
   for screen in ['organizer','dashboard','library']:
    for w,h in [(1138,577),(1440,900),(600,480)]:
     view.resize(w,h);load(url+'/'+screen+'.html');wait(lambda:js("!!document.querySelector('.bs-player-dock')&&!!document.querySelector('.bs-fixed-frame')"))
     spin(350)
     result=json.loads(js("""JSON.stringify((()=>{const frame=document.querySelector('.bs-fixed-frame').getBoundingClientRect(),dock=document.querySelector('.bs-player-dock').getBoundingClientRect(),m=document.querySelector('.bs-workspace-frame > main'),nav=document.querySelector('.beat-shell-nav');return{lang:document.documentElement.dir,w:innerWidth,h:innerHeight,gap:Math.round(dock.top-frame.bottom),main:Math.round(m.getBoundingClientRect().height),navBottom:Math.round(nav.getBoundingClientRect().bottom),navTop:Math.round(nav.getBoundingClientRect().top),navStyle:[getComputedStyle(nav).minHeight,getComputedStyle(nav).maxHeight,getComputedStyle(nav).height,getComputedStyle(nav).maxBlockSize,getComputedStyle(nav).boxSizing,getComputedStyle(nav).overflow,nav.getAttribute("style")],lane:getComputedStyle(document.documentElement).getPropertyValue("--bs-dock-lane"),dockTop:Math.round(dock.top),scrollHeight:m.scrollHeight};})())"""))
     assert result['lang']==lang and result['gap']>=8 and result['main']>0 and result['navBottom']<result['dockTop'],result
     print('viewport',screen,w,h,result,flush=True)
  view.resize(1138,577);js("localStorage.setItem('bs-lang','ltr')");load(url+'/organizer.html');wait(lambda:js("!!document.querySelector('#wf-start')&&typeof token==='string'&&token.length>10&&typeof document.querySelector('#wf-start').onclick==='function'"))
  js("document.querySelector('#theme-toggle').click()");assert js("document.documentElement.classList.contains('dark')");js("document.querySelector('#theme-toggle').click()");assert not js("document.documentElement.classList.contains('dark')"); print('Neutral theme toggle passed',flush=True)
  js("document.querySelector('#wf-source').value="+json.dumps(str(source))+";document.querySelector('#wf-dest').value="+json.dumps(str(dest))+";document.querySelector('#wf-band').value='10';document.querySelector('#wf-start').click()")
  wait(lambda:js("!!document.querySelector('#wf-copy')&&!document.querySelector('#wf-copy').disabled&&!document.querySelector('#wf-copy').hidden"))
  assert not list(dest.iterdir()); print('preview',js("document.querySelector('#wf-result').innerText"),flush=True)
  js("document.querySelector('#wf-copy').click()")
  wait(lambda:js("document.querySelector('#wf-result').innerText.includes('Copied: 1')"))
  actual=list(dest.rglob('*.flac'));assert len(actual)==1 and hashlib.sha256(actual[0].read_bytes()).hexdigest()==before and hashlib.sha256(f.read_bytes()).hexdigest()==before
  print('copy SHA-256 match; original preserved; '+str(actual[0].relative_to(dest)),flush=True)
 finally:
  s.shutdown();s.server_close();view.close()
