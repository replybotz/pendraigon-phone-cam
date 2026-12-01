#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build an x86-64 AppImage from pinned, SHA-256 checked upstream inputs.
Requires Python 3.12+, curl, cc, and network for initial downloads.
Use a glibc <= 2.35 builder for a <= 2.35 bridge baseline.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import tarfile

ROOT=Path(__file__).resolve().parents[1]
VERSION='0.1.0-alpha.1'
def sha(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    return h.hexdigest()
def fetch(item,cache):
    path=cache/item['filename']
    if not path.exists():
        temp=path.with_suffix(path.suffix+'.part')
        subprocess.run(['curl','--fail','--location','--retry','2','--max-time','240',item['url'],'-o',str(temp)],check=True)
        temp.replace(path)
    if sha(path)!=item['sha256']: raise RuntimeError('Hash mismatch: '+str(path))
    return path

def build(work,output):
    if platform.machine() not in ('x86_64','AMD64'): raise RuntimeError('This binary recipe targets x86-64; source install supports the host compiler architecture.')
    manifest=json.loads((ROOT/'packaging/dependencies.json').read_text())
    cache=work/'cache'; cache.mkdir(parents=True,exist_ok=True)
    inputs={name:fetch(manifest[name],cache) for name in ('python','scrcpy','appimagetool','runtime')}
    appdir=work/'PendrAIgonPhoneCam.AppDir'
    if appdir.exists(): shutil.rmtree(appdir)
    appdir.mkdir()
    with tarfile.open(inputs['python']) as t: t.extractall(appdir,filter='data')
    backend=appdir/'backend'; backend.mkdir()
    extract=work/'backend-extract'
    if extract.exists(): shutil.rmtree(extract)
    extract.mkdir()
    with tarfile.open(inputs['scrcpy']) as t: t.extractall(extract,filter='data')
    src=next(extract.iterdir())
    for p in src.iterdir():
        if p.is_file(): shutil.copy2(p,backend/p.name)
    python=appdir/'python/bin/python3'
    wheels=cache/'wheels'; wheels.mkdir(exist_ok=True)
    pinned=('PyQt6==6.7.1','PyQt6-Qt6==6.7.3','PyQt6-sip==13.8.0')
    if not all((wheels/x['filename']).exists() for x in manifest['wheels']):
        subprocess.run([str(python),'-m','pip','download','--no-cache-dir','--only-binary=:all:','--dest',str(wheels),*pinned],check=True)
    wheel_paths=[]
    for item in manifest['wheels']:
        p=wheels/item['filename']
        if sha(p)!=item['sha256']: raise RuntimeError('Wheel hash mismatch: '+p.name)
        wheel_paths.append(str(p))
    subprocess.run([str(python),'-m','pip','install','--no-cache-dir','--no-index','--no-deps',*wheel_paths],check=True)
    target=appdir/'usr/share/pendraigon-phone-cam'; target.mkdir(parents=True)
    for p in ROOT.iterdir():
        if p.is_file() and p.name not in ('live_bridge.so',): shutil.copy2(p,target/p.name)
    shutil.copytree(ROOT/'licenses',target/'licenses')
    cc=shutil.which('cc') or shutil.which('gcc')
    if not cc: raise RuntimeError('C compiler missing')
    subprocess.run([cc,'-shared','-fPIC','-O2','-Wall','-Wextra','-Werror','-o',str(target/'live_bridge.so'),str(target/'live_bridge.c'),'-ldl','-pthread'],check=True)
    versions=subprocess.check_output(['readelf','--version-info',str(target/'live_bridge.so')],text=True)
    import re
    if any(tuple(map(int,m.split('.')))> (2,35) for m in re.findall(r'GLIBC_(\d+\.\d+)',versions)):
        raise RuntimeError('Bridge requires glibc newer than 2.35; build on Ubuntu 22.04 or another compatible toolchain.')
    for name in ('AppRun','pendraigon-phone-cam.desktop','pendraigon-phone-cam.svg'):
        shutil.copy2(ROOT/'packaging'/name,appdir/name)
    # Render a PNG icon using the bundled Qt renderer, independent of host tools.
    render="""from PyQt6.QtGui import QImage,QPainter
from PyQt6.QtSvg import QSvgRenderer
import sys
image=QImage(256,256,QImage.Format.Format_ARGB32); image.fill(0)
painter=QPainter(image); QSvgRenderer(sys.argv[1]).render(painter); painter.end()
assert image.save(sys.argv[2])
"""
    subprocess.run([str(python),'-c',render,str(appdir/'pendraigon-phone-cam.svg'),str(appdir/'pendraigon-phone-cam.png')],check=True)
    shutil.copy2(appdir/'pendraigon-phone-cam.png',appdir/'.DirIcon')
    (appdir/'AppRun').chmod(0o755)
    (target/'BUILD_MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n')
    env=dict(os.environ,QT_QPA_PLATFORM='offscreen')
    subprocess.run([str(appdir/'AppRun'),'--self-test'],env=env,check=True)
    tool=inputs['appimagetool']; tool.chmod(0o755)
    output.mkdir(parents=True,exist_ok=True)
    artifact=output/f'PendrAIgon_Phone_Cam-{VERSION}-x86_64.AppImage'
    # Extract-and-run avoids requiring FUSE on the build machine.
    subprocess.run([str(tool),'--appimage-extract-and-run','--no-appstream','--runtime-file',str(inputs['runtime']),'--comp','zstd',str(appdir),str(artifact)],
                   env=dict(os.environ,ARCH='x86_64',VERSION=VERSION),check=True)
    artifact.chmod(0o755)
    (output/(artifact.name+'.sha256')).write_text(sha(artifact)+'  '+artifact.name+'\n')
    print('Built:',artifact)
    return artifact

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--work',type=Path,default=ROOT.parent/'phone-cam-build')
    p.add_argument('--output',type=Path,default=ROOT.parent/'dist')
    a=p.parse_args(); build(a.work.resolve(),a.output.resolve())
