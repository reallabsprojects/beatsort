"""Browser-independent PCM playback and strict single-byte-range parsing."""
from pathlib import Path
import hashlib, subprocess, threading, wave, re
import media

class PlaybackCache:
    def __init__(self, directory):
        self.directory=Path(directory); self.lock=threading.Lock()
    def file(self, track):
        f=Path(track['path']); stat=f.stat()
        if f.suffix.lower()=='.wav':
            try:
                with wave.open(str(f),'rb') as w:
                    if w.getcomptype()=='NONE' and w.getsampwidth()==2 and w.getnchannels() in (1,2) and w.getnframes()>0:return f
            except (wave.Error,EOFError):pass
        key=hashlib.sha256(f'{f}|{stat.st_mtime_ns}|{stat.st_size}|pcm-v1'.encode()).hexdigest()
        out=self.directory/(key+'.wav')
        with self.lock:
            if not out.exists():
                tmp=out.with_suffix('.part.wav')
                try:
                    media.run('ffmpeg','-nostdin','-v','error','-y','-i',str(f),'-map','0:a:0','-vn','-ac','2','-ar','44100','-c:a','pcm_s16le',str(tmp),check=True,timeout=600,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
                    with wave.open(str(tmp),'rb') as w:
                        if w.getnframes()==0:raise ValueError('Decoded audio is empty')
                    tmp.replace(out)
                finally:tmp.unlink(missing_ok=True)
        return out

def byte_range(header,size):
    if size<=0:raise ValueError('Empty file')
    if not header:return 0,size-1,False
    m=re.fullmatch(r'bytes=(\d*)-(\d*)',header.strip())
    if not m or not any(m.groups()):raise ValueError('Invalid range')
    a,b=m.groups()
    if not a:
        if int(b)==0:raise ValueError('Invalid suffix')
        start=max(0,size-int(b));end=size-1
    else:
        start=int(a);end=min(size-1,int(b)) if b else size-1
    if start>=size or start>end:raise ValueError('Unsatisfiable range')
    return start,end,True
