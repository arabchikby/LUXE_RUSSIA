"""Package a verified build after compiling the current server script."""
from pathlib import Path
from hashlib import sha256
import sys, tempfile, zipfile
from check_install import run, ROOT


def pack(path, files):
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        dest=Path(tmp)/path.name
        with zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
            for name,file in sorted(files.items()):
                info=zipfile.ZipInfo(name)
                archive.writestr(info,file.read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
        with zipfile.ZipFile(dest) as archive:
            assert archive.testzip() is None
            assert sorted(archive.namelist())==sorted(files)
        dest.replace(path)
    print(path.name,path.stat().st_size,sha256(path.read_bytes()).hexdigest())


if __name__=='__main__':
    assert __debug__
    amx=ROOT/'server/luxe_v2.amx'
    pwn=ROOT/'server/luxe_v2.pwn'
    if amx.stat().st_mtime_ns<pwn.stat().st_mtime_ns:
        raise ValueError('Recompile server/luxe_v2.pwn first')
    with tempfile.TemporaryDirectory() as tmp:
        target=Path(tmp)/'cache'
        run(Path(sys.argv[1]),target)
        pack(ROOT/'Luxe-v2-Android.zip',{f.relative_to(target).as_posix():f for f in target.rglob('*') if f.is_file()})
    pack(ROOT/'Luxe-v2-Server.zip',{'filterscripts/luxe_v2.amx':amx,
         'filterscripts/luxe_v2.pwn':pwn,'doors.json':ROOT/'doors.json'})
