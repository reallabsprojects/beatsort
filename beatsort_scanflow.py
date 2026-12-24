from pathlib import Path
import json, os, re, secrets, tempfile, threading, time
from engine import guarded_path, grouping_genre, grouping_bpm, tempo_band
from beatsort_playlist import playlist_groups, new_target, write_m3u

OPTIONS = {'genre': frozenset({'all','known','review'}), 'tempo': frozenset({'all','known','unknown'}), 'band': frozenset({'10','20'})}
DEFAULT={'genre':'all','tempo':'all','band':'10'}

def filters(value):
    if not isinstance(value,dict) or set(value)-set(OPTIONS):raise ValueError('Invalid workflow filters.')
    clean=dict(DEFAULT,**value)
    if any(not isinstance(v,str) or v not in OPTIONS[k] for k,v in clean.items()):raise ValueError('Invalid workflow filters.')
    return clean

def existing_destination(raw,src,single):
    if not isinstance(raw,str):raise ValueError('Choose an existing output folder.')
    raw=raw.strip()
    if len(raw)>1 and raw[0]==raw[-1]==chr(34):raw=raw[1:-1]
    if '://' in raw or raw[:2] in ('//',chr(92)*2):raise ValueError('Choose an existing output folder.')
    dest=Path(raw).expanduser()
    if not dest.is_absolute():raise ValueError('Choose an existing output folder.')
    dest=Path(os.path.abspath(dest))
    if not dest.is_dir() or not guarded_path(dest):raise ValueError('Choose an existing output folder.')
    boundary=src.parent if single else src
    if dest.is_relative_to(boundary) or boundary.is_relative_to(dest):raise ValueError('Choose a separate output folder outside the source folders')
    return dest

def matching(row,opt):
    genre_known=grouping_genre(row) not in ('Unknown Genre','Review')
    bpm_known=tempo_band(grouping_bpm(row,int(opt['band'])),int(opt['band']))[1] is not None
    return (opt['genre']=='all' or (opt['genre']=='known')==genre_known) and (opt['tempo']=='all' or (opt['tempo']=='known')==bpm_known)

class Workflows:
    def __init__(self,engine,db):
        self.engine=engine;self.guard=threading.RLock();self.items={}
        self.file=Path(db).with_suffix('.workflow.json')
        try:self.pref=filters(json.loads(self.file.read_text(encoding='utf-8')))
        except (OSError,ValueError):self.pref=dict(DEFAULT)
    def prefs(self,d=None):
        with self.guard:
            if d is not None:
                v=filters(d)
                with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=self.file.parent,delete=False) as f:
                    json.dump(v,f);tmp=Path(f.name)
                try:os.replace(tmp,self.file)
                finally:tmp.unlink(missing_ok=True)
                self.pref=v
            return dict(self.pref)
    def start(self,d):
        requested=filters(d.get('filters',DEFAULT))
        source=self.engine.validate_scan(d.get('source',''))
        dest=existing_destination(d.get('destination'),*source)
        playlist=d.get('mode')=='playlist'
        if playlist and source[1]:raise ValueError('Choose a playlist source folder, not a file.')
        target=new_target(dest,d.get('name')) if playlist else None
        with self.guard:
            now=time.monotonic()
            self.items={i:x for i,x in self.items.items() if not x['job']['done'].is_set() or now-x['time']<1800}
            if len(self.items)>=16:raise ValueError('Close or finish other workflow previews first.')
            job=self.engine.start_scan(source,audio_genre=d.get('audio_genre') is True)
            id=secrets.token_urlsafe(27)
            self.items[id]={'job':job,'dest':dest,'filters':requested,'time':now,'phase':'scanning','plan':None,'target':target}
            return {'id':id}
    def lookup(self,d):
        key=d.get('id')
        if not isinstance(key,str) or not re.fullmatch(r'[A-Za-z0-9_-]{30,50}',key) or key not in self.items:raise ValueError('Workflow expired. Start a new scan.')
        return self.items[key]
    def state(self,d):
        with self.guard:
            w=self.lookup(d);j=w['job']
            if w['phase']=='cancelling' and j['done'].is_set():w['phase']='cancelled'
            if w['phase']=='scanning' and j['done'].is_set():
                try:
                    wanted=[x for x in j['rows'] if matching(x,w['filters'])]
                    if j['cancel'].is_set():w['phase']='cancelled'
                    else:
                        existing_destination(str(w['dest']),j['source'],j['single'])
                        if w['target'] is not None:
                            wanted=playlist_groups(wanted,grouping_genre)
                        w['preview'],w['plan']=self.engine.preview(w['target'] or w['dest'],wanted,detached=True,band_width=int(w['filters']['band']))
                        w['excluded']=len(j['rows'])-len(wanted);w['phase']='preview' 
                except (ValueError,OSError) as exc:w['phase']='failed';w['error']=str(exc)
            return {'phase':w['phase'],'total':j['total'],'done':j['count'],'errors':j['errors'][-20:],
                    'audio_genre_error':j.get('audio_genre_error',False),'preview':w.get('preview'),'excluded':w.get('excluded',0),'result':w.get('result'), 'error':w.get('error')}
    def cancel(self,d):
        with self.guard:
            w=self.lookup(d)
            if w['phase'] not in ('scanning','preview'):raise ValueError('Workflow cannot be cancelled now.')
            w['job']['cancel'].set();w['phase']='cancelled' if w['job']['done'].is_set() else 'cancelling'
            w['plan']=None;w.pop('preview',None)
            return {'cancelled':w['phase']=='cancelled','phase':w['phase']}
    def execute(self,d):
        if d.get('confirm') is not True:raise ValueError('Confirm copying the reviewed preview.')
        with self.guard:
            w=self.lookup(d)
            if w['phase']!='preview' or not w['plan'] or not w['plan'][1]:raise ValueError('No verified workflow preview to copy.')
            existing_destination(str(w['dest']),w['job']['source'],w['job']['single'])
            if w['target'] is not None:
                new_target(w['dest'],w['target'].name).mkdir()
            w['phase']='copying';scope=w['plan'];w['plan']=None
        try:result=self.engine.execute_detached(scope)
        except Exception as exc:
            with self.guard:w['phase']='failed';w['error']=str(exc)
            raise
        if w['target'] is not None:
            write_m3u(w['target'],result,guarded_path)
        with self.guard:w['phase']='complete' ;w['result']=result;w.pop('preview',None)
        return result
