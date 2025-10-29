# Copyright (C) 2011 Zach Wall


"""
### BEGIN NODE INFO
[info]
name = Rigol Scope Server
version = 1.3
description = 
instancename = Rigol Scope Server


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


class RigolScopeWrapper(GPIBDeviceWrapper):



    @inlineCallbacks
    def initialize(self):

        yield self.write(":WAV:SOUR CHAN1")
        yield self.write(":WAV:MODE NORM")
        yield self.write(":WAV:FORM BYTE")

        preamble = yield self.query(":WAV:PREamble?")
        preamble = preamble.split(',')
        self.x_increment = float(preamble[4])
        self.x_origin = float(preamble[5])
        self.y_increment = float(preamble[7])
        self.y_origin = float(preamble[8])
        self.y_reference = float(preamble[9])        




    @inlineCallbacks
    def getVoltage(self):
        #raw_data = yield self.write(":WAV:DATA?")
        raw_data = yield self.read_bytes(":WAV:DATA?")
        time_axis = self.x_origin + np.arange(len(raw_data)) * self.x_increment
        voltages = (raw_data - self.y_reference) * self.y_increment + self.y_origin
        return time_axis, voltages






class RigolScopeServer(GPIBManagedServer):
    name = 'Rigol Scope Server' # Server name
    deviceName = 'RIGOL TECHNOLOGIES DHO804' # Model string returned from *IDN?
    deviceWrapper = RigolScopeWrapper


        
    @setting(707, 'getVoltage')
    def getVoltage(self, c):
        dev = self.selectedDevice(c)
        time_axis, voltages = yield dev.getVoltage()
        return time_axis, voltages


__server__ = RigolScopeServer()

if __name__ == '__main__':
    from labrad import util
    util.runServer(__server__)
