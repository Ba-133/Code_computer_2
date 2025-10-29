"""
### BEGIN NODE INFO
[info]
name = Cavity Lock Server
version = 1.0
description =
instancename = Cavity Lock Server

[startup]
cmdline = %PYTHON% %FILE%
timeout = 20

[shutdown]
message = 987654321
timeout = 20
### END NODE INFO
"""

from twisted.internet.defer import returnValue
import os
import time
from labrad.server import LabradServer, setting
from twisted.internet.defer import inlineCallbacks
from twisted.internet.task import LoopingCall
from twisted.internet import reactor
import socket
from config.multiplexerclient_config import multiplexer_config
from labrad.units import WithUnit as U
from labrad.server import LabradServer, setting, Signal
import numpy as np


VOLTAGESIGNAL = 501913



class Cavity_Lock_Server(LabradServer):

    name = 'Cavity Lock Server'
    voltagechanged = Signal(VOLTAGESIGNAL, 'signal: voltage changed', '(*v*vv)')

    def initServer(self):
        self.password = os.environ['LABRADPASSWORD']
        self.name = socket.gethostname() + 'Cavity Lock Server'
        self.lasers = {}
        self.timer = 0.005 # faster than this and the computer has problems
        #self.lc = LoopingCall(self.loop)
        self.listeners = set()
        self.connect()

    @inlineCallbacks
    def connect(self):
        from labrad.wrappers import connectAsync

        self.cxn = yield connectAsync('localhost',
                                      name=self.name,
                                      password=self.password)
        self.piezo = self.cxn.piezo_controller2
        self.reg = self.cxn.registry
        self.rigol = self.cxn.rigol_scope_server
        self.rigol.select_device()
        self.set_up_channels()

    def initContext(self, c):
        """Initialize a new context object."""
        self.listeners.add(c.ID)

    def expireContext(self, c):
        self.listeners.remove(c.ID)

    def getOtherListeners(self, c):
        notified = self.listeners.copy()
        notified.remove(c.ID)
        return notified


    
    @inlineCallbacks
    def set_up_channels(self):
        """
        cavity locking parameters
        0 = lock state
        1 = piezo dac voltage
        2 = lock signal voltage vpp
        3 = lock high low rails
        4 = step size
        """

        
        yield self.reg.cd(['Servers','cavity_lock_server'])
        
        self.cavity = yield self.reg.get('cavity')
        self.cavity = list(self.cavity)
        self.prev_vpp = [0] *10
        self.prev_avg = 0
        self.loop_count = 0
        self.current_amp = 0
        self.avg_amp = 0
        self.amplitudes = [0.0] * 20
        self.amp_iter = 0
        self.count = 0
        self.signal_drop = 1
        self.x = 0
        self.y = 0
        self.loop_server()
        
    @inlineCallbacks
    def loop(self):
        # Get the Rigol Scope Amplitude
        
        scan_direction = 1
        try:
            self.x,self.y = yield self.rigol.getvoltage()
        except:
            pass
        max_y = max(self.y)
        min_y = min(self.y)
        vpp = np.max(self.y) - np.min(self.y)
        vpp = np.mean(abs(self.y))
        self.voltagechanged((self.x,self.y,vpp))
        self.cavity[2] = vpp

        self.amplitudes[self.amp_iter] = vpp
        self.amp_iter += 1
        if self.amp_iter == 20:
            self.amp_iter = 0

        if self.cavity[2] < .043:
            self.signal_drop = 1

            
        if self.cavity[0]:        ###check if the lock is active
            if self.cavity[2] > .06:
                pass

            
##            if self.cavity[2] < .05 and self.cavity[2] > .025: ###move a little then average over ten loops
##                if self.loop_count == 10:                    
##                    if np.mean(self.prev_vpp) > self.prev_avg:
##                        self.cavity[1] = self.cavity[1] + self.cavity[4]*scan_direction
##                        yield self.piezo.set_voltage(1,U(self.cavity[1], 'V'))
##                        self.prev_avg = np.mean(self.prev_vpp)
##                    else:
##                        scan_direction = scan_direction*(-1)
##                        self.cavity[1] = self.cavity[1] + self.cavity[4]*scan_direction
##                        yield self.piezo.set_voltage(1,U(self.cavity[1], 'V'))
##                        self.prev_avg = np.mean(self.prev_vpp)
##
##                    
##                    self.loop_count = 0
##                else:
##                    self.prev_vpp[self.loop_count] = vpp
##                    self.loop_count += 1



                    
            if self.cavity[2] < .025:
                if self.cavity[1] > self.cavity[3][0]:
                    self.cavity[1] = self.cavity[3][1]
                self.cavity[1] = self.cavity[1] + self.cavity[4]
                yield self.piezo.set_voltage(1,U(self.cavity[1], 'V'))






            
            
    @setting(13, state='b')
    def lock_channel(self, c, state):
        '''
        Turn lock on or off
        '''
        self.cavity[0] = int(state)
        self.update_registry()


    @setting(50, voltage = 'v')
    def set_dac_voltage(self, c, voltage):
        self.cavity[1] = voltage
        yield self.piezo.set_voltage(1,U(voltage, 'V'))

    @setting(17, high = 'v')
    def set_high_rail(self, c, high):
        self.cavity[3][0] = high
        self.update_registry()

    @setting(18, lower = 'v')
    def set_low_rail(self, c, lower):
        self.cavity[3][1] = lower
        self.update_registry()
        
    @setting(19, step = 'v')
    def set_step(self, c, step):
        self.cavity[4] = step
        self.update_registry()

    @setting(21, returns = '*v')
    def get_rails(self, c):
        return(self.cavity[3])
    
    @setting(221, returns = 'v')
    def get_step(self, c):
        return(self.cavity[4])
    
    @setting(22, returns = 'v')
    def get_dac_voltage(self, c):
        return(self.cavity[1])

    @setting(25, returns = 'v')
    def get_lock_signal(self, c):
        return(self.cavity[2])

    @setting(26, returns = 'v')
    def get_lock_signal_average(self, c):
        return(np.mean(self.amplitudes))

    @setting(27)
    def reset_signal_drop(self, c):
        self.signal_drop = 0

    @setting(28, returns = 'i')
    def get_signal_drop(self, c):
        return(self.signal_drop)

        
    @setting(24,returns = 'b')
    def get_lock_state(self, c):
        return(bool(self.cavity[0]))

    @inlineCallbacks
    def update_registry(self):
        yield self.reg.set('cavity', tuple(self.cavity))

    def loop_server(self):
        reactor.callLater(self.timer, self.loop_server)
        self.loop()

if __name__ == "__main__":
    from labrad import util
    util.runServer(Cavity_Lock_Server())
