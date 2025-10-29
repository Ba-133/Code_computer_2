from artiq.experiment import *
import time
import numpy as np

class ProtectionCool(HasEnvironment):

    def build(self):
        self.setattr_device("cooling_AOM")
        self.setattr_device("urukul1_ch0")
        self.setattr_device("repump_AOM")
        self.setattr_device("deshelving_AOM")
        self.setattr_device("ttl11")
        self.setattr_device("ttl15")
        self.setattr_device("ttl18")
        self.setattr_device("ttl16")
        self.setattr_device("ttl17")
        self.setattr_device("ttl19")

        
    @kernel(flags={"fast-math"})
    def run(self, dur, sp_power, repump_power, use_133):

        self.urukul1_ch0.set_att(sp_power*dB)
        self.repump_AOM.set_att(repump_power*dB)
        
        self.urukul1_ch0.sw.on()
        self.cooling_AOM.sw.on()
        self.deshelving_AOM.sw.on()

        delay(10*us)
        
        self.ttl16.off()
        self.ttl18.on()
        self.ttl19.on()

        delay(dur*us)

        self.ttl18.off()
        
        delay(10*us)
        
        self.urukul1_ch0.sw.off()



