from artiq.experiment import *
from artiq.coredevice.edge_counter import CounterOverflow
import time
import numpy as np

class Shelving(HasEnvironment):

    def build(self):
        self.setattr_device("shelving_AOM")
        self.setattr_device("reshelve_AOM")
        self.setattr_device("repump_AOM")
        self.setattr_device("cooling_AOM")
        self.setattr_device("deshelving_AOM")
        self.setattr_device("ttl13")
        self.setattr_device("ttl4")
        self.setattr_device("ttl7")
        self.setattr_device("ttl17")
        self.setattr_device("ttl16")
        self.setattr_device("ttl23")
        self.setattr_device("ttl19")


        
    @kernel(flags={"fast-math"})
    def run(self, dur, shelve_power, repump_power):
##        reselving is 585 nm
##        if shelve_power < 30.0:
##
##            self.ttl23.on()
##            self.shelving_AOM.set_att(shelve_power*dB)
##            self.repump_AOM.set_att(repump_power*dB)
##            self.reshelve_AOM.set_att(6.0*dB)
##
##
##            
##            self.shelving_AOM.sw.on()
##            self.reshelve_AOM.sw.on()
##            self.repump_AOM.sw.on()
##
##            delay(10*us)
##
##            self.ttl13.on()
##            self.ttl7.on()
##            self.ttl17.off()
##            self.ttl23.on()
##
##            delay(dur*us)
##
##            self.ttl13.off()
##            self.ttl7.off()
##            self.ttl17.on()
##            self.ttl23.off()
##
##            delay(10*us)
##
##            self.shelving_AOM.sw.off()
##            self.reshelve_AOM.sw.off()
##            self.repump_AOM.sw.off()
##
##            delay(10*us)
##
##            self.shelving_AOM.set_att(31.0*dB)
        
        if shelve_power < 30.0:

            self.ttl23.off()
            self.shelving_AOM.set_att(shelve_power*dB)
            self.repump_AOM.set_att(repump_power*dB)
            self.reshelve_AOM.set_att(6.0*dB)


            self.deshelving_AOM.sw.off()            
            self.shelving_AOM.sw.on()
            self.reshelve_AOM.sw.on()
            self.repump_AOM.sw.on()

            delay(10*us)

            self.ttl13.on()
            self.ttl7.on()
            self.ttl17.off()
            self.ttl19.off()

            delay(dur*us)

            self.ttl13.off()
            self.ttl7.off()
            self.ttl17.on()
            self.ttl23.on()

            delay(10*us)

            self.shelving_AOM.sw.off()
            self.reshelve_AOM.sw.off()
            self.repump_AOM.sw.off()

            delay(10*us)

            self.shelving_AOM.set_att(31.0*dB)

            delay(30*us)
            
        else:
            self.reshelve_AOM.sw.on()
            self.repump_AOM.sw.on()
            self.cooling_AOM.sw.on()

            delay(10*us)
            
            self.ttl7.on()
            self.ttl17.off()
            self.ttl16.off()
            self.ttl23.off()


            delay(dur*us)


            self.ttl7.off()
            self.ttl17.on()
            self.ttl16.on()
            self.ttl23.on()

            delay(10*us)

            self.cooling_AOM.sw.off()
            self.reshelve_AOM.sw.off()
            self.repump_AOM.sw.off()


