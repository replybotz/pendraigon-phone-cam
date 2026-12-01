#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
import sys
if sys.platform!='linux': sys.exit('PendrAIgon Phone Cam supports Linux desktops and Android phones.')
try:
    from controller import main, Controller
except ImportError as e:
    sys.exit('Missing GUI dependency: '+str(e)+'\nInstall Python 3 + PyQt6, or use the AppImage. See README.md.')
if '--self-test' in sys.argv:
    import json,subprocess,shutil
    from PyQt6.QtWidgets import QApplication
    from PyQt6.QtCore import QT_VERSION_STR,PYQT_VERSION_STR
    from core import missing_options
    app=QApplication([]); w=Controller(); w.close()
    backend=shutil.which('scrcpy')
    if not backend: sys.exit('self-test: scrcpy missing')
    help_text=subprocess.check_output([backend,'--help'],text=True,stderr=subprocess.STDOUT,timeout=10)
    missing=missing_options(help_text)
    if missing: sys.exit('self-test: missing options '+str(missing))
    print(json.dumps(dict(status='passed',qt=QT_VERSION_STR,pyqt=PYQT_VERSION_STR,backend=backend,hardware_tested=False)))
    sys.exit(0)
sys.exit(main())
