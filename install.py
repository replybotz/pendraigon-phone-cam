#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Per-user source install. Build bridge for the host CPU; never use sudo."""
import argparse
from datetime import datetime,timezone
import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

APP_ID='pendraigon-phone-cam'
FILES=('controller.py','core.py','jobs.py','launcher.py','live_bridge.c','README.md',
       'CHEAT_SHEET.md','LICENSE','THIRD_PARTY_NOTICES.md','setup-system.sh','ROADMAP.md')

def desktop_quote(path):
    # Desktop Entry Exec quoting differs from shell quoting. Escape reserved % field codes.
    return '"'+str(path).replace('\\','\\\\').replace('"','\\"').replace('`','\\`').replace('$','\\$').replace('%','%%')+'"'

def install(prefix=None,check_dependencies=True):
    root=Path(__file__).resolve().parent
    if check_dependencies:
        if os.geteuid()==0: raise RuntimeError('Install as your regular desktop user, without sudo.')
        if importlib.util.find_spec('PyQt6') is None: raise RuntimeError('Install PyQt6 first. See README.md.')
        for name in ('adb','scrcpy'):
            if not shutil.which(name): raise RuntimeError('Missing '+name+'. See README.md.')
    cc=shutil.which('cc') or shutil.which('gcc')
    if not cc: raise RuntimeError('A C compiler is required for manual installation. Install gcc or clang.')
    data=Path(prefix) if prefix else Path(os.environ.get('XDG_DATA_HOME',str(Path.home()/'.local/share')))
    data.mkdir(parents=True,exist_ok=True)
    dest=data/APP_ID
    with tempfile.TemporaryDirectory(prefix='.'+APP_ID+'-',dir=data) as temp:
        stage=Path(temp)/APP_ID; stage.mkdir()
        for name in FILES: shutil.copy2(root/name,stage/name)
        shutil.copytree(root/'licenses',stage/'licenses')
        subprocess.run([cc,'-shared','-fPIC','-O2','-Wall','-Wextra','-Werror',
                        '-o',str(stage/'live_bridge.so'),str(stage/'live_bridge.c'),'-ldl','-pthread'],check=True)
        backup=None
        if dest.exists():
            backup=dest.with_name(APP_ID+'.backup-'+datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S-%f'))
            dest.rename(backup)
        try: stage.rename(dest)
        except OSError:
            if backup: backup.rename(dest)
            raise
    apps=data/'applications'; apps.mkdir(exist_ok=True)
    exe=desktop_quote(sys.executable)+' '+desktop_quote(dest/'launcher.py')
    text='[Desktop Entry]\nType=Application\nName=PendrAIgon Phone Cam\nComment=Android USB webcam and live camera controls\nExec='+exe+'\nIcon=camera-web\nTerminal=false\nCategories=AudioVideo;Video;\n'
    entry=apps/(APP_ID+'.desktop'); entry.write_text(text)
    print('Installed:',dest)
    print('Open PendrAIgon Phone Cam from the application menu.')
    return dest

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--prefix',type=Path,help='custom per-user data directory')
    args=p.parse_args()
    try: install(args.prefix)
    except (OSError,RuntimeError,subprocess.CalledProcessError) as e: sys.exit(str(e))
