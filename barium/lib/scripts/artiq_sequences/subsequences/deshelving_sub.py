from artiq.experiment import *
from artiq.coredevice.edge_counter import CounterOverflow
import time
import numpy as np

class Deshelving(HasEnvironment):

    def build(self):
        self.setattr_device("deshelving_AOM")
        self.setattr_device("repump_AOM")
        self.setattr_device("cooling_AOM")
        self.setattr_device("ttl16")
        self.setattr_device("ttl17")
        self.setattr_device("ttl19")
        self.setattr_device("microwaves")
        self.setattr_device("ttl10")
        self.setattr_device("ttl12")
        self.setattr_device("ttl22")


        
    @kernel(flags={"fast-math"})
    def run(self, dur, deshelving_power, cool_power, repump_power):

        self.deshelving_AOM.set_att(deshelving_power*dB)
        
        self.cooling_AOM.set_att(cool_power*dB)
        self.repump_AOM.set_att(repump_power*dB)
        
        self.deshelving_AOM.sw.on()


        delay(10*us)
        
        self.ttl16.off()
        self.ttl17.off()
        self.ttl19.on()        

        delay(dur*us)
##
        self.microwaves.sw.on()
####
        with parallel:
            self.ttl12.off()
            self.ttl10.off()
            #self.ttl22.off()
