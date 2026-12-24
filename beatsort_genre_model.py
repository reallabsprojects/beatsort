"""Offline optional Discogs-EffNet adapter; model suggestions are not verified tags."""
import functools,hashlib,importlib,json,math,os,subprocess,sys
from pathlib import Path
from genres import canonical_label
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
import media

FILES={
 'discogs-effnet-bsdynamic-1.onnx':'a280825b334797cf677939db8cd5762c0392aedd0ca6415dbc1cd083f045e43c',
 'discogs-effnet-bsdynamic-1.json':'a2e85b2e7372d5f8e0f35bdd6aeae1139f101087d183d0b2fb60b0ea0f01a0ff'
}
def model_home():
    return Path(os.environ.get('LOCALAPPDATA',str(Path.home()))) / 'BeatSort' / 'GenreModel'
def appears_available():
    p=model_home()
    return all((p/x).is_file() for x in FILES) and (p/'runtime'/'onnxruntime'/'capi'/'onnxruntime.dll').is_file()
@functools.lru_cache(maxsize=1)
def _load():
    home=model_home()
    if not appears_available():raise RuntimeError('The local audio genre model is not installed.')
    for file,want in FILES.items():
        with (home/file).open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest()!=want:raise RuntimeError('The local audio genre model failed verification.')
    sys.path.append(str(home/'runtime'))
    try:ort=importlib.import_module('onnxruntime')
    except ImportError as exc:raise RuntimeError('The local audio genre runtime is unavailable.') from exc
    if ort.__version__!='1.20.1':raise RuntimeError('The local audio genre runtime version is unsupported.')
    opt=ort.SessionOptions();opt.intra_op_num_threads=2;opt.inter_op_num_threads=1
    try:s=ort.InferenceSession(str(home/next(iter(FILES))),opt,providers=['CPUExecutionProvider'])
    except Exception as exc:raise RuntimeError('The local audio genre model could not start.') from exc
    names=json.loads((home/'discogs-effnet-bsdynamic-1.json').read_text(encoding='utf-8'))['classes']
    spec=s.get_inputs()[0]
    target=next((x for x in s.get_outputs() if x.shape[-1]==400),None)
    if len(names)!=400 or spec.shape[-2:]!=[128,96] or target is None:raise RuntimeError('Invalid model input/output.')
    return s,spec.name,target.name,names

@functools.lru_cache(maxsize=1)
def frontend():
    hz=np.fft.rfftfreq(512,1/16000)
    mel=np.linspace(0,15+np.log(8)/(np.log(6.4)/27),98)
    freq=np.where(mel<15,mel*(200/3),1000*np.exp(np.log(6.4)/27*(mel-15)))
    a,b,c=freq[:-2,None],freq[1:-1,None],freq[2:,None]
    bank=(np.maximum(0,np.minimum((hz-a)/(b-a),(c-hz)/(c-b)))*2/(c-a)).astype('float32')
    return bank,np.hanning(512).astype('float32')

def suggest(path):
    session,model_input,model_output,labels=_load()
    permitted=['-protocol_whitelist','file,pipe','-format_whitelist','aac,aiff,flac,mov,mp3,ogg,wav']
    bound=media.check_output('ffprobe',*permitted,'-v','error','-show_entries','format=duration','-of','default=nw=1:nk=1',str(path),timeout=10)
    dur=float(bound.strip())
    if not math.isfinite(dur) or dur<4:return []
    kernels,hann=frontend(); batch=[]
    for offset in sorted({max(0,min(dur-11,dur*x)) for x in (.22,.48,.72)}):
        raw=media.check_output('ffmpeg','-nostdin',*permitted,'-v','error','-ss',str(offset),'-i',str(path),'-vn','-sn','-dn','-t','10','-ac','1','-ar','16000','-f','f32le','pipe:1',timeout=15)
        y=np.frombuffer(raw,'<f4')
        if y.size<33000 or not np.isfinite(y).all():continue
        fft=np.fft.rfft(sliding_window_view(y,512)[::256]*hann,axis=1)
        m=np.log10(1+10000*((fft.real**2+fft.imag**2).astype('float32')@kernels.T)).astype('float32')
        batch.extend(m[k:k+128] for k in range(0,len(m)-127,124))
    if not batch:return []
    raw=session.run([model_output],{model_input:np.ascontiguousarray(batch,dtype='float32')})[0]
    if raw.shape!=(len(batch),400) or not np.isfinite(raw).all():return []
    score=raw.mean(axis=0)
    return [(labels[i].split('---',1)[-1],float(score[i]),float((raw[:,i]>=.20).mean())) for i in np.argsort(score)[-3:][::-1]]

def enriched(row,guesses):
    if not guesses or row.get('genre_source') not in ('unknown','audio'):return row
    best,score,agreement=guesses[0]
    secondary=guesses[1][1] if len(guesses)>1 else 0
    data=dict(row,audio_genre_options=[g[0] for g in guesses if g[1]>=.14])
    # The model is a suggestion, not verified metadata or a calibrated
    # probability. Even strong predictions stay in Review until inspected.
    if score>=.43 and score-secondary>=.13 and agreement>=.73:
        data.update(genre='Review',genre_source='audio_model',genre_hint=canonical_label(best))
    return data

