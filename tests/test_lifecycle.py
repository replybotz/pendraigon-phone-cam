# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercise the real Qt event loop and child-process queue with fake phone tools."""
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
    from PyQt6.QtCore import QEventLoop,QTimer,QProcess
    import controller as c
    from jobs import Jobs
except ImportError:
    c=None
from test_core import CAMERAS
from core import REQUIRED_OPTIONS

@unittest.skipIf(c is None,'PyQt6 not installed')
class LifecycleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.app=QApplication.instance() or QApplication([])
    def wait_for(self,condition,timeout=4000):
        loop=QEventLoop(); tick=QTimer(); tick.setInterval(10)
        tick.timeout.connect(lambda: loop.quit() if condition() else None)
        limit=QTimer(); limit.setSingleShot(True); limit.timeout.connect(loop.quit)
        tick.start(); limit.start(timeout); loop.exec(); tick.stop(); limit.stop()
        self.assertTrue(condition(),'Event-loop condition did not complete before timeout')
    def test_queue_recovers_after_timeout_and_missing_command(self):
        jobs=Jobs(); results=[]
        try:
            jobs.submit('/nonexistent-phone-cam-command',[],lambda c,o:results.append((c,o)),500)
            jobs.submit(sys.executable,['-c','import time; time.sleep(5)'],lambda c,o:results.append((c,o)),80)
            jobs.submit(sys.executable,['-c','print("recovered")'],lambda c,o:results.append((c,o)),1000)
            self.wait_for(lambda:len(results)==3)
            self.assertNotEqual(results[0][0],0); self.assertIn('timed out',results[1][1])
            self.assertEqual(results[2],(0,'recovered\n'))
        finally: jobs.close()
    def test_discovery_to_stream_start_and_stop(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); tools=root/'bin'; tools.mkdir()
            adb='''import sys
if sys.argv[1:]==['devices','-l']: print('phoneA device usb:1 model:Example_Phone')
else: print('35')
'''
            scrcpy='''import sys,time
if '--help' in sys.argv: print(HELP)
elif '--list-camera-sizes' in sys.argv: print(CAMERAS)
else:
 print('PHONE-CAM-LIVE: ready',flush=True)
 print('INFO: v4l2 sink started to device: /dev/video20',flush=True)
 time.sleep(20)
'''.replace('print(HELP)','print('+repr('\n'.join(REQUIRED_OPTIONS))+')').replace('print(CAMERAS)','print('+repr(CAMERAS)+')')
            for name,code in [('adb',adb),('scrcpy',scrcpy)]:
                p=tools/name; p.write_text('#!'+sys.executable+'\n'+code); p.chmod(0o755)
            nodes=[dict(path='/dev/video20',label='Generic output',writable=True)]
            with patch.dict(os.environ,{'PATH':str(tools)+os.pathsep+os.environ['PATH']}),patch.object(c,'CONFIG',root/'config/settings.json'),patch.object(c,'loopbacks',return_value=nodes):
                w=c.Controller()
                try:
                    self.wait_for(lambda:w.camera.count()==2)
                    self.assertEqual(w.size.currentText(),'1920x1080')
                    w.start()
                    self.wait_for(lambda:w.live_ready)
                    self.assertEqual(w.active_serial,'phoneA'); self.assertEqual(w.active_node,'/dev/video20')
                    self.assertTrue((root/'config/settings.json').exists())
                    w.stop(); self.wait_for(lambda:w.p.state()==QProcess.ProcessState.NotRunning)
                    self.assertFalse(w.wanted); self.assertFalse(w.live_ready)
                finally: w.close()

if __name__=='__main__': unittest.main()
