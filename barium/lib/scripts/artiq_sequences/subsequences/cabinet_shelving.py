from artiq.experiment import *
from artiq.coredevice.edge_counter import CounterOverflow
import time
import numpy as np

class CabinetShelving(HasEnvironment):

    def build(self):
        self.setattr_device("ttl4")
        self.setattr_device("ttl5")
        self.setattr_device("ttl6")
        self.setattr_device("ttl16")
        self.setattr_device("ttl17")
        self.setattr_device("ttl19")
        self.setattr_device("ttl21")
        self.setattr_device("ttl20")

        self.setattr_device("deshelving_AOM")
        self.setattr_device("repump_AOM")
        self.setattr_device("cooling_AOM")


        
    @kernel(flags={"fast-math"})
    def run(self, dur,dur_2,dur_3,dur_4,dur_5):        
        self.deshelving_AOM.sw.off()
        self.repump_AOM.sw.off()
        self.cooling_AOM.sw.off()
        
        delay(10*us)
        
        self.ttl16.on()
        self.ttl17.on()
        self.ttl19.off()

        delay(10*us)
        
        self.ttl4.pulse(dur*us)
        self.ttl21.pulse(dur_2*us)
        #self.ttl20.pulse(dur_3*us)
        self.ttl5.pulse(dur_4*us)
        self.ttl6.pulse(dur_5*us)



