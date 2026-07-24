"""
### BEGIN NODE INFO
[info]
name = LabJack T7 Pro Server
version = 0.2
description = LabRAD server for LabJack T7 / T7 Pro via LJM (USB/TCP)
instancename = LabJack T7 Pro Server

[startup]
cmdline = %PYTHON% %FILE%
timeout = 20

[shutdown]
message = 987654321
timeout = 5
### END NODE INFO
"""

import os
import threading
import numpy as np
from twisted.internet.defer import inlineCallbacks, returnValue
from twisted.internet.threads import deferToThread
from labrad.server import LabradServer, setting

try:
    from labjack import ljm
except Exception:
    ljm = None

def _require_ljm():
    if ljm is None:
        raise RuntimeError(
            "labjack-ljm not found. Install with 'pip install labjack-ljm' and install LJM drivers."
        )

class LJMError(RuntimeError):
    pass

class T7Wrapper(object):
    def __init__(self, connection="ANY", identifier="ANY"):
        self._connection = connection
        self._identifier = identifier
        self._handle = None  # int or None
        self._lock = threading.RLock()

    def open(self):
        _require_ljm()
        with self._lock:
            if self._handle is None:
                self._handle = ljm.openS("T7", self._connection, self._identifier)

    def close(self):
        with self._lock:
            if self._handle is not None:
                try:
                    ljm.close(self._handle)
                finally:
                    self._handle = None

    def read_name(self, name):
        with self._lock:
            return ljm.eReadName(self._handle, name)

    def write_name(self, name, value):
        with self._lock:
            ljm.eWriteName(self._handle, name, float(value))

class LabJackT7Server(LabradServer):
    name = "LabJack T7 Pro Server"

    @inlineCallbacks
    def initServer(self):
        conn = os.getenv("LJ_CONNECTION", "ANY")
        ident = os.getenv("LJ_IDENTIFIER", "ANY")
        self.t7 = T7Wrapper(conn, ident)
        yield deferToThread(self.t7.open)
        self.ttl_list = np.zeros(22)
    @inlineCallbacks
    def stopServer(self):
        if hasattr(self, "t7") and self.t7 is not None:
            yield deferToThread(self.t7.close)

    # Simple settings

    @inlineCallbacks
    @setting(1, "Identify", returns="s")
    def identify(self, c):
        def _info():
            dev, conn, ser, ip, port, maxb = ljm.getHandleInfo(self.t7._handle)
            return "DeviceType=%s, ConnectionType=%s, Serial=%s" % (dev, conn, ser)
        s = yield deferToThread(_info)
        returnValue(s)

    @inlineCallbacks
    @setting(210, "Toggle TTL", line="w", state="i", returns="")
    def toggle_ttl(self, c, line,state):
        ln = int(line)  # e.g. 0..22 on T7\
        self.ttl_list[line] = state
        yield deferToThread(ljm.eWriteName, self.t7._handle, f"DIO{ln}", state)
        
    @setting(200, chan = 'i', returns='v')
    def get_ttl_state(self,c,chan):
        return self.ttl_list[chan]

    
__server__ = LabJackT7Server()

if __name__ == "__main__":
    from labrad import util
    util.runServer(__server__)
