import hashlib, tempfile, subprocess, unittest, wave, threading
from pathlib import Path
from unittest.mock import patch
import numpy as np
import media
from engine import Engine, grouping_genre, grouping_bpm, tempo_band, analyze
from genres import evidence
from beatsort_scanflow import Workflows, filters, matching

class QualityRegressions(unittest.TestCase):
    def test_band_boundaries_matrix(self):
        for width, starts in [(10,range(40,251,10)),(20,range(50,251,20))]:
            for start in starts:
                for delta in (-.70,-.01,0,.01,.70):
                    bpm=start+delta
                    if not 40<=bpm<=250:continue
                    with self.subTest(width=width,bpm=bpm):
                        expect=start-width if delta<0 else start
                        self.assertEqual(tempo_band(bpm,width)[1],expect)
                        row=dict(bpm=bpm,tag_bpm=start,tempo_source='audio',tempo_conflict=False)
                        self.assertEqual(tempo_band(grouping_bpm(row,width),width)[1],start)
                        row['tempo_conflict']=True
                        self.assertEqual(tempo_band(grouping_bpm(row,width),width),('Unknown BPM',None))
                        self.assertTrue(matching(row,filters({'tempo':'unknown','band':str(width)})))
    def test_placeholders_and_aliases(self):
        y=np.zeros(0)
        for value in ('Unknown Genre','N/A','نامشخص','None','Unspecified','(17)','17','Music','NULL'):
            with self.subTest(value=value):
                self.assertEqual(grouping_genre(dict(genre=value,genre_source='tag')),'Unknown Genre')
                result=evidence(value,'Track',["تک هاوس"],y,11025,None,None)
                self.assertEqual((result['genre'],result['genre_source']),('Tech House','path'))
        for tag in ('TechHouse;Tech House','TechHouse','TECH-HOUSE','تک‌هاوس'):
            self.assertEqual(evidence(tag,'Track',[],y,11025,None,None)['genre'],'Tech House')
        self.assertEqual(evidence('Tech House / Hard Techno','Track',[],y,11025,None,None)['genre'],'Review')
        self.assertEqual(evidence('Future Custom Style','Track',[],y,11025,None,None)['genre'],'Future Custom Style')
        self.assertEqual(grouping_genre({'genre':'Hard Techno','genre_source':'audio_model'}),'Review')
    def test_cancellation_waits_for_worker(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);wf=Workflows(Engine(root/'db.sqlite'),root/'db.sqlite')
            id='A'*35
            job={'done':threading.Event(),'cancel':threading.Event(),'total':1,'count':0,'errors':[]}
            wf.items[id]={'phase':'scanning','job':job,'plan':None}
            self.assertEqual(wf.cancel({'id':id}),{'cancelled':False,'phase':'cancelling'})
            self.assertEqual(wf.state({'id':id})['phase'],'cancelling')
            job['done'].set()
            self.assertEqual(wf.state({'id':id})['phase'],'cancelled')
    def test_tagged_flac_scan_preview_copy_and_model_review(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); source=root/'music';source.mkdir(); out=root/'sorted';out.mkdir()
            sr=11025;t=np.arange(sr*14)/sr
            cases=[('a',130,'Tech House'),('b',140,'TechHouse'),('c',180,'Hard Techno'),('d',130,'Unknown Genre'),('e',130,'Tech House;Hard Techno')]
            for name,bpm,genre in cases:
                phase=t%(60/bpm);y=.55*np.exp(-phase*35)*np.sin(2*np.pi*71*t)
                f=root/'source.wav'
                with wave.open(str(f),'wb') as w:w.setparams((1,2,sr,0,'NONE','not compressed'));w.writeframes((y*32767).astype('<i2').tobytes())
                subprocess.run([media.tool('ffmpeg'),'-v','error','-i',str(f),'-metadata',f'genre={genre}','-metadata',f'BPM={bpm}',str(source/(name+'.flac'))],check=True)
            before={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in source.iterdir()}
            e=Engine(root/'db.sqlite')
            with patch('engine.genre_model.suggest',return_value=[('Hard Techno',.9,.95),('House',.1,.1)]):
                j=e.start_scan(e.validate_scan(source),audio_genre=True);self.assertTrue(j['done'].wait(90))
            self.assertFalse(j['errors'])
            by_name={Path(x['path']).stem:x for x in e.tracks()}
            self.assertEqual(by_name['d']['genre'],'Review')
            self.assertEqual(by_name['d']['genre_hint'],'Hard Techno')
            self.assertEqual(by_name['e']['genre_source'],'conflict')
            preview,plan=e.preview(out,j['rows'],detached=True,band_width=10)
            self.assertEqual(preview['groups'],{'Hard Techno - 180–190 BPM':1,'Review - 130–140 BPM':2,'Tech House - 130–140 BPM':1,'Tech House - 140–150 BPM':1})
            self.assertFalse(list(out.iterdir()))
            result=e.execute_detached(plan);self.assertEqual(result['copied'],5)
            for item in preview['items']:
                p=Path(item['dst']);self.assertEqual(before[p.name],hashlib.sha256(p.read_bytes()).hexdigest())
            self.assertEqual(before,{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in source.iterdir()})
            repeat,_=e.preview(out,j['rows'],detached=True,band_width=10);self.assertFalse(repeat['items'])
if __name__=='__main__':unittest.main()
