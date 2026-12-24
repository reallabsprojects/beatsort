from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from http.cookies import SimpleCookie, CookieError
from pathlib import Path
import argparse, csv, io, json, mimetypes, os, secrets, threading, webbrowser, tempfile, subprocess, hashlib
from exports import export
from urllib.parse import urlparse
from engine import Engine
from beatsort_genre_model import appears_available
from beatsort_scanflow import Workflows
from playback import PlaybackCache, byte_range
import media
from authorized_import import GUIDES, discover, convert_batch, _local, _under_links
BASE=Path(__file__).resolve().parent

def server(db,port=0,pick_folder=None,pick_file=None):
    engine=Engine(db); token=secrets.token_urlsafe(32); launch_capability=secrets.token_urlsafe(32); session=secrets.token_urlsafe(32); launch_guard=threading.Lock(); launch_consumed=False; cache=tempfile.TemporaryDirectory(prefix="beatsort-play-"); playback=PlaybackCache(cache.name)
    workflows=Workflows(engine,db)
    glass_guard=threading.Lock()
    glass_path=Path(db).with_suffix('.appearance.json')
    def glass_read():
        try:
            v=json.loads(glass_path.read_text(encoding='utf-8')).get('transparency')
            if type(v) is int and 0<=v<=50:return v
        except (OSError,ValueError,AttributeError):pass
        return 26
    glass=glass_read()
    dashboard_path=Path(db).with_suffix('.dashboard.json')
    try: collapsed=json.loads(dashboard_path.read_text(encoding='utf-8')) is True
    except (OSError,ValueError): collapsed=False
    import_guard=threading.Lock()
    import_state={'running':False,'done':False,'ok':0,'skipped':0,'failed':0}
    def convert_local(source, dest, mode):
        try:
            root=_local(source); out=_local(dest)
            if _under_links(root) or _under_links(out) or not out.is_dir():
                raise ValueError('Choose two existing local paths.')
            if mode=='batch':
                if out.is_relative_to(root) or root.is_relative_to(out):
                    raise ValueError('Choose an output folder separate from the source folder.')
                items=discover(root,max_items=100)
            elif mode=='single' and root.is_file():
                if out==root.parent:raise ValueError('Choose a separate output folder.')
                items=[root]
            else:raise ValueError('Choose one local file or a folder.')
            if not items:raise ValueError('No supported media in the selected folder.')
            to_do=[x for x in items if x.suffix.lower()!='.mp3']
            with import_guard:import_state.update(skipped=len(items)-len(to_do))
            for _,out_file,error in convert_batch(to_do,out,media.tool('ffmpeg')):
                with import_guard:import_state['failed' if error else 'ok']+=1
        except (ValueError,OSError,RuntimeError) as err:
            with import_guard:import_state['error']=str(err)
        finally:
            with import_guard:import_state.update(running=False,done=True)
    class Handler(SimpleHTTPRequestHandler):
        def __init__(self,*a,**kw):super().__init__(*a,directory=str(BASE/'ui'),**kw)
        def log_message(self,*a):pass
        def origin(self):return f'http://127.0.0.1:{self.server.server_port}'
        def cookie_name(self):return f'BeatSortSession_{self.server.server_port}'
        def allowed(self):
            # Exact Host and Origin; reject browser requests from another site or port.
            return (self.headers.get('Host')==f'127.0.0.1:{self.server.server_port}'
                    and self.headers.get('Origin') in (None,self.origin())
                    and self.headers.get('Sec-Fetch-Site') in (None,'same-origin','none'))
        def session_allowed(self):
            if not self.allowed():return False
            try:
                cookies=SimpleCookie(self.headers.get('Cookie',''));m=cookies.get(self.cookie_name())
                return m is not None and secrets.compare_digest(m.value.encode('utf-8'),session.encode('ascii'))
            except (CookieError,UnicodeError):return False
        def end_headers(self):
            # Never cache a bearer launch capability, API response, or local file listing.
            self.send_header('Cache-Control','no-store')
            self.send_header('Referrer-Policy','no-referrer')
            self.send_header('X-Content-Type-Options','nosniff')
            self.send_header('X-Frame-Options','DENY')
            self.send_header('Cross-Origin-Resource-Policy','same-origin')
            self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self' data:; media-src 'self' blob:; connect-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
            super().end_headers()
        def launch(self):
            nonlocal launch_consumed
            with launch_guard:
                want='/launch/'+launch_capability
                if launch_consumed or not self.allowed() or not secrets.compare_digest(self.path.encode('utf-8'),want.encode('ascii')):
                    self.send_error(403);return
                launch_consumed=True
                self.send_response(303)
                self.send_header('Set-Cookie',f'{self.cookie_name()}={session}; Path=/; HttpOnly; SameSite=Strict')
                self.send_header('Location','/dashboard.html');self.send_header('Content-Length','0');self.end_headers()
        def do_OPTIONS(self):self.send_error(403)
        def send_json(self,d,status=200):
            b=json.dumps(d,ensure_ascii=False).encode();self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
        def do_GET(self):
            p=urlparse(self.path).path
            if p.startswith('/launch/'):self.launch();return
            if not self.session_allowed():self.send_error(403);return
            try:
                if p=='/':self.path='/dashboard.html';return super().do_GET()
                if p=='/api/bootstrap':return self.send_json({'token':token,'transparency':glass,'dashboardCollapsed':collapsed,'audioGenreAvailable':appears_available()})
                if p=='/api/tracks':return self.send_json(engine.tracks())
                if p.startswith('/api/similar/'):return self.send_json(engine.similar(int(p.rsplit('/',1)[1])))
                if p.startswith('/api/export/'):
                    kind=p.rsplit('/',1)[1];b,m=export(engine.tracks(),kind);self.send_response(200);self.send_header('Content-Type',m);self.send_header('Content-Disposition',f'attachment; filename=BeatSort.{kind}');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b);return
                if p=='/api/state':return self.send_json(dict(engine.state,paused=not engine.pause.is_set()))
                if p.startswith('/api/audio/'):
                    return self.serve_audio(p,False)
                if p.startswith('/api/'):self.send_error(404);return
                return super().do_GET()
            except (BrokenPipeError,ConnectionResetError):return
            except Exception as e:return self.send_json({'error':str(e)},400)
        def do_HEAD(self):
            if not self.session_allowed():self.send_error(403);return
            p=urlparse(self.path).path
            if p.startswith('/api/audio/'):
                try:self.serve_audio(p,True)
                except Exception:self.send_error(404)
            elif p.startswith('/api/') or p.startswith('/launch/'):self.send_error(405)
            else:super().do_HEAD()
        def serve_audio(self,p,head):
            t=engine.track(int(p.rsplit('/',1)[1]));f=playback.file(t);size=f.stat().st_size
            try:start,end,partial=byte_range(self.headers.get('Range'),size)
            except ValueError:
                self.send_response(416);self.send_header('Content-Range',f'bytes */{size}');self.send_header('Content-Length','0');self.end_headers();return
            self.send_response(206 if partial else 200);self.send_header('Content-Type','audio/wav');self.send_header('Accept-Ranges','bytes');self.send_header('Content-Length',str(end-start+1))
            if partial:self.send_header('Content-Range',f'bytes {start}-{end}/{size}')
            self.end_headers()
            if head:return
            with f.open('rb') as stream:
                stream.seek(start);remaining=end-start+1
                while remaining:
                    block=stream.read(min(65536,remaining))
                    if not block:break
                    self.wfile.write(block);remaining-=len(block)
        def do_POST(self):
            nonlocal glass,collapsed
            supplied=self.headers.get('X-BeatSort-Token','')
            if not self.session_allowed() or not secrets.compare_digest(supplied.encode('utf-8'),token.encode('ascii')):self.send_error(403);return
            try:
                n=int(self.headers.get('Content-Length',0));
                if n<0 or n>1000000:raise ValueError('Invalid request length')
                if self.headers.get_content_type()!='application/json':
                    self.send_error(415);return
                d=json.loads(self.rfile.read(n) or b'{}');p=self.path
                if p.startswith('/api/import/'):
                    if self.headers.get('Origin') not in (None,f'http://127.0.0.1:{self.server.server_port}'):
                        self.send_error(403);return
                    if p=='/api/import/status':
                        with import_guard:r=dict(import_state)
                    elif p=='/api/import/guide':
                        provider=d.get('provider')
                        if provider not in GUIDES:raise ValueError('Unknown platform.')
                        r={'opened':bool(webbrowser.open(GUIDES[provider],new=2))}
                    elif p=='/api/import/start':
                        source,dest,mode=d.get('source'),d.get('dest'),d.get('mode')
                        if d.get('authorized') is not True or mode not in ('batch','single') or not all(isinstance(x,str) and 1<=len(x)<=1024 for x in (source,dest)):
                            raise ValueError('Choose local media and confirm the right to convert it.')
                        with import_guard:
                            if import_state['running']:raise ValueError('A conversion is already active.')
                            import_state.clear();import_state.update(running=True,done=False,ok=0,skipped=0,failed=0)
                        threading.Thread(target=convert_local,args=(source,dest,mode),daemon=True).start()
                        r={'started':True}
                    else:raise ValueError('Unknown import action.')
                elif p=='/api/dashboard':
                    v=d.get('collapsed')
                    if type(v) is not bool:raise ValueError('Expected boolean collapse preference.')
                    with glass_guard:
                        with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=dashboard_path.parent,delete=False) as f:
                            json.dump(v,f)
                            tmp=Path(f.name)
                        try:os.replace(tmp,dashboard_path)
                        finally:tmp.unlink(missing_ok=True)
                        collapsed=v
                    r={'collapsed':v}
                elif p=='/api/glass':
                    v=d.get('transparency')
                    if type(v) is not int or not 0<=v<=50:raise ValueError('Transparency must be between 0 and 50.')
                    with glass_guard:
                        with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=glass_path.parent,delete=False) as f:
                            json.dump({'transparency':v},f)
                            tmp=Path(f.name)
                        try:os.replace(tmp,glass_path)
                        finally:tmp.unlink(missing_ok=True)
                        glass=v
                    r={'transparency':v}
                elif p=='/api/workflow/start':r=workflows.start(d)
                elif p=='/api/workflow/state':r=workflows.state(d)
                elif p=='/api/workflow/execute':r=workflows.execute(d)
                elif p=='/api/workflow/cancel':r=workflows.cancel(d)
                elif p=='/api/workflow/prefs':r=workflows.prefs(d.get('filters'))
                elif p=='/api/scan':engine.scan(d['root']);r={'ok':True}
                elif p=='/api/pause':engine.pause.clear() if engine.pause.is_set() else engine.pause.set();r={'paused':not engine.pause.is_set()}
                elif p=='/api/preview':r=engine.preview(d['dest'])
                elif p=='/api/execute':r=engine.execute(d['token'])
                elif p=='/api/undo':r=engine.undo()
                elif p=='/api/pick-file' and pick_file is not None:r={'path':pick_file()}
                elif p=='/api/pick' and pick_folder is not None:r={'path':pick_folder()}
                elif p in ('/api/pick','/api/pick-file'):
                    import tkinter as tk
                    from tkinter import filedialog
                    win=tk.Tk();win.withdraw();win.attributes('-topmost',True)
                    try:r={'path':filedialog.askopenfilename(parent=win,filetypes=[('Audio','*.mp3 *.wav *.flac *.aac *.aiff *.aif *.m4a *.ogg *.opus')]) if p=='/api/pick-file' else filedialog.askdirectory(parent=win)}
                    finally:win.destroy()
                else:raise ValueError('Unknown action')
                self.send_json(r)
            except Exception as e:self.send_json({'error':str(e)},400)
    s=ThreadingHTTPServer(('127.0.0.1',port),Handler);s.audio_cache=cache
    s.launch_url=f'http://127.0.0.1:{s.server_port}/launch/{launch_capability}'
    return s,engine

def main():
    a=argparse.ArgumentParser();a.add_argument('--browser',action='store_true');a.add_argument('--port',type=int,default=0);a.add_argument('--db');a.add_argument('--self-test');args=a.parse_args();
    if args.self_test:
        from selftest import verify
        return verify(args.self_test)
    data=Path(os.environ.get('LOCALAPPDATA',Path.home()/'.local/share'))/'BeatSort-0.5.0-source';data.mkdir(parents=True,exist_ok=True)
    db=args.db or data/'library.sqlite3'
    if not args.browser:
        from desktop import launch
        return launch(db,args.port)
    s,e=server(db,args.port);url=f'http://127.0.0.1:{s.server_port}/';print('BeatSort 0.5.0-rc.4+source.1:',url,flush=True)
    webbrowser.open(s.launch_url)
    try:s.serve_forever()
    finally:s.server_close();s.audio_cache.cleanup()
if __name__=='__main__':raise SystemExit(main())

