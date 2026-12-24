"""Resolve bundled tools first; development PATH is only a fallback."""
import os, shutil, subprocess, sys
from pathlib import Path
BASE=Path(__file__).resolve().parent

def tool(name):
    suffix='.exe' if os.name=='nt' else ''
    for directory in (BASE/'bin', Path(sys.executable).parent/'bin'):
        p=directory/(name+suffix)
        if p.is_file():return str(p)
    if not getattr(sys,'frozen',False):
        found=shutil.which(name)
        if found:return found
    raise RuntimeError(f'BeatSort media component {name} is missing. Install FFmpeg and FFprobe separately from trusted sources and make them available on PATH.')

def check_output(name,*args,**kw):
    if os.name=='nt':kw.setdefault('creationflags',subprocess.CREATE_NO_WINDOW)
    return subprocess.check_output([tool(name),*args],**kw)

def run(name,*args,**kw):
    if os.name=='nt':kw.setdefault('creationflags',subprocess.CREATE_NO_WINDOW)
    return subprocess.run([tool(name),*args],**kw)
