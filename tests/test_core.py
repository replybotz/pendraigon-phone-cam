# SPDX-License-Identifier: GPL-3.0-or-later
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from core import *

CAMERAS='''scrcpy 4.1
List of cameras:
    --camera-id=0    (back, 4080x3060, fps={15, 30, 60}, zoom-range=[0.6, 10])
        - 3840x2160
        - 1920x1080
        - 1280x720
      High speed capture (--camera-high-speed):
        - 1920x1080 (fps={120, 240})
        - 640x480
    --camera-id=front-A    (front, 3200x2400, fps={30}, zoom-range=[1, 4])
        - 1600x1200
        - 1280x720
'''
class CoreTests(unittest.TestCase):
    def test_android_usb_states(self):
        ds=parse_devices('List of devices attached\na device usb:1 model:Pixel_9\nb unauthorized usb:2\nc offline usb:3\nd no permissions (udev rules)\n192.168.1.2:5555 device model:WiFi\nemulator-5554 device\n')
        self.assertEqual([d['state'] for d in ds],['device','unauthorized','offline','no permissions'])
        self.assertEqual(ds[0]['label'],'Pixel 9')
    def test_no_arbitrary_phone_switch(self):
        ds=parse_devices('a device usb:1\nb device usb:2\n')
        self.assertIsNone(choose_device(ds))
        self.assertEqual(choose_device(ds,'b')['serial'],'b')
        self.assertIsNone(choose_device(ds,'disconnected'))
    def test_discovered_modes_exclude_high_speed(self):
        cs=parse_cameras(CAMERAS)
        self.assertEqual(len(cs),2)
        self.assertEqual(cs[0]['fps'],[15,30,60])
        self.assertEqual(cs[0]['zoom'],[.6,10])
        self.assertNotIn('640x480',cs[0]['sizes'])
        self.assertEqual(cs[1]['id'],'front-A')
    def test_missing_capability_fields_are_unknown(self):
        c=parse_cameras('--camera-id=7 (external, 800x600)\n - 800x600')[0]
        self.assertEqual(c['fps'],[]); self.assertIsNone(c['zoom'])
    def test_empty_camera_list(self): self.assertEqual(parse_cameras('List of cameras:\n (access denied)'),[])
    def test_1080_default_without_larger_modes(self):
        self.assertEqual(preferred_size(['3840x2160','1280x720','1920x1080']),'1920x1080')
        self.assertEqual(preferred_size(['640x480','1600x1200']),'1600x1200')
        self.assertEqual(preferred_size([]),'')
    def test_feature_detection_is_not_substring_match(self):
        self.assertIn('--camera-zoom',missing_options('--camera-zoom-unsupported'))
        self.assertEqual(missing_options('\n'.join(REQUIRED_OPTIONS)),[])
    def test_command_uses_id_not_brand_or_facing(self):
        s=dict(camera='front-A',size='1280x720',fps=30,zoom=.7,bitrate=8,rotation='90',mirror=True,torch=True,preview=False)
        args=arguments(s,'phone','/dev/video32')
        self.assertIn('--camera-id=front-A',args); self.assertIn('--capture-orientation=flip90',args)
        self.assertIn('--no-audio',args); self.assertIn('--v4l2-buffer=0',args)
        self.assertFalse(any(a.startswith('--camera-facing') for a in args))
        with self.assertRaises(ValueError): arguments(s,'phone','/dev/sda')
    def test_preferences_atomic_and_private(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'nested/settings.json'; save_settings(p,{'profiles':{'a:0':{'zoom':2}}})
            self.assertEqual(load_settings(p)['profiles']['a:0']['zoom'],2)
            self.assertEqual(p.stat().st_mode&0o777,0o600)
            self.assertEqual(list(p.parent.glob('.settings-*')),[])
    def test_invalid_preferences(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'settings'; p.write_text('[]'); self.assertEqual(load_settings(p),{})
            p.write_text('{broken'); self.assertEqual(load_settings(p),{})
    def test_driver_identity_not_brand_name(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); (root/'sys/video3').mkdir(parents=True); (root/'dev').mkdir(); (root/'dev/video3').touch()
            def fill(fd,cmd,buf,mutate):
                driver=b'v4l2 loopback\0'; label=b'Unbranded Camera\0'; buf[:len(driver)]=driver; buf[16:16+len(label)]=label
            with patch('core.fcntl.ioctl',side_effect=fill):
                result=loopbacks(root/'sys',root/'dev'); self.assertEqual(result[0]['label'],'Unbranded Camera')
            def physical(fd,cmd,buf,mutate): buf[:9]=b'uvcvideo\0'; buf[16:24]=b'Samsung\0'
            with patch('core.fcntl.ioctl',side_effect=physical): self.assertEqual(loopbacks(root/'sys',root/'dev'),[])

if __name__=='__main__': unittest.main()
