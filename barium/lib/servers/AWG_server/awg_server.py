# Copyright (C) 2011 Zach Wall


"""
### BEGIN NODE INFO
[info]
name = AWG Server
version = 1.3
description = 
instancename = AWG Server


[startup]
cmdline = %PYTHON% %FILE%
timeout = 20

[shutdown]
message = 987654321
timeout = 5
### END NODE INFO
"""
from labrad.server import LabradServer, setting, Signal

from labrad.server import setting
from labrad.gpib import GPIBManagedServer, GPIBDeviceWrapper
from twisted.internet.defer import inlineCallbacks, returnValue
import numpy as np
from twisted.internet import reactor

UPDATEVOLTAGE = 501913


class AWGWrapper(GPIBDeviceWrapper):



    @inlineCallbacks
    def initialize(self):       
        pass





class AWGServer(GPIBManagedServer):
    name = 'AWG Server' # Server name
    deviceName = 'TEKTRONIX AWG70002B' # Model string returned from *IDN?
    deviceWrapper = AWGWrapper


        


__server__ = AWGServer()

if __name__ == '__main__':
    from labrad import util
    util.runServer(__server__)
