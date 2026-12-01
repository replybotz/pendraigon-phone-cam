#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""PendrAIgon Phone Cam — Linux/Android USB webcam controller."""
import fcntl
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
from PyQt6.QtCore import QProcess,QTimer,QProcessEnvironment
from PyQt6.QtWidgets import (QApplication,QWidget,QVBoxLayout,QFormLayout,QHBoxLayout,
    QPushButton,QLabel,QComboBox,QDoubleSpinBox,QSpinBox,QCheckBox,QPlainTextEdit,QMessageBox)
from core import (APP_ID,parse_devices,choose_device,parse_cameras,preferred_size,
                  missing_options,loopbacks,load_settings,save_settings,arguments)
from jobs import Jobs

ROOT=Path(__file__).resolve().parent
CONFIG=Path(os.environ.get('XDG_CONFIG_HOME',str(Path.home()/'.config')))/APP_ID/'settings.json'

class Controller(QWidget):
    def __init__(self):
        super().__init__(); self.setWindowTitle('PendrAIgon Phone Cam · Basic Controller 0.1.0-alpha.1')
        self.resize(680,780)
        self.saved=load_settings(CONFIG); self.profiles=self.saved.get('profiles',{})
        if not isinstance(self.profiles,dict): self.profiles={}
        self.devices=[]; self.capabilities={}; self.unsupported=set(); self.scanning=None; self.backend_ok=False
        self.wanted=False; self.restarting=False; self.reconnecting=False; self.active_serial=''; self.session=None
        self.closing=False; self.live_ready=False; self.bridge_ready=False; self.stream_ready=False
        self.failures=0; self.tail=''; self.active_node=''
        self.live_dir=tempfile.TemporaryDirectory(prefix=APP_ID+'-')
        self.fifo=Path(self.live_dir.name)/'commands'; os.mkfifo(self.fifo,0o600)
        self.setup_process=QProcess(self)
        self.setup_process.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        self.setup_process.readyReadStandardOutput.connect(lambda:self.log.appendPlainText(bytes(self.setup_process.readAllStandardOutput()).decode(errors='replace')))
        self.setup_process.finished.connect(self.setup_finished)
        self.setup_process.errorOccurred.connect(lambda _:self.status.setText('Setup helper could not start. Open Setup help for manual instructions.'))
        self.jobs=Jobs(self)
        self.p=QProcess(self); self.p.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        self.p.readyReadStandardOutput.connect(self.output); self.p.finished.connect(self.finished)
        self.p.errorOccurred.connect(self.process_error)
        self.kill_timer=QTimer(self); self.kill_timer.setSingleShot(True); self.kill_timer.timeout.connect(self.kill_stopping)
        layout=QVBoxLayout(self)
        self.status=QLabel('Checking setup…'); self.status.setWordWrap(True); layout.addWidget(self.status)
        form=QFormLayout(); layout.addLayout(form)
        self.phone=QComboBox(); self.phone.addItem('Automatic — one USB phone','')
        if self.saved.get('phone'):
            self.phone.addItem(self.saved['phone']+' (disconnected)',self.saved['phone']); self.phone.setCurrentIndex(1)
        self.camera=QComboBox(); self.size=QComboBox(); self.fps=QComboBox(); self.node=QComboBox()
        self.zoom=QDoubleSpinBox(); self.zoom.setDecimals(2); self.zoom.setRange(1,1); self.zoom.setValue(1); self.zoom.setSingleStep(.1); self.zoom.setSuffix(' ×')
        self.bitrate=QSpinBox(); self.bitrate.setRange(2,40); self.bitrate.setValue(8); self.bitrate.setSuffix(' Mbps')
        self.rotation=QComboBox(); self.rotation.addItems(['0','90','180','270'])
        self.mirror=QCheckBox('Mirror outgoing video')
        self.torch=QCheckBox('Camera light — where supported')
        self.preview=QCheckBox('Show separate preview'); self.preview.setChecked(True)
        for label,widget in [('Android phone',self.phone),('Camera',self.camera),('Resolution',self.size),('FPS',self.fps),('Starting zoom',self.zoom),('Bitrate',self.bitrate),('Rotation',self.rotation),('Mirror',self.mirror),('Torch (live)',self.torch),('Preview',self.preview),('Virtual webcam',self.node)]:
            form.addRow(label,widget)
        self.mode_note=QLabel('Connect a phone to discover its camera modes.'); self.mode_note.setWordWrap(True); layout.addWidget(self.mode_note)
        row=QHBoxLayout(); layout.addLayout(row)
        for label,action in [('Start',self.start),('Apply & Restart',self.apply),('Stop',self.stop),('Refresh',self.refresh)]:
            b=QPushButton(label); b.clicked.connect(action); row.addWidget(b)
        row=QHBoxLayout(); layout.addLayout(row)
        self.zoom_out=QPushButton('Zoom − (hold)'); self.zoom_in=QPushButton('Zoom + (hold)')
        for b,command in [(self.zoom_out,'-'),(self.zoom_in,'+')]:
            b.setAutoRepeat(True); b.setAutoRepeatDelay(350); b.setAutoRepeatInterval(120)
            b.clicked.connect(lambda _,c=command:self.send_live(c)); b.setEnabled(False); row.addWidget(b)
        self.live_status=QLabel('Live controls: stopped'); layout.addWidget(self.live_status)
        row=QHBoxLayout(); layout.addLayout(row)
        for label,action in [('Setup help',self.setup_help),('Set up webcam (admin)',self.setup_webcam),('Copy diagnostics',self.copy_diagnostics),('About',self.about)]:
            b=QPushButton(label); b.clicked.connect(action); row.addWidget(b)
        note=QLabel('Choose your microphone separately in Meet/OBS. Only zoom buttons and torch apply live. Other settings require Apply & Restart.')
        note.setWordWrap(True); layout.addWidget(note)
        self.log=QPlainTextEdit(); self.log.setReadOnly(True); self.log.setMaximumBlockCount(1000); layout.addWidget(self.log)
        self.phone.currentIndexChanged.connect(self.phone_changed)
        self.camera.currentIndexChanged.connect(self.modes_changed)
        self.torch.toggled.connect(self.torch_changed)
        self.timer=QTimer(self); self.timer.setInterval(2500); self.timer.timeout.connect(self.refresh)
        self.timer.start(); QTimer.singleShot(0,self.preflight)

    def preflight(self):
        missing=[name for name in ('adb','scrcpy') if not shutil.which(name)]
        if missing:
            self.status.setText('Missing '+', '.join(missing)+'. Open Setup help.'); return
        self.jobs.submit('scrcpy',['--help'],self.backend_checked,10000)

    def backend_checked(self,code,out):
        missing=missing_options(out)
        self.log.appendPlainText(out.splitlines()[0] if out else 'scrcpy did not respond.')
        if code or missing:
            self.status.setText('scrcpy is incompatible or too old. Use scrcpy 4.1 with camera controls. Open Setup help.')
            self.log.appendPlainText('Required options missing: '+', '.join(missing)); return
        self.backend_ok=True; self.status.setText('Ready — connect and unlock your Android phone.'); self.refresh()

    def refresh_nodes(self):
        previous=self.node.currentData() or self.saved.get('node','')
        self.node.blockSignals(True); self.node.clear()
        for n in loopbacks():
            self.node.addItem(n['label']+' — '+n['path']+(' (no write permission)' if not n['writable'] else ''),n['path'])
        idx=self.node.findData(previous)
        if idx>=0: self.node.setCurrentIndex(idx)
        self.node.blockSignals(False)

    def refresh(self):
        if self.closing or not self.backend_ok or self.jobs.busy: return
        self.refresh_nodes()
        self.jobs.submit('adb',['devices','-l'],self.devices_checked,7000)

    def devices_checked(self,code,out):
        if self.closing: return
        if code:
            self.failures+=1
            if self.p.state()==QProcess.ProcessState.NotRunning:
                self.status.setText('ADB is not responding. Check Setup help and diagnostics.')
            if self.failures==1: self.log.appendPlainText(out)
            return
        self.failures=0; self.devices=parse_devices(out)
        selected=self.phone.currentData()
        self.phone.blockSignals(True); self.phone.clear(); self.phone.addItem('Automatic — one USB phone','')
        for d in self.devices: self.phone.addItem(d['label']+' — '+d['serial']+' ('+d['state']+')',d['serial'])
        if selected and self.phone.findData(selected)<0: self.phone.addItem(selected+' (disconnected)',selected)
        self.phone.setCurrentIndex(max(0,self.phone.findData(selected))); self.phone.blockSignals(False)
        if self.p.state()!=QProcess.ProcessState.NotRunning: return
        preferred=self.active_serial if self.wanted and self.active_serial else self.phone.currentData()
        d=choose_device(self.devices,preferred)
        if not d or d['state']!='device':
            states={x['state'] for x in self.devices}
            if d and d['state']=='unauthorized' or 'unauthorized' in states:
                self.status.setText('Unlock the phone and accept “Allow USB debugging”.')
            elif 'no permissions' in states:
                self.status.setText('USB access denied. Install Android USB/udev rules, reconnect, then refresh. See Setup help.')
            elif 'offline' in states:
                self.status.setText('Phone is offline. Reconnect its USB cable and unlock it.')
            elif len([x for x in self.devices if x['state']=='device'])>1 and not preferred:
                self.status.setText('Multiple USB phones found. Select one from Android phone.')
            else: self.status.setText('Waiting for selected USB phone — check cable and USB debugging.')
            return
        serial=d['serial']
        if self.wanted and not self.active_serial: self.active_serial=serial
        if serial in self.unsupported:
            self.status.setText('This phone requires Android 12+; select a supported phone.'); return
        if serial not in self.capabilities: self.scan(serial); return
        if self.camera.property('serial')!=serial: self.populate_cameras(serial)
        if self.wanted: self.launch()
        else: self.status.setText('Phone ready. Choose camera settings, then Start.')

    def phone_changed(self):
        if self.p.state()!=QProcess.ProcessState.NotRunning:
            self.status.setText('Phone selection changed — Apply & Restart to switch.'); return
        if self.wanted: self.active_serial=''
        self.camera.clear(); self.camera.setProperty('serial',None); self.refresh()

    def scan(self,serial):
        if self.scanning==serial: return
        self.scanning=serial; self.status.setText('Discovering Android version and cameras…')
        def sdk_done(code,out):
            if self.closing: return
            try: sdk=int(out.strip())
            except ValueError: sdk=0
            if code or sdk<31:
                self.scanning=None; self.wanted=False
                if sdk and sdk<31: self.unsupported.add(serial)
                self.status.setText('Android 12 or newer is required.' if sdk else 'Could not read Android version. Unlock the phone and retry.')
                self.log.appendPlainText(out); return
            self.jobs.submit('scrcpy',['--serial='+serial,'--list-camera-sizes'],lambda c,o:self.cameras_checked(serial,c,o),25000)
        self.jobs.submit('adb',['-s',serial,'shell','getprop','ro.build.version.sdk'],sdk_done,7000)

    def cameras_checked(self,serial,code,out):
        self.scanning=None; self.log.appendPlainText(out)
        if self.closing: return
        cameras=parse_cameras(out)
        if code or not cameras:
            self.wanted=False; self.status.setText('Could not discover cameras. Close other phone camera apps and press Refresh.'); return
        self.capabilities[serial]=cameras
        preferred=self.active_serial if self.wanted and self.active_serial else self.phone.currentData()
        selected=choose_device(self.devices,preferred)
        if selected and selected['serial']==serial: self.populate_cameras(serial)
        self.refresh()

    def populate_cameras(self,serial):
        self.camera.blockSignals(True); self.camera.clear()
        for c in self.capabilities.get(serial,[]):
            self.camera.addItem(c['facing'].title()+' · camera '+c['id'],c['id'])
        by_phone=self.saved.get('camera_by_phone',{})
        target=by_phone.get(serial,'') if isinstance(by_phone,dict) else ''
        if '--rear' in sys.argv:
            target=next((c['id'] for c in self.capabilities[serial] if c['facing']=='back'),target)
        idx=self.camera.findData(target)
        if idx>=0: self.camera.setCurrentIndex(idx)
        self.camera.setProperty('serial',serial); self.camera.blockSignals(False); self.modes_changed()

    def modes_changed(self):
        serial=self.camera.property('serial'); camera=self.camera.currentData()
        mode=next((c for c in self.capabilities.get(serial,[]) if c['id']==camera),None)
        if not mode:
            self.size.clear(); self.fps.clear(); return
        s=self.profiles.get(serial+':'+camera,{})
        self.size.clear(); self.size.addItems(mode['sizes'])
        preferred=s.get('size',preferred_size(mode['sizes']))
        if preferred in mode['sizes']: self.size.setCurrentText(preferred)
        self.fps.clear(); rates=mode['fps'] or [30]; self.fps.addItems([str(x) for x in rates])
        self.fps.setCurrentText(str(s.get('fps',30) if s.get('fps',30) in rates else (30 if 30 in rates else rates[0])))
        lo,hi=mode['zoom'] or [1,1]
        self.zoom.setRange(lo,hi); self.zoom.setValue(s.get('zoom',max(lo,min(1,hi))))
        self.bitrate.setValue(s.get('bitrate',8)); self.rotation.setCurrentText(str(s.get('rotation','0')))
        self.mirror.setChecked(bool(s.get('mirror',False))); self.preview.setChecked(bool(s.get('preview',True)))
        self.torch.blockSignals(True)
        self.torch.setChecked(self.session['torch'] if self.p.state()==QProcess.ProcessState.Running and self.session else bool(s.get('torch',False)))
        self.torch.blockSignals(False)
        self.mode_note.setText('Declared normal-capture modes; some phones misreport support. High-speed-only modes excluded. Zoom '+str(lo)+'–'+str(hi)+'×.'+(' Zoom range not reported; starting zoom stays at 1×.' if not mode['zoom'] else ''))

    def settings(self):
        return dict(camera=self.camera.currentData(),size=self.size.currentText(),fps=int(self.fps.currentText() or 30),zoom=self.zoom.value(),bitrate=self.bitrate.value(),rotation=self.rotation.currentText(),mirror=self.mirror.isChecked(),torch=self.torch.isChecked(),preview=self.preview.isChecked())

    def persist(self):
        serial=self.camera.property('serial'); camera=self.camera.currentData()
        if serial and camera: self.profiles[serial+':'+camera]=self.settings()
        by_phone=self.saved.get('camera_by_phone',{})
        if not isinstance(by_phone,dict): by_phone={}
        if serial: by_phone[serial]=camera
        self.saved=dict(phone=self.phone.currentData(),node=self.node.currentData(),profiles=self.profiles,camera_by_phone=by_phone)
        try: save_settings(CONFIG,self.saved)
        except OSError as e: self.log.appendPlainText('Could not save settings: '+str(e))

    def start(self):
        if self.p.state()!=QProcess.ProcessState.NotRunning: return
        if not self.backend_ok: self.preflight(); return
        self.wanted=True; self.reconnecting=False; self.active_serial=self.phone.currentData() or ''; self.refresh()

    def launch(self):
        if self.scanning or self.p.state()!=QProcess.ProcessState.NotRunning: return
        resume=self.reconnecting and self.session is not None
        if not resume and (not self.camera.currentData() or not self.size.currentText()):
            self.status.setText('No normal camera mode was reported. Try another camera.'); return
        node=self.active_node if resume else self.node.currentData()
        available={n['path']:n for n in loopbacks()}
        if node not in available:
            self.status.setText('Virtual webcam missing. Open Setup help for one-time driver setup.'); return
        if not available[node]['writable']:
            self.wanted=False; self.status.setText('No permission to write virtual webcam. Open Setup help.'); return
        if not resume:
            self.persist(); self.session=self.settings(); self.active_node=node
        self.reconnecting=False
        self.tail=''; self.bridge_ready=False; self.stream_ready=False; self.set_live(False)
        env=QProcessEnvironment.systemEnvironment(); bridge=ROOT/'live_bridge.so'
        if bridge.exists():
            old=env.value('LD_PRELOAD'); env.insert('LD_PRELOAD',str(bridge)+(':'+old if old else ''))
            env.insert('PHONE_CAM_FIFO',str(self.fifo))
        else: self.log.appendPlainText('Live bridge missing. Run install.sh to compile for this computer.')
        self.p.setProcessEnvironment(env); self.status.setText('Starting camera…')
        self.p.start('scrcpy',arguments(self.session,self.active_serial,node))

    def apply(self):
        self.persist()
        if self.p.state()!=QProcess.ProcessState.NotRunning:
            self.restarting=True; self.wanted=False; self.set_live(False)
            self.p.terminate(); self.kill_timer.start(3000)
        else: self.start()

    def stop(self):
        self.restarting=False; self.reconnecting=False; self.wanted=False; self.active_serial=''; self.set_live(False)
        if self.p.state()!=QProcess.ProcessState.NotRunning:
            self.p.terminate(); self.kill_timer.start(3000)
        self.status.setText('Stopped.')

    def kill_stopping(self):
        if self.p.state()!=QProcess.ProcessState.NotRunning: self.p.kill()

    def process_error(self,error):
        if error==QProcess.ProcessError.FailedToStart:
            self.wanted=False; self.set_live(False); self.status.setText('scrcpy could not start. See diagnostics.'); self.log.appendPlainText(self.p.errorString())

    def output(self):
        text=bytes(self.p.readAllStandardOutput()).decode(errors='replace')
        self.log.appendPlainText(text.rstrip()); self.tail=(self.tail+text)[-16000:]
        self.bridge_ready=self.bridge_ready or 'PHONE-CAM-LIVE: ready' in self.tail
        if 'v4l2 sink started' in self.tail.lower() or 'Texture:' in self.tail:
            self.stream_ready=True
            self.status.setText('Streaming to '+self.active_node+' — select that webcam in Meet/OBS.')
        self.set_live(self.bridge_ready and self.stream_ready)
        zoom=re.findall(r'Set camera zoom:\s*([\d.]+)',self.tail)
        if zoom: self.live_status.setText('Live zoom: '+zoom[-1]+'× (reported by phone)')
        if 'PHONE-CAM-LIVE: event rejected' in text: self.live_status.setText('Live command rejected — see diagnostics.')

    def set_live(self,ready):
        changed=ready!=self.live_ready; self.live_ready=ready
        self.zoom_out.setEnabled(ready); self.zoom_in.setEnabled(ready)
        if changed or not ready: self.live_status.setText('Live controls ready' if ready else 'Live controls: stopped / connecting')

    def send_live(self,command):
        if command not in ('+','-','T','t') or not self.live_ready or self.p.state()!=QProcess.ProcessState.Running: return False
        fd=None
        try:
            fd=os.open(self.fifo,os.O_WRONLY|os.O_NONBLOCK)
            if os.write(fd,command.encode())!=1: raise OSError('Incomplete command')
        except OSError as e:
            self.live_status.setText('Live command failed: '+str(e)); return False
        finally:
            if fd is not None: os.close(fd)
        return True

    def torch_changed(self,on):
        if self.p.state()==QProcess.ProcessState.Running:
            old=self.session['torch']
            if not self.send_live('T' if on else 't'):
                self.torch.blockSignals(True); self.torch.setChecked(old); self.torch.blockSignals(False); return
            self.session['torch']=on
            # Save the active camera's torch, not any unapplied camera selection.
            key=self.active_serial+':'+self.session['camera']
            self.profiles.setdefault(key,dict(self.session))['torch']=on
            self.saved['profiles']=self.profiles
            try: save_settings(CONFIG,self.saved)
            except OSError: pass

    def finished(self,code,status):
        self.kill_timer.stop(); self.set_live(False)
        if self.closing: return
        if self.restarting:
            self.restarting=False; self.start(); return
        if self.wanted and code==2:
            self.reconnecting=True
            self.status.setText('Disconnected — waiting for the same phone to reconnect.'); return
        if self.wanted:
            self.wanted=False
            self.status.setText('Camera closed.' if code==0 else 'Capture failed. See diagnostics. Try a smaller declared mode, 30 FPS, zoom 1× and torch off.')

    def setup_webcam(self):
        if self.p.state()!=QProcess.ProcessState.NotRunning:
            self.status.setText('Stop capture before setting up a virtual webcam.'); return
        if self.setup_process.state()!=QProcess.ProcessState.NotRunning: return
        if not shutil.which('pkexec'):
            self.status.setText('Administrator helper unavailable. Open Setup help for the sudo command.'); return
        self.status.setText('Approve the operating-system prompt to load/create a virtual webcam. No packages are installed.')
        helper=Path(self.live_dir.name)/'setup-system.sh'
        shutil.copyfile(ROOT/'setup-system.sh',helper); helper.chmod(0o700)
        self.setup_process.start('pkexec',['/bin/sh',str(helper)])

    def setup_finished(self,code,status):
        self.status.setText('Virtual webcam setup finished. Press Refresh.' if code==0 else 'Setup did not complete. Check the log and Setup help; no retry will run automatically.')
        if code==0: self.refresh()

    def setup_help(self):
        text=('One-time Linux setup:\n\n'
              '1. Install Python 3 + PyQt6, ADB, scrcpy 4.1, a C compiler, v4l2 utilities and v4l2loopback for your running kernel.\n'
              '2. Run: sudo sh setup-system.sh\n   from the extracted release folder. This loads/creates a virtual webcam; it does not replace other cameras. Run again after reboot if needed.\n'
              '3. Enable Developer options → USB debugging on Android 12+, reconnect a data USB cable, unlock and approve the computer.\n'
              '4. Press Refresh, select phone and camera, then Start.\n\n'
              'For USB permissions install your distro’s Android udev rules. For webcam permissions check the video group and sign out/in after membership changes.\n'
              'Secure Boot may require signing/enrolling the DKMS module; this app does not disable Secure Boot.\n\n'
              'See README.md for package commands, AppImage limits and troubleshooting.')
        QMessageBox.information(self,'Phone Cam setup',text)

    def copy_diagnostics(self):
        # Do not include phone serials, config contents, or the host environment by default.
        text=self.log.toPlainText()
        for d in self.devices: text=text.replace(d['serial'],'[phone]')
        if self.active_serial: text=text.replace(self.active_serial,'[phone]')
        text=text.replace(str(Path.home()),'~').replace(str(self.fifo),'[private control pipe]')
        QApplication.clipboard().setText('PendrAIgon Phone Cam 0.1.0-alpha.1\n'+text)
        self.status.setText('Diagnostics copied; review before sharing.')

    def about(self):
        QMessageBox.information(self,'About','PendrAIgon Phone Cam 0.1.0-alpha.1\nBasic Linux/Android USB webcam controller\nCopyright © 2026 Wolf Bishop\nGPL-3.0-or-later; no warranty.\nPowered by scrcpy, ADB, PyQt6/Qt, SDL and v4l2loopback.\nIndependent project; not affiliated with those projects or Samsung.')

    def closeEvent(self,event):
        self.closing=True; self.timer.stop(); self.stop(); self.jobs.close()
        if self.setup_process.state()!=QProcess.ProcessState.NotRunning:
            self.setup_process.terminate(); self.setup_process.waitForFinished(1000)
        if self.p.state()!=QProcess.ProcessState.NotRunning:
            if not self.p.waitForFinished(1500): self.p.kill(); self.p.waitForFinished(1000)
        self.live_dir.cleanup(); event.accept()

def main():
    app=QApplication(sys.argv)
    # Retain the old lock as well so upgrading cannot run two producers on one webcam.
    runtime=Path(os.environ.get('XDG_RUNTIME_DIR',tempfile.gettempdir()))
    locks=[]
    for name in ('pendraigon-phone-cam.lock','samsung-webcam.lock'):
        path=runtime/(name if runtime!=Path(tempfile.gettempdir()) else str(os.getuid())+'-'+name)
        fd=os.open(path,os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600)
        f=os.fdopen(fd,'a'); locks.append(f)
        try: fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:
            QMessageBox.information(None,'Phone Cam','A camera controller is already running. Close it first.'); return 1
    w=Controller(); w.show(); return app.exec()

if __name__=='__main__': sys.exit(main())
