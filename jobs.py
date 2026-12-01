# SPDX-License-Identifier: GPL-3.0-or-later
"""One bounded, asynchronous discovery command at a time."""
from collections import deque
from PyQt6.QtCore import QObject, QProcess, QTimer

class Jobs(QObject):
    def __init__(self,parent=None):
        super().__init__(parent)
        self.queue=deque(); self.current=None; self.timed_out=False; self.closed=False
        self.p=QProcess(self); self.p.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        self.p.finished.connect(self.finished); self.p.errorOccurred.connect(self.error)
        self.deadline=QTimer(self); self.deadline.setSingleShot(True); self.deadline.timeout.connect(self.timeout)

    @property
    def busy(self): return bool(self.current or self.queue)

    def submit(self,program,args,callback,timeout=15000):
        if self.closed: return
        self.queue.append((program,args,callback,timeout)); self.next()

    def next(self):
        if self.closed or self.current or not self.queue: return
        self.current=self.queue.popleft(); self.timed_out=False
        program,args,_,timeout=self.current
        self.deadline.start(timeout); self.p.start(program,args)

    def timeout(self):
        self.timed_out=True; self.p.kill()

    def error(self,error):
        if error==QProcess.ProcessError.FailedToStart: self.complete(-1,self.p.errorString())

    def finished(self,code,status):
        output=bytes(self.p.readAllStandardOutput()).decode(errors='replace')
        self.complete(-1 if self.timed_out else code,output+('\nCommand timed out.' if self.timed_out else ''))

    def complete(self,code,output):
        if not self.current: return
        self.deadline.stop(); callback=self.current[2]; self.current=None
        if not self.closed: callback(code,output)
        QTimer.singleShot(0,self.next)

    def close(self):
        self.closed=True; self.queue.clear(); self.deadline.stop()
        self.p.kill(); self.p.waitForFinished(1000); self.current=None
