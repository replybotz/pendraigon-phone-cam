# SPDX-License-Identifier: GPL-3.0-or-later
import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
try:
    from PyQt6.QtWidgets import QApplication
    from PyQt6.QtCore import QProcess
    import controller as c
except ImportError:
    c=None
from test_core import CAMERAS

@unittest.skipIf(c is None,'PyQt6 not installed')
class GuiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.app=QApplication.instance() or QApplication([])
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.config=patch.object(c,'CONFIG',Path(self.temp.name)/'settings.json'); self.config.start()
        self.w=c.Controller(); self.w.timer.stop(); self.w.jobs.close()
    def tearDown(self):
        self.w.close(); self.config.stop(); self.temp.cleanup()
    def populate(self):
        self.w.capabilities['phone']=c.parse_cameras(CAMERAS); self.w.populate_cameras('phone')
    def test_dynamic_camera_size_fps_and_zoom(self):
        self.populate(); w=self.w
        self.assertEqual(w.size.currentText(),'1920x1080'); self.assertEqual(w.fps.currentText(),'30')
        self.assertEqual(w.zoom.minimum(),.6); self.assertEqual(w.zoom.maximum(),10)
        w.camera.setCurrentIndex(1)
        self.assertEqual(w.size.currentText(),'1280x720'); self.assertEqual(w.fps.count(),1)
    def test_live_commands_do_not_restart(self):
        self.populate(); w=self.w
        class Running:
            def state(self): return QProcess.ProcessState.Running
            def start(self,*args): raise AssertionError('Live command restarted stream')
            def terminate(self): raise AssertionError('Live command terminated stream')
        original=w.p; w.p=Running(); w.session=w.settings(); w.active_serial='phone'
        fd=os.open(w.fifo,os.O_RDWR|os.O_NONBLOCK)
        try:
            w.set_live(True); w.zoom_in.click(); w.zoom_out.click(); w.torch.setChecked(True); w.torch.setChecked(False)
            self.assertEqual(os.read(fd,4),b'+-Tt')
            self.assertTrue(w.zoom_in.autoRepeat()); w.set_live(False); self.assertFalse(w.zoom_in.isEnabled())
        finally: os.close(fd); w.p=original
    def test_restart_stops_kill_timer_before_new_stream(self):
        w=self.w; called=[]; w.restarting=True; w.start=lambda:called.append('started'); w.kill_timer.start(3000)
        w.finished(0,None)
        self.assertEqual(called,['started']); self.assertFalse(w.kill_timer.isActive())
    def test_disconnect_preserves_selected_serial(self):
        w=self.w; w.wanted=True; w.active_serial='original'; w.finished(2,None)
        self.assertTrue(w.wanted); self.assertEqual(w.active_serial,'original')
        w.devices_checked(0,'other device usb:1 model:Other\n')
        self.assertEqual(w.active_serial,'original'); self.assertFalse(w.capabilities)
    def test_auto_selection_can_be_restored(self):
        w=self.w; w.saved={'phone':'old'}; w.phone.setCurrentIndex(0)
        w.devices_checked(0,'new unauthorized usb:1\n')
        self.assertEqual(w.phone.currentData(),'')
    def test_missing_webcam_waits_without_starting(self):
        self.populate(); w=self.w; w.active_serial='phone'; w.wanted=True
        with patch.object(c,'loopbacks',return_value=[]): w.launch()
        self.assertIn('Virtual webcam missing',w.status.text()); self.assertTrue(w.wanted)
    def test_stale_camera_discovery_does_not_switch_phone(self):
        w=self.w; w.devices=c.parse_devices('other device usb:1\n'); w.phone.addItem('Other','other'); w.phone.setCurrentIndex(1)
        w.cameras_checked('previous',0,CAMERAS)
        self.assertIn('previous',w.capabilities); self.assertNotEqual(w.camera.property('serial'),'previous')
    def test_reconnect_preserves_active_settings_not_unapplied_edits(self):
        self.populate(); w=self.w; w.active_serial='phone'; w.active_node='/dev/video20'
        w.session=w.settings(); original_size=w.session['size']; w.reconnecting=True
        w.size.setCurrentText('3840x2160'); w.node.addItem('Different output','/dev/video21')
        class Idle:
            launched=None
            def state(self): return QProcess.ProcessState.NotRunning
            def setProcessEnvironment(self,env): pass
            def start(self,program,args): self.launched=args
        p=w.p; fake=Idle(); w.p=fake
        try:
            with patch.object(c,'loopbacks',return_value=[dict(path='/dev/video20',label='original',writable=True)]): w.launch()
            self.assertIn('--camera-size='+original_size,fake.launched)
            self.assertIn('--v4l2-sink=/dev/video20',fake.launched)
        finally: w.p=p

    def test_copy_diagnostics_redacts_serial_and_home(self):
        w=self.w; w.devices=c.parse_devices('private123 device usb:1\n'); w.log.appendPlainText('private123 '+str(Path.home())+'/file')
        w.copy_diagnostics(); text=QApplication.clipboard().text()
        self.assertNotIn('private123',text); self.assertIn('[phone]',text); self.assertNotIn(str(Path.home()),text)

if __name__=='__main__': unittest.main()
