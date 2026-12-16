"""Offline DFF contact views. Requires Node, sharp and the v1.0 gta3 DXT texture set."""
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile
from swatches import extract
from materials import TABLE

ROOT=Path(__file__).resolve().parents[1]

def render(directory):
    env={**os.environ,'SWATCHES':str(directory.resolve()),'W':'2464'}
    subprocess.run(['node',str(ROOT/'tools/preview.cjs')],check=True,env=env)
    subprocess.run(['node',str(ROOT/'tools/guide.cjs')],check=True,env=env)
    subprocess.run(['node',str(ROOT/'tools/properties.cjs')],check=True,env=env)
    for old,new in [('house','houses'),('interior','salon'),('arena','stadium')]:
        shutil.copyfile(ROOT/'views'/f'{new}.png',ROOT/f'{old}.png')

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        extract(Path(sys.argv[1]),Path(tmp),{x[0] for x in TABLE.values()})
        render(Path(tmp))
