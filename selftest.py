"""Packaged diagnostic: actual decode and DSP, plus Qt library imports."""
import json, tempfile, wave, sys
from pathlib import Path
import media

def verify(report):
    result={}
    try:
        import numpy as np
        import scipy
        from PySide6 import QtCore, QtWidgets, QtWebEngineWidgets
        from engine import analyze
        from playback import PlaybackCache
        result['qt']=QtCore.qVersion();result['scipy']=scipy.__version__
        for name in ('ffmpeg','ffprobe'):
            result[name]=media.check_output(name,'-version',timeout=15).decode(errors='replace').splitlines()[0]
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); wav=p/'test.wav';mp3=p/'test.mp3';rate=22050;t=np.arange(rate*6)/rate;y=sum(.2*np.sin(2*np.pi*440*2**((m-69)/12)*t) for m in (60,64,67))
            with wave.open(str(wav),'wb') as w:w.setparams((1,2,rate,0,'NONE','not compressed'));w.writeframes((y*32767).astype('<i2').tobytes())
            media.run('ffmpeg','-v','error','-y','-i',str(wav),str(mp3),check=True,timeout=30)
            row=analyze(mp3);out=PlaybackCache(p).file(row)
            with wave.open(str(out),'rb') as w:assert w.getsampwidth()==2 and w.getnframes()>0
            assert row['camelot']=='8B',row['key'];result['key']=row['key'];result['pcm_decode']='passed'
        result['ok']=True
    except Exception as e:result.update(ok=False,error=repr(e))
    Path(report).write_text(json.dumps(result,indent=2),encoding='utf-8');return 0 if result['ok'] else 1
