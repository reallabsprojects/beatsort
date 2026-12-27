import hashlib, os, subprocess, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import media
from engine import Engine, grouping_genre, grouping_bpm, tempo_band

def fixture(p, genre=None, bpm=None):
    cmd=[media.tool('ffmpeg'),'-v','error','-f','lavfi','-i','anullsrc=r=11025:cl=mono','-t','0.5']
    if genre is not None: cmd += ['-metadata', f'genre={genre}']
    if bpm is not None: cmd += ['-metadata', f'bpm={bpm}']
    subprocess.run(cmd+[str(p)],check=True)

def scan(e,root):
    j=e.start_scan(e.validate_scan(root))
    assert j['done'].wait(90)
    return j

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

class ScanReliability(unittest.TestCase):
    def test_partial_walk_preserves_index_until_complete_scan(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/'source'; root.mkdir()
            hidden=root/'sub';hidden.mkdir()
            first=root/'a.flac';second=hidden/'b.flac'
            fixture(first,'Tech House',130);fixture(second,'Hard Techno',180)
            e=Engine(Path(d)/'db.sqlite')
            self.assertFalse(scan(e,root)['errors'])
            self.assertEqual(len(e.tracks()),2)
            def partial_walk(top, **kw):
                yield str(root), ['sub'], ['a.flac']
                err=PermissionError(13,'Permission denied',str(hidden))
                if kw.get('onerror'):kw['onerror'](err)
            with patch('engine.os.walk',side_effect=partial_walk):
                job=scan(e,root)
            self.assertEqual({Path(r['path']).name for r in e.tracks()},{'a.flac','b.flac'})
            self.assertTrue(job['errors'])
            second.unlink()
            self.assertFalse(scan(e,root)['errors'])
            self.assertEqual({Path(r['path']).name for r in e.tracks()},{'a.flac'})
    def test_repeated_real_tag_scan_preview_and_copy(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/'source';root.mkdir();out=Path(d)/'output';out.mkdir()
            cases=[('TechHouse',130,'Tech House','130–140 BPM'),('تک هاوس',139.9,'Tech House','130–140 BPM'),('Tech House',140,'Tech House','140–150 BPM'),('Hard Techno',180,'Hard Techno','180–190 BPM'),('Hard Techno',190,'Hard Techno','190–200 BPM'),('Groove',145,'Groove','140–150 BPM'),('Music',135,'Unknown Genre','130–140 BPM'),('Tech House;Hard Techno',150,'Review','150–160 BPM'),(None,None,'Unknown Genre','Unknown BPM'),('Future Custom Style',160,'Future Custom Style','160–170 BPM')]
            expected={}
            for n,(tag,bpm,g,b) in enumerate(cases):
                p=root/f'{n:02}.flac';fixture(p,tag,bpm);expected[p.name]=(g,b)
            baseline={p.name:sha(p) for p in root.iterdir()}
            e=Engine(Path(d)/'db.sqlite')
            j=scan(e,root);self.assertFalse(j['errors'])
            self.assertEqual(len(j['rows']),len(cases))
            for row in j['rows']:
                self.assertEqual((grouping_genre(row),tempo_band(grouping_bpm(row),10)[0]),expected[Path(row['path']).name])
            ids={r['path']:r['id'] for r in e.tracks()}
            p1,_=e.preview(out,j['rows'],detached=True)
            j2=scan(e,root);self.assertFalse(j2['errors'])
            p2,plan=e.preview(out,j2['rows'],detached=True)
            self.assertEqual(p1,p2);self.assertEqual(ids,{r['path']:r['id'] for r in e.tracks()})
            self.assertFalse(list(out.iterdir()))
            result=e.execute_detached(plan);self.assertEqual(result['copied'],len(cases));self.assertFalse(result['errors'])
            self.assertEqual({p.name:sha(p) for p in out.rglob('*.flac')},baseline)
            self.assertEqual({p.name:sha(p) for p in root.iterdir()},baseline)
            p3,_=e.preview(out,scan(e,root)['rows'],detached=True)
            self.assertEqual(len(p3['items']),0);self.assertEqual(len(p3['skipped']),len(cases))
            changed=next(out.rglob('*.flac'));changed.write_bytes(b'changed-copy')
            undo=e.undo();self.assertEqual(undo,{'removed':len(cases)-1,'kept':1});self.assertEqual(changed.read_bytes(),b'changed-copy')
            self.assertEqual({p.name:sha(p) for p in root.iterdir()},baseline)
    def test_changed_source_and_destination_collision_after_preview(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/'source';root.mkdir();out=Path(d)/'output';out.mkdir()
            a=root/'a.flac';b=root/'b.flac'
            fixture(a,'Tech House',130);fixture(b,'Hard Techno',180)
            e=Engine(Path(d)/'db.sqlite');j=scan(e,root)
            preview,plan=e.preview(out,j['rows'],detached=True)
            target=next(Path(x['dst']) for x in preview['items'] if Path(x['src']).name=='b.flac')
            target.parent.mkdir();target.write_bytes(b'existing')
            a.write_bytes(b'changed-source')
            r=e.execute_detached(plan)
            self.assertEqual(r['copied'],0);self.assertEqual(len(r['errors']),2)
            self.assertEqual(target.read_bytes(),b'existing');self.assertEqual(a.read_bytes(),b'changed-source')
            self.assertEqual(e.undo(),{'removed':0,'kept':0})
            self.assertFalse(list(out.rglob('.beatsort-copy-*')))

if __name__=='__main__':unittest.main()
