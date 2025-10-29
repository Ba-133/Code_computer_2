from artiq.experiment import *
from artiq.coredevice.edge_counter import CounterOverflow
import time
import numpy as np

class Ramsey(HasEnvironment):

    def build(self):
        self.setattr_device("microwaves")
        self.setattr_device("repump_AOM")
        self.setattr_device("cooling_AOM")
        self.setattr_device("urukul2_ch1")
        self.setattr_device("ttl10")
        self.setattr_device("ttl12")
        self.setattr_device("ttl16")
        self.setattr_device("ttl17")
        self.setattr_device("ttl22")



        
    @kernel(flags={"fast-math"})
    def run(self, wait_time,dur,scan_freq, scan_amp):

        
        self.microwaves.set(scan_freq*MHz,amplitude=.5)
        self.microwaves.set_att(scan_amp*dB)

            
        self.urukul2_ch1.set_att(scan_amp*dB)
        self.urukul2_ch1.set((scan_freq-1)*MHz,amplitude=.526)

        self.microwaves.sw.on()
        self.urukul2_ch1.sw.on()

        
        self.repump_AOM.sw.off()
        self.cooling_AOM.sw.off()

        delay(10*us)
               
        self.ttl16.on()
        self.ttl17.on()

        self.microwaves.sw.on()
        with sequential:
            self.ttl10.off()
            self.ttl12.off()
            self.ttl22.on()

        delay(dur*us)
        with sequential:
            self.ttl10.on()
            self.ttl12.off()
            self.ttl22.off()

        delay(wait_time*us)

        with sequential:
            self.ttl10.off()
            self.ttl12.off()
            self.ttl22.on()

        delay(dur*us)
        
        with sequential:
            self.ttl10.on()
            self.ttl12.on()
            self.ttl22.off()
        


