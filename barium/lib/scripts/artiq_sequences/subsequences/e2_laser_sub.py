from artiq.experiment import *
from artiq.coredevice.edge_counter import CounterOverflow
import time
import numpy as np

class E2Laser(HasEnvironment):

    def build(self):
        self.setattr_device("ttl4")
        self.setattr_device("ttl16")
        self.setattr_device("ttl17")
        self.setattr_device("ttl19")

        self.setattr_device("deshelving_AOM")
        self.setattr_device("repump_AOM")
        self.setattr_device("cooling_AOM")


        
    @kernel(flags={"fast-math"})
    def run(self, dur, ds_power):
##        if ds_power < 30:
##            self.deshelving_AOM.sw.on()
##            self.deshelving_AOM.set_att(ds_power*dB)
##        else:
##            self.deshelving_AOM.sw.off()
        
        self.deshelving_AOM.sw.off()
        self.repump_AOM.sw.off()
        self.cooling_AOM.sw.off()
        
        delay(10*us)
        
        self.ttl16.on()
        self.ttl17.on()
        self.ttl19.off()

        delay(10*us)
        
        self.ttl4.pulse(dur*us)

        


