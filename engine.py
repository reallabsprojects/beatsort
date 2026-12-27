"""Local, read-only audio index and non-destructive copy organizer."""
import hashlib, json, os, shutil, sqlite3, subprocess, tempfile, threading, uuid
from pathlib import Path
from contextlib import contextmanager
import numpy as np
from scipy.signal import correlate, find_peaks
from dsp import descriptors, similarity
import media
from genres import evidence,folder,is_generic,canonical_label
import beatsort_genre_model as genre_model
import stat, math, re
def reparse(p):
    try:
        st=p.lstat();return p.is_symlink() or bool(getattr(st,"st_file_attributes",0)&stat.FILE_ATTRIBUTE_REPARSE_POINT)
    except FileNotFoundError:return False
def guarded_path(p):return not any(reparse(x) for x in (p,*p.parents))
EXT={'.mp3','.wav','.flac','.aac','.aiff','.aif','.m4a','.ogg','.opus'}

def digest(p):
    with open(p,'rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def grouping_genre(row):
    label=str(row.get('genre') or '').strip()
    if label.casefold()=='review' or row.get('genre_source') in ('audio','conflict','audio_model'):
        return 'Review'
    if is_generic(label) or row.get('genre_source')=='unknown':
        return 'Unknown Genre'
    return canonical_label(label)

def tempo_band(bpm,width=10):
    if type(width) is not int or width not in (10,20):raise ValueError('Invalid tempo range width.')
    if type(bpm) not in (int,float) or not math.isfinite(bpm) or not 40<=bpm<=250:
        return 'Unknown BPM',None
    # In 20-BPM mode 130 belongs to 130–150, and 150 to 150–170.
    anchor=10 if width==20 else 0
    start=math.floor((bpm-anchor)/width)*width+anchor
    return f'{start}–{start+width} BPM',start

def grouping_bpm(row, width=10):
    """Use a corroborating boundary tag only for folder grouping."""
    if row.get('tempo_conflict') is True:return None
    bpm=row.get('bpm')
    tag=row.get('tag_bpm')
    if (row.get('tempo_source')=='audio' and row.get('tempo_conflict') is False
            and type(bpm) in (int,float) and math.isfinite(bpm)
            and type(tag) in (int,float) and math.isfinite(tag)
            and 40<=bpm<tag<=250 and tag-bpm<=0.75
            and tempo_band(tag,width)[1]==tag):
        return tag
    return bpm

def parse_bpm_tag(value):
    # Accept common Persian/Arabic decimal separators and numeric glyphs. Only finite
    # values in the supported tag range count as evidence; malformed bpm cannot mask tbpm.
    import unicodedata
    raw=unicodedata.normalize('NFKC',str(value or '')).strip().replace(',', '.').replace('٫', '.')
    raw=''.join(str(unicodedata.decimal(ch)) if ch.isdecimal() else ch for ch in raw)
    match=re.fullmatch(r'([0-9]{2,3}(?:\.[0-9]+)?)\s*(?:BPM)?',raw,re.I)
    if not match:return None
    value=float(match.group(1))
    return value if math.isfinite(value) and 40<=value<=250 else None

def tempo_tag_evidence(tags):
    primary,secondary=(parse_bpm_tag(tags.get(k)) for k in ('bpm','tbpm'))
    conflict=primary is not None and secondary is not None and abs(primary-secondary)>.75
    return (primary if primary is not None else secondary), conflict

def analyze(p,root=None):
    info=json.loads(media.check_output('ffprobe','-protocol_whitelist','file,pipe','-format_whitelist','aac,aiff,flac,mov,mp3,ogg,wav','-v','error','-show_streams','-show_format','-of','json',str(p),timeout=30))
    tracks=info.get('streams',[])
    audio=next((x for x in tracks if x.get('codec_type')=='audio'),{})
    info=info['format']
    # Container tags take precedence, but some M4A/Opus files use stream tags.
    tags={k.lower():v for k,v in (audio.get('tags') or {}).items()}
    tags.update({k.lower():v for k,v in (info.get('tags') or {}).items()})
    duration=float(info.get('duration') or audio.get('duration') or 0) if (info.get('duration') or audio.get('duration') or '0')!='N/A' else 0; rate=11025
    raw=media.check_output('ffmpeg','-protocol_whitelist','file,pipe','-format_whitelist','aac,aiff,flac,mov,mp3,ogg,wav','-nostdin','-v','error','-i',str(p),'-t','120','-vn','-ac','1','-ar',str(rate),'-f','f32le','-',timeout=90)
    y=np.nan_to_num(np.frombuffer(raw,dtype='<f4'),nan=0.,posinf=0.,neginf=0.); bpm=None; confidence=None; alternate=None; alternate_support=None; wave=[]
    if len(y):
        wave=[round(float(np.max(np.abs(a))),3) if len(a) else 0 for a in np.array_split(y,64)]
    if len(y)>rate*4:
        hop=128; n=512; frames=np.lib.stride_tricks.sliding_window_view(y,n)[::hop]; spec=np.log1p(np.abs(np.fft.rfft(frames*np.hanning(n))))
        onset=np.maximum(0,np.diff(spec,axis=0)).mean(axis=1); onset-=onset.mean()
        ac=correlate(onset,onset,mode='full',method='fft')[len(onset)-1:]; lo=int(60*rate/hop/200); hi=min(len(ac)-2,math.ceil(60*rate/hop/65))
        if hi>=lo and ac[0]>1e-8:
            # find_peaks excludes its slice endpoints. Inspect one neighboring
            # sample on each side so true peaks at the lag limits stay eligible.
            # Round the maximum lag outward: a 65-BPM impulse is centered at
            # 79.51 onset frames, and its discrete peak may be lag 80.
            left=max(0,lo-1); right=min(len(ac),hi+2)
            peaks,_=find_peaks(ac[left:right]); peaks=peaks+left
            peaks=peaks[(peaks>=lo)&(peaks<=hi)]
            if len(peaks) and max(float(ac[i]) for i in peaks)>0:
                best=max(float(ac[i]) for i in peaks); lag=int(min(i for i in peaks if ac[i]>=best*0.75))
                quality=float(ac[lag]/ac[0]);
                if quality>0.08 and lag<len(ac)-1:
                    offset=0.; den=ac[lag-1]-2*ac[lag]+ac[lag+1]
                    if den:offset=float(np.clip(.5*(ac[lag-1]-ac[lag+1])/den,-.5,.5))
                    bpm=round(60*rate/hop/(lag+offset),1); confidence=round(quality,2)
                    # Detect a distinct shorter-period peak near double BPM. Keep the existing primary and sorting semantics.
                    # Lag tolerance is intentionally tied to FFT/onset resolution, not an unconditional doubling rule.
                    half=lag/2
                    matches=[int(i) for i in peaks if i<lag and abs(i-half)<=max(1.0,half*.025)]
                    if matches:
                        alt=max(matches,key=lambda i:ac[i])
                        strength=float(ac[alt]/ac[0]); relative=float(ac[alt]/ac[lag])
                        if strength>=.35 and relative>=.67:
                            alt_offset=0.
                            alt_den=ac[alt-1]-2*ac[alt]+ac[alt+1]
                            if alt_den:alt_offset=float(np.clip(.5*(ac[alt-1]-ac[alt+1])/alt_den,-.5,.5))
                            alternate=round(60*rate/hop/(alt+alt_offset),1)
                            alternate_support=round(relative,2)

    measured_bpm=bpm
    tag_bpm,tag_conflict=tempo_tag_evidence(tags)
    tempo_source='audio' if bpm else 'unknown'
    tempo_conflict=tag_conflict or bool(tag_bpm is not None and bpm and min(abs(bpm-tag_bpm),abs(2*bpm-tag_bpm),abs(.5*bpm-tag_bpm))>3)
    if tag_bpm is not None and (not bpm or (not tempo_conflict and abs(bpm-tag_bpm)>3)):
        bpm=tag_bpm;tempo_source='tag';confidence=None
    if tempo_source!='audio' or (tag_bpm is not None and abs(tag_bpm-(bpm or 0))<=3):
        alternate=None;alternate_support=None
    extra=descriptors(y,rate); tag_key=tags.get('initialkey',tags.get('key',''))
    if not extra['key'] and tag_key:extra.update(key=tag_key,key_source='tag')
    parents=(p.relative_to(root).parts[:-1] if root and p.is_relative_to(root) else ())
    g=evidence(tags.get('genre'),p.stem,(*parents,root.name) if root else parents,y,rate,bpm,confidence)
    return dict(**extra,**g,tempo_alternate_bpm=alternate,tempo_alternate_support=alternate_support,tag_key=tag_key,analysis_version=5,tempo_source=tempo_source,tempo_conflict=tempo_conflict,tag_bpm=tag_bpm,measured_bpm=measured_bpm,scan_root=str(root) if root else '',title=tags.get('title',p.stem),artist=tags.get('artist',''),bpm=bpm,confidence=confidence,duration=duration,format=p.suffix[1:].upper(),wave=wave,size=p.stat().st_size,hash=digest(p),path=str(p),mtime=p.stat().st_mtime)

class Engine:
    def __init__(self,db):
        self.db=str(db); self.lock=threading.RLock(); self.pause=threading.Event(); self.pause.set(); self.state={'running':False,'done':0,'total':0,'errors':[],'root':'','current':''}; self.plans={}
        with self.connect() as c:c.executescript('CREATE TABLE IF NOT EXISTS tracks(id INTEGER PRIMARY KEY,path TEXT UNIQUE, data TEXT NOT NULL); CREATE TABLE IF NOT EXISTS operations(id INTEGER PRIMARY KEY, files TEXT NOT NULL);')
    @contextmanager
    def connect(self):
        c=sqlite3.connect(self.db,timeout=30)
        try:
            with c:yield c
        finally:c.close()
    def tracks(self):
        with self.connect() as c: rows=c.execute('SELECT id,data FROM tracks ORDER BY id').fetchall()
        return [dict(json.loads(d),id=i) for i,d in rows]
    def track(self,i):
        with self.connect() as c:r=c.execute('SELECT data FROM tracks WHERE id=?',(i,)).fetchone()
        if not r:raise ValueError('Track not found')
        return json.loads(r[0])
    def find_track_by_path(self,p):
        with self.connect() as c:
            r=c.execute('SELECT data FROM tracks WHERE path=?',(str(p),)).fetchone()
            return json.loads(r[0]) if r else None
    def similar(self,i):
        rows=self.tracks(); seed=next((t for t in rows if t['id']==i),None)
        if seed is None:raise ValueError('Track not found')
        return similarity(seed,rows)
    def scan(self,root):
        return self.start_scan(self.validate_scan(root))
    def validate_scan(self,root):
        raw=os.fspath(root).strip()
        if len(raw)>1 and raw[0]==raw[-1]==chr(34):raw=raw[1:-1]
        if '://' in raw or raw[:2] in ('//',chr(92)*2):raise ValueError('Choose a local audio file or folder.')
        root=Path(raw).expanduser()
        if not root.is_absolute():raise ValueError('Enter an absolute local path.')
        root=Path(os.path.abspath(root))
        if not guarded_path(root):raise ValueError('Unsafe source path')
        single=root.is_file()
        if not single and not root.is_dir():raise ValueError('Audio file or folder not found.')
        if single and root.suffix.lower() not in EXT:raise ValueError('Unsupported scan file type.')

        media.tool('ffmpeg'); media.tool('ffprobe')
        return root,single
    def start_scan(self,validated,audio_genre=False):
        root,single=validated
        job={'done':threading.Event(),'cancel':threading.Event(),'rows':[], 'errors':[], 'source':root, 'single':single, 'total':0,'count':0,'audio_genre':audio_genre,'audio_genre_error':False}
        with self.lock:
            if self.state['running']:raise ValueError('Scan already running')
            self.state=dict(running=True,done=0,total=0,errors=[],root=str(root),scope='file' if single else 'folder',current='Discovering files');self.pause.set()
        threading.Thread(target=self._scan,args=(root,single,job),daemon=True).start()
        return job
    def _scan(self,root,single=False,job=None):
        try:
            files=[root] if single else []
            discovery_complete=True
            def walk_error(exc):
                nonlocal discovery_complete
                discovery_complete=False
                self.state['errors'].append(f'Could not fully discover source folders: {str(exc)[:200]}')
            if not single:
                for base,dirs,names in os.walk(root,followlinks=False,onerror=walk_error):
                    if job and job['cancel'].is_set():break
                    parent=Path(base)
                    if not guarded_path(parent):dirs[:]=[];continue
                    dirs[:]=[name for name in dirs if guarded_path(parent/name)]
                    for name in names:
                        p=parent/name
                        if p.suffix.lower() in EXT and guarded_path(p) and p.is_file():files.append(p)
                files.sort(key=lambda p:(str(p).casefold(),str(p)))
            self.state['total']=len(files)
            if job is not None:job['total']=len(files)
            found={str(p) for p in files}
            for p in files:
                while not self.pause.wait(.1):
                    if job and job['cancel'].is_set():break
                if job and job['cancel'].is_set():break
                self.state['current']=str(p)
                try:
                    if not (p.is_file() and guarded_path(p)):raise ValueError('Audio file or folder not found.')
                    scope=(root.parent if single else root)
                    if single:
                        try:
                            prev=self.find_track_by_path(p)
                            saved=Path(prev.get('scan_root','')) if prev else root.parent
                            if saved.is_absolute() and p.is_relative_to(saved) and saved!=p:scope=saved
                        except (ValueError,OSError):pass
                    d=analyze(p,scope)
                    if job is not None:
                        if job['audio_genre'] and not job['audio_genre_error'] and d.get('genre_source') in ('unknown','audio') and not job['cancel'].is_set():
                            try:d=genre_model.enriched(d,genre_model.suggest(p))
                            except RuntimeError:job['audio_genre_error']=True
                            except (OSError,ValueError,subprocess.SubprocessError):pass
                            except Exception:job['audio_genre_error']=True
                        job['rows'].append(d)
                    with self.connect() as c:c.execute('INSERT INTO tracks(path,data) VALUES(?,?) ON CONFLICT(path) DO UPDATE SET data=excluded.data',(str(p),json.dumps(d)))
                except Exception as e:
                    with self.connect() as c:c.execute('DELETE FROM tracks WHERE path=?',(str(p),))
                    self.state['errors'].append(f'{p.name}: {str(e)[:200]}')
                self.state['done']+=1
                if job is not None:job['count']+=1
            if not single and discovery_complete and not (job and job['cancel'].is_set()):
                existing=self.tracks()
                stale=((t['path'],) for t in existing if t.get('scan_root')==str(root) and t['path'] not in found)
                with self.connect() as c:c.executemany('DELETE FROM tracks WHERE path=?',stale)
        except Exception as e:self.state['errors'].append(str(e))
        finally:
            with self.lock:
                if job is not None:job['errors']=list(self.state['errors'])
                self.state['current']='Cancelled' if job and job['cancel'].is_set() else 'Complete'
                self.state['running']=False
                if job is not None:job['done'].set()
    def preview(self,dest,rows=None,detached=False,band_width=10):
        dest=Path(dest).expanduser()
        if not dest.is_absolute():raise ValueError('Destination must be an absolute path')
        dest=Path(os.path.abspath(dest)); items=[]; reserved={}; skipped=[]
        if not guarded_path(dest):raise ValueError('Unsafe destination path')
        for t in sorted(self.tracks() if rows is None else rows,key=lambda t:(t['path'].casefold(),t['path'])):
            src=Path(t['path']); bpm=grouping_bpm(t,band_width)
            band,lower=tempo_band(bpm,band_width)
            scan_root=Path(t.get('scan_root') or src.parent)
            if dest.is_relative_to(scan_root) or src.is_relative_to(dest):raise ValueError('Choose a separate output folder outside the source folders')
            label=grouping_genre(t); gs=t.get('genre_source') or ('tag' if label not in ('Unknown Genre','Review') else 'unknown')
            group=f'{folder(label)[:76]} - {band}'
            def skip(reason):
                skipped.append({'src':str(src),'reason':reason})
            if not src.is_file() or not guarded_path(src):
                skip('missing_or_unsafe_source');continue
            group=t.get("_playlist_group") or group
            base=dest/group
            if not guarded_path(base):
                skip('unsafe_destination');continue
            for i in range(1,1001):
                name=src.name if i==1 else f'{src.stem[:190]} ({i}){src.suffix}'
                target=base/name;key=str(target).casefold()
                if not guarded_path(target):
                    skip('unsafe_destination');break
                if key in reserved:
                    if reserved[key]==t['hash']:
                        skip('duplicate');break
                    continue
                try:
                    if target.exists():
                        if target.is_file() and digest(target)==t['hash']:
                            skip('already_copied');break
                        continue
                except OSError:
                    skip('unreadable_destination');break
                items.append({'src':str(src),'dst':str(target),'hash':t['hash'],'genre':label,'genre_source':gs,
                    'genre_hint':t.get('genre_hint',''),'tempo_conflict':t.get('tempo_conflict',False),'tag_bpm':t.get('tag_bpm'),'measured_bpm':t.get('measured_bpm'),'audio_genre_options':t.get('audio_genre_options',[]),'group':group,'range_start':lower,'collision_renamed':i>1})
                reserved[key]=t['hash'];break
            else:skip('collision_limit')
        items.sort(key=lambda i:(i['genre'].casefold(),i['range_start'] if i['range_start'] is not None else 1000,i['dst'].casefold(),i['dst']))
        if any('_playlist_group' in x for x in (rows or [])):items.sort(key=lambda i:i['group'])
        groups={}
        for i in items:groups[i['group']]=groups.get(i['group'],0)+1
        if detached:return {'items':items,'skipped':skipped,'groups':groups},(dest,items)
        token=uuid.uuid4().hex
        with self.lock:self.plans={token:(dest,items)}
        return {'token':token,'items':items,'skipped':skipped}
    def execute(self,token):
        with self.lock:
            if token not in self.plans:raise ValueError('Preview expired')
            return self.execute_detached(self.plans.pop(token))
    def execute_detached(self,scope):
        with self.lock:
            dest,items=scope; done=[]; errors=[]
            with self.connect() as c:
                if not items:return {'copied':0,'errors':[], 'files':[]}
                op=c.execute('INSERT INTO operations(files) VALUES(?)',('[]',)).lastrowid;c.commit()
                for item in items:
                    src=Path(item['src']);dst=Path(item['dst']);tmp=None
                    try:
                        if not guarded_path(src) or not guarded_path(dst) or not dst.resolve().is_relative_to(dest.resolve()) or digest(src)!=item['hash']:raise ValueError('Source or destination changed')
                        dst.parent.mkdir(parents=True,exist_ok=True)
                        if not guarded_path(dst):raise ValueError('Unsafe destination path')
                        fd,temp=tempfile.mkstemp(dir=dst.parent,prefix='.beatsort-copy-')
                        tmp=Path(temp)
                        with os.fdopen(fd,'wb') as b, src.open('rb') as a:
                            shutil.copyfileobj(a,b);b.flush();os.fsync(b.fileno())
                        if digest(tmp)!=item['hash']:raise ValueError('Copy verification failed')
                        if not guarded_path(dst):raise ValueError('Unsafe destination path')
                        if os.name=='nt':os.rename(tmp,dst)
                        else:os.link(tmp,dst)
                        done.append(item);c.execute('UPDATE operations SET files=? WHERE id=?',(json.dumps(done),op));c.commit()
                    except Exception as e:
                        errors.append(f'{src.name}: {e}')
                    finally:
                        if tmp is not None:tmp.unlink(missing_ok=True)
            if not done:
                with self.connect() as c:c.execute('DELETE FROM operations WHERE id=?',(op,))
            return {'copied':len(done),'errors':errors,'files':[x['dst'] for x in done]}
    def undo(self):
        with self.lock,self.connect() as c:
            r=c.execute('SELECT id,files FROM operations ORDER BY id DESC LIMIT 1').fetchone()
            if not r:return {'removed':0,'kept':0}
            keep=[];removed=0
            for t in json.loads(r[1]):
                p=Path(t['dst'])
                try:
                    if p.is_file() and guarded_path(p) and digest(p)==t['hash'] and guarded_path(Path(t['src'])) and Path(t['src']).is_file() and digest(t['src'])==t['hash']:p.unlink();removed+=1
                    elif p.exists():keep.append(t)
                except OSError:keep.append(t)
            c.execute('DELETE FROM operations WHERE id=?',(r[0],));return {'removed':removed,'kept':len(keep)}

