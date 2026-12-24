import os, shutil, tempfile, subprocess, unittest
from pathlib import Path
from authorized_import import discover, convert_batch, convert_one
class ImportTests(unittest.TestCase):
 def setUp(self):
    self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
    self.root=Path(self.tmp.name);self.output=self.root/'out';self.output.mkdir()
    self.ff=shutil.which('ffmpeg')
 def test_remote_and_list_denied(self):
    with self.assertRaises(ValueError): discover('https://youtube.com/watch?v=abc')
    (self.root/'fake.m3u8').touch()
    self.assertEqual(discover(self.root),[])
 def test_symlink_skipped(self):
    target=self.root/'real.wav';target.touch()
    try:(self.root/'alias.wav').symlink_to(target)
    except OSError as exc:
      if getattr(exc,'winerror',None)==1314:self.skipTest('Windows local symlink privilege unavailable')
      raise
    self.assertEqual(discover(self.root),[target])
 def test_convert_batch_preserves_original_and_no_overwrite(self):
    if not self.ff:self.skipTest('ffmpeg missing')
    for fmt in ('wav','mp4'):
        subprocess.run([self.ff,'-v','error','-f','lavfi','-i','sine=frequency=440:duration=0.25',str(self.root/f'نام.{fmt}')],check=True)
    original=self.root/'نام.wav';raw=original.read_bytes()
    occupied=self.output/'نام.mp3';occupied.write_bytes(b'protected')
    results=list(convert_batch(discover(self.root.parent/self.root.name)[:2],self.output,self.ff))
    self.assertEqual(sum(r[1] is not None for r in results),2)
    self.assertTrue((self.output/'نام (2).mp3').is_file())
    self.assertTrue((self.output/'نام (3).mp3').is_file())
    self.assertEqual(occupied.read_bytes(),b'protected');self.assertEqual(original.read_bytes(),raw)
 def test_disguised_playlist_is_not_opened_as_playlist(self):
    if not self.ff:self.skipTest('ffmpeg missing')
    bad=self.root/'fake.mp4';bad.write_text('#EXTM3U\nhttps://example.test/a.mp3\n')
    with self.assertRaises(ValueError):convert_one(bad,self.output,self.ff)
    self.assertEqual(list(self.output.iterdir()),[])
