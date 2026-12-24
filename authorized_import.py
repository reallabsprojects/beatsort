"""BeatSort authorized intake: platform guides + local-only batch MP3."""
import argparse
from pathlib import Path
import shutil
import stat
import subprocess
import tempfile
import os

GUIDES = {
    'youtube': 'https://support.google.com/youtube/answer/56100',
    'soundcloud': 'https://help.soundcloud.com/hc/en-us/articles/115003448787-Downloading-tracks',
    'soundcloud_playlists': 'https://help.soundcloud.com/hc/en-us/articles/46312437920411-Playlist-Issues-Troubleshooting',
}
# Force demuxers: never allow a local playlist disguised with a media extension.
DEMUX = {'.mp3':'mp3','.wav':'wav','.flac':'flac','.mp4':'mov',
         '.m4a':'mov','.mov':'mov','.aac':'aac','.ogg':'ogg',
         '.opus':'ogg','.webm':'matroska','.mkv':'matroska','.aiff':'aiff','.aif':'aiff'}
UNSAFE = getattr(stat,'FILE_ATTRIBUTE_REPARSE_POINT',0)
def _reparse(p):
    data = p.lstat()
    return p.is_symlink() or bool(getattr(data,'st_file_attributes',0) & UNSAFE)
def _local(value):
    raw = os.fspath(value)
    if '://' in raw or raw.startswith(('//','\\\\')):
        raise ValueError('Only local filesystem paths are supported')
    return Path(os.path.abspath(raw))
def _under_links(p):
    return any(_reparse(x) for x in (p, *p.parents))

def discover(folder, max_items=1000):
    root=_local(folder)
    if _under_links(root) or not root.is_dir():
        raise ValueError('Choose a non-linked local folder')
    out=[]
    for here, dirs, names in os.walk(root, followlinks=False):
        dirs[:]=sorted(n for n in dirs if not _reparse(Path(here)/n))
        for name in sorted(names):
            p=Path(here)/name
            if p.suffix.lower() not in DEMUX:continue
            if not _reparse(p) and p.is_file(): out.append(p)
            if len(out)>max_items:raise ValueError('Too many media files; select a smaller folder')
    return out

def convert_one(source, destination, ffmpeg, timeout=180):
    src, dest, binary=map(_local,(source,destination,ffmpeg))
    if _under_links(src) or _under_links(dest) or not dest.is_dir() or not src.is_file() or not binary.is_file():
        raise ValueError('Expected existing local media, output folder, and approved FFmpeg binary')
    if src.suffix.lower() not in DEMUX:
        raise ValueError('Unsupported local media format')
    if src.suffix.lower()=='.mp3':
        raise ValueError('Already MP3; no re-encoding needed')
    with tempfile.TemporaryDirectory(prefix='.beatsort-',dir=dest) as work:
        tmp=Path(work)/'audio.mp3'
        cmd=[str(binary),'-hide_banner','-loglevel','error','-nostdin',
             '-protocol_whitelist','file,pipe','-f',DEMUX[src.suffix.lower()]]
        if DEMUX[src.suffix.lower()]=='mov':
            cmd+=['-enable_drefs','0','-use_absolute_path','0']
        cmd+=['-i',str(src),'-map','0:a:0','-vn','-sn','-dn','-codec:a','libmp3lame','-q:a','2','-f','mp3','-n',str(tmp)]
        result=subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL,timeout=timeout,check=False,
                              creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        if result.returncode or not tmp.is_file() or tmp.stat().st_size==0:
            raise ValueError('Could not decode audio or FFmpeg has no MP3 encoder')
        for n in range(1,1001):
            target=dest/(src.stem+('' if n==1 else f' ({n})')+'.mp3')
            try: os.link(tmp,target)
            except FileExistsError:continue
            except OSError as exc:raise ValueError('Output volume must support safe hard-link creation (e.g. NTFS)') from exc
            return target
    raise ValueError('Too many output collisions')

def convert_batch(sources,destination,ffmpeg):
    for source in sources:
        try: yield (source,convert_one(source,destination,ffmpeg),None)
        except (ValueError,OSError,subprocess.TimeoutExpired) as exc: yield (source,None,str(exc))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ffmpeg',required=True)
    parser.add_argument('--output',required=True)
    parser.add_argument('--folder',action='append',default=[])
    parser.add_argument('files',nargs='*')
    args=parser.parse_args()
    src=args.files+[p for f in args.folder for p in discover(f)]
    if not src:parser.error('Select files or a local folder')
    failed=False
    for inp,out,error in convert_batch(src,args.output,args.ffmpeg):
        print(f'{inp} => {out or error}')
        failed|=out is None
    return int(failed)
if __name__=='__main__': raise SystemExit(main())
