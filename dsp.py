"""Local estimated key and acoustic descriptors; no external model or API."""
import numpy as np
from scipy.signal import find_peaks
NOTES='C C# D Eb E F F# G Ab A Bb B'.split()
MAJOR=[8,3,10,5,12,7,2,9,4,11,6,1]
MINOR=[5,12,7,2,9,4,11,6,1,8,3,10]
PROFILES=[np.array([6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88]),np.array([6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17])]
def descriptors(y,rate):
    out=dict(key='',camelot='',key_confidence=None,key_source='unknown',features=None,rms_db=None,peak_db=None)
    if len(y)<rate*2 or np.max(np.abs(y))<1e-5:return out
    out['rms_db']=round(float(20*np.log10(max(1e-9,np.sqrt(np.mean(y*y))))),2);out['peak_db']=round(float(20*np.log10(max(1e-9,np.max(np.abs(y))))),2)
    n=8192; hop=4096; freqs=np.fft.rfftfreq(n,1/rate); win=np.hanning(n); chroma=np.zeros(12); bands=[]
    edges=np.geomspace(55,rate/2,13)
    for i in range(0,len(y)-n+1,hop):
        frame=y[i:i+n]; spec=np.abs(np.fft.rfft(frame*win)); power=spec**2
        if power.sum()<1e-8:continue
        b=np.array([power[(freqs>=a)&(freqs<b)].sum() for a,b in zip(edges,edges[1:])]);bands.append(b/max(1e-12,b.sum()))
        peaks,_=find_peaks(spec); peaks=peaks[(freqs[peaks]>=55)&(freqs[peaks]<=2500)]; peaks=sorted(peaks,key=lambda p:spec[p],reverse=True)[:12]
        if not peaks:continue
        for p in peaks:
            if spec[p]<spec[peaks[0]]*.07:continue
            v=np.log(np.maximum(spec[p-1:p+2],1e-12));den=v[0]-2*v[1]+v[2];off=np.clip(.5*(v[0]-v[2])/den,-.5,.5) if den else 0
            midi=69+12*np.log2((p+off)*rate/n/440);note=int(round(midi))%12
            chroma[note]+=spec[p]**.7
    if not bands:return out
    ch=chroma/max(1e-12,chroma.sum());band=np.mean(bands,axis=0);out['features']={'chroma':ch.round(6).tolist(),'bands':band.round(6).tolist()}
    if np.count_nonzero(ch>.045)<3 or np.std(ch)<.025:return out
    scores=[]
    for mode,prof in enumerate(PROFILES):
        for k in range(12):scores.append((float(np.corrcoef(ch,np.roll(prof,k))[0,1]),k,mode))
    scores.sort(reverse=True); score,k,mode=scores[0];margin=score-scores[1][0]
    if score<.48 or margin<.025:return out
    out.update(key=NOTES[k]+(' minor' if mode else ' major'),camelot=str((MINOR if mode else MAJOR)[k])+('A' if mode else 'B'),key_confidence=round(margin,3),key_source='estimated')
    return out

def similarity(seed,tracks):
    def cos(a,b):
        a=np.array(a);b=np.array(b);den=np.linalg.norm(a)*np.linalg.norm(b);return float(np.dot(a,b)/den) if den else None
    result=[]
    for t in tracks:
        if t['id']==seed['id']:continue
        if t.get('hash')==seed.get('hash'):result.append(dict(track=t,score=1.,reason='Exact duplicate'));continue
        a=seed.get('features');b=t.get('features')
        if not a or not b:continue
        parts=[]
        for name,w in [('chroma',.40),('bands',.35)]:
            v=cos(a[name],b[name]);
            if v is not None:parts.append((v,w))
        if seed.get('bpm') and t.get('bpm'):
            delta=abs(np.log2(t['bpm']/seed['bpm']));delta=min(delta,abs(delta-1));parts.append((float(np.exp(-8*delta)),.25))
        if not parts:continue
        score=sum(v*w for v,w in parts)/sum(w for v,w in parts)
        result.append(dict(track=t,score=round(score,3),reason='Acoustic descriptor similarity (not song identity)'))
    return sorted(result,key=lambda r:r['score'],reverse=True)[:30]
