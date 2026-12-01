# SPDX-License-Identifier: GPL-3.0-or-later
"""Discovery/parsing and command construction; no GUI or phone required to test."""
import fcntl
import json
import os
from pathlib import Path
import re
import tempfile

APP_ID = 'pendraigon-phone-cam'
REQUIRED_OPTIONS = ('--video-source', '--camera-id', '--camera-size', '--camera-fps',
                    '--camera-zoom', '--camera-torch', '--capture-orientation', '--v4l2-sink')

def parse_devices(output):
    devices = []
    for line in output.splitlines():
        m = re.match(r'^(\S+)\s+(device|unauthorized|offline|no permissions)\b(.*)', line)
        if not m: continue
        serial, state, rest = m.groups()
        # ADB USB transport marker is authoritative; exclude Wi-Fi/emulators.
        if serial.startswith('emulator-') or (':' in serial and 'usb:' not in rest): continue
        model = re.search(r'\bmodel:(\S+)', rest)
        devices.append(dict(serial=serial, state=state,
                            label=model.group(1).replace('_', ' ') if model else serial))
    return devices

def choose_device(devices, preferred=''):
    if preferred:
        return next((d for d in devices if d['serial']==preferred), None)
    ready = [d for d in devices if d['state']=='device']
    return ready[0] if len(ready)==1 else None

def parse_cameras(output):
    """Parse upstream scrcpy LogUtils camera list; omit high-speed-only modes."""
    result = []; current = None; high_speed = False
    for line in output.splitlines():
        m = re.search(r'--camera-id=(\S+)\s+\(([^,()]+),\s*(\d+x\d+)(.*?)\)', line)
        if m:
            camera_id, facing, sensor, rest = m.groups()
            fps = re.search(r'fps=\{([^}]+)\}', rest)
            zoom = re.search(r'zoom-range=\[([\d.]+),\s*([\d.]+)\]', rest)
            current = dict(id=camera_id, facing=facing.strip(), sensor=sensor, sizes=[],
                           fps=sorted({int(n) for n in re.findall(r'\d+', fps.group(1))}) if fps else [],
                           zoom=[float(zoom.group(1)),float(zoom.group(2))] if zoom else None)
            result.append(current); high_speed = False
        elif current:
            if 'High speed capture' in line: high_speed = True
            size = re.match(r'^\s*-\s+(\d+x\d+)\s*$', line)
            if size and not high_speed and size.group(1) not in current['sizes']:
                current['sizes'].append(size.group(1))
    return result

def preferred_size(sizes):
    if '1920x1080' in sizes: return '1920x1080'
    if '1280x720' in sizes: return '1280x720'
    smaller = [s for s in sizes if max(map(int,s.split('x'))) <= 1920]
    return max(smaller or sizes, key=lambda s: int(s.split('x')[0])*int(s.split('x')[1]), default='')

def missing_options(help_text):
    return [opt for opt in REQUIRED_OPTIONS if not re.search(re.escape(opt)+r'(?:[=\s]|$)',help_text)]

def loopbacks(sys_root=Path('/sys/class/video4linux'), dev_root=Path('/dev')):
    """Trust QUERYCAP driver identity, never a label that resembles a webcam."""
    found=[]
    for entry in sorted(sys_root.glob('video*')):
        path=dev_root/entry.name
        fd=None
        try:
            fd=os.open(path,os.O_RDONLY|os.O_NONBLOCK)
            buf=bytearray(104) # struct v4l2_capability; VIDIOC_QUERYCAP
            fcntl.ioctl(fd,0x80685600,buf,True)
            driver=bytes(buf[:16]).split(b'\0')[0].decode(errors='replace')
            if driver!='v4l2 loopback': continue
            label=bytes(buf[16:48]).split(b'\0')[0].decode(errors='replace')
            found.append(dict(path=str(path), label=label,
                              writable=os.access(path,os.R_OK|os.W_OK)))
        except OSError: pass
        finally:
            if fd is not None: os.close(fd)
    return found

def load_settings(path):
    try:
        result=json.loads(Path(path).read_text())
        return result if isinstance(result,dict) else {}
    except (OSError,ValueError): return {}

def save_settings(path, settings):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    fd,temp=tempfile.mkstemp(prefix='.settings-',dir=path.parent)
    try:
        with os.fdopen(fd,'w') as f:
            json.dump(settings,f,indent=2); f.write('\n')
        os.replace(temp,path)
    finally:
        if os.path.exists(temp): os.unlink(temp)

def arguments(s,serial,node):
    if not serial or not re.fullmatch(r'/dev/video\d+',node): raise ValueError('Invalid phone or webcam selection')
    if not re.fullmatch(r'\d+x\d+',s['size']): raise ValueError('Invalid camera size')
    rotation=str(s['rotation'])
    if rotation not in ('0','90','180','270'): raise ValueError('Invalid rotation')
    args=['--serial='+serial,'--video-source=camera','--camera-id='+s['camera'],
          '--camera-size='+s['size'],'--camera-fps='+str(int(s['fps'])),
          '--video-codec=h264','--video-bit-rate='+str(int(s['bitrate']))+'M',
          '--camera-zoom='+str(float(s['zoom'])),
          '--capture-orientation='+('flip' if s['mirror'] else '')+rotation,
          '--no-audio','--shortcut-mod=lalt','--no-clipboard-autosync',
          '--v4l2-buffer=0','--v4l2-sink='+node,
          '--window-title=PendrAIgon Phone Cam Preview','--window-width=800']
    if s['torch']: args.append('--camera-torch')
    if not s['preview']: args.append('--no-video-playback')
    return args
