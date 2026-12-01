# SPDX-License-Identifier: GPL-3.0-or-later
from pathlib import Path
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from install import install,desktop_quote

class InstallTests(unittest.TestCase):
    def test_stage_compile_and_backup_in_isolated_prefix(self):
        with tempfile.TemporaryDirectory(prefix='phone-cam-test-') as d:
            dest=install(Path(d),check_dependencies=False)
            self.assertTrue((dest/'live_bridge.so').exists()); self.assertTrue((dest/'LICENSE').exists())
            self.assertTrue((Path(d)/'applications/pendraigon-phone-cam.desktop').exists())
            (dest/'old-marker').touch(); install(Path(d),check_dependencies=False)
            backups=list(Path(d).glob('pendraigon-phone-cam.backup-*'))
            self.assertEqual(len(backups),1); self.assertTrue((backups[0]/'old-marker').exists())
    def test_desktop_exec_escaping(self):
        quoted=desktop_quote('/tmp/a %name/$test/"file')
        self.assertIn('%%name',quoted); self.assertIn('\\$',quoted); self.assertIn('\\"',quoted)

if __name__=='__main__': unittest.main()
