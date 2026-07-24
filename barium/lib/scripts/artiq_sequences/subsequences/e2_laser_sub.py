from artiq.experiment import *
from artiq.coredevice.edge_counter import CounterOverflow
import time
import numpy as np

class E2Laser(HasEnvironment):

    def build(self):
        self.setattr_device("ttl4")
        self.setattr_device("ttl6")
        self.setattr_device("ttl16")
        self.setattr_device("ttl17")
        self.setattr_device("ttl19")
        self.setattr_device("ttl9")
        self.setattr_device("ttl5")
        self.setattr_device("ttl21")
        self.setattr_device("ttl20")
        
        self.setattr_device("deshelving_AOM")
        self.setattr_device("repump_AOM")
        self.setattr_device("cooling_AOM")
        self.urukul2_ch2 = self.get_device("urukul2_ch2")


        
    @kernel(flags={"fast-math"})
    def run(self, dur, ds_power, dds_att, channel):
##        if ds_power < 30:
##            self.deshelving_AOM.sw.on()
##            self.deshelving_AOM.set_att(ds_power*dB)
##        else:
##            self.deshelving_AOM.sw.off()
        #self.urukul2_ch2.set_att(dds_att * dB)

        self.deshelving_AOM.sw.off()
        self.repump_AOM.sw.off()
        self.cooling_AOM.sw.off()
        #self.urukul2_ch2.sw.on
        
        delay(10*us)
        
        self.ttl16.on()
        self.ttl17.on()
        self.ttl19.off()

        delay(10*us)
        if channel==1.0:
            with parallel:
                self.ttl4.pulse(dur*us)
                self.ttl6.pulse(dur*us)
        if channel==2.0:
            with parallel:
                self.ttl21.pulse(dur*us)
                self.ttl6.pulse(dur*us)
        if channel==3.0:
            with parallel:
                self.ttl20.pulse(dur*us)
                self.ttl6.pulse(dur*us)
        if channel==4.0:
            with parallel:
                self.ttl5.pulse(dur*us)
                self.ttl6.pulse(dur*us)
        if channel==5.0:
            with parallel:
                self.ttl9.pulse(dur*us)
                self.ttl6.pulse(dur*us) 
