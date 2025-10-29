from artiq.experiment import *
from artiq.coredevice.edge_counter import CounterOverflow
import time
import numpy as np

class StatePrep138(HasEnvironment):

    def build(self):
        self.setattr_device("ttl4")
        self.setattr_device("ttl16")
        self.setattr_device("ttl17")
        self.setattr_device("ttl19")
        self.setattr_device("ttl20")

        self.setattr_device("deshelving_AOM")
        self.setattr_device("repump_AOM")
        self.setattr_device("cooling_AOM")


        
    @kernel(flags={"fast-math"})
    def run(self, shelve_dur,deshelve_dur,cycles):        
        self.deshelving_AOM.sw.off()
        self.repump_AOM.sw.off()
        self.cooling_AOM.sw.off()
        
        delay(10*us)
        
        self.ttl16.on()
        self.ttl17.on()
        self.ttl19.off()

        delay(10*us)

        for i in range(int(cycles)):
            self.ttl20.pulse(shelve_dur*us)

            self.deshelving_AOM.sw.on()
            self.repump_AOM.sw.on()

            delay(10*us)

            self.ttl17.off()
            self.ttl19.on()

            delay(deshelve_dur*us)
            
            self.deshelving_AOM.sw.off()
            self.repump_AOM.sw.off()
            
            delay(10*us)
            
            self.ttl17.on()
            self.ttl19.off()




