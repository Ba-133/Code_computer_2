from artiq.experiment import *
from artiq.coredevice.edge_counter import CounterOverflow
import time
import numpy as np

class CabinetShelving(HasEnvironment):

    def build(self):
        self.setattr_device("ttl4")
        self.setattr_device("ttl5")
        self.setattr_device("ttl6")
        self.setattr_device("ttl9")
        self.setattr_device("ttl16")
        self.setattr_device("ttl17")
        self.setattr_device("ttl19")
        self.setattr_device("ttl21")
        self.setattr_device("ttl20")

        self.setattr_device("deshelving_AOM")
        self.setattr_device("repump_AOM")
        self.setattr_device("cooling_AOM")
        self.urukul2_ch2 = self.get_device("urukul2_ch2")


        
    @kernel(flags={"fast-math"})
    def run(self, dur,dur_2,dur_3,dur_4,dur_5,dds_att):

        profile_target = 7
        self.urukul2_ch2.cpld.set_profile(profile_target)
        self.urukul2_ch2.cpld.io_update.pulse_mu(8) # pulse IO_UPDATE to ensure profile latches
        self.urukul2_ch2.set_att(dds_att * dB)

        
        self.deshelving_AOM.sw.off()
        self.repump_AOM.sw.off()
        self.cooling_AOM.sw.off()
        
        self.urukul2_ch2.sw.on()
        
        delay(10*us)
        #This is cooling

        
        self.ttl16.on()
        self.ttl17.on()
        self.ttl19.off()

        delay(10*us)
        ##comment out 20260703
        #There is global TTL+local TTL
        if dur > 5.0:
            with parallel:
                self.ttl4.pulse(dur*us)
                self.ttl6.pulse(dur*us)
##        if dur_2 > 1.0:
##            with parallel:
##                self.ttl21.pulse(dur_2*us)
##                self.ttl6.pulse(dur_2*us)
##        if dur_3 > 1.0:
##            with parallel:
##                self.ttl20.pulse(dur_3*us)
##                self.ttl6.pulse(dur_3*us)
        if dur_4 > 1.0:
            with parallel:
                self.ttl5.pulse(dur_4*us)
                self.ttl6.pulse(dur_4*us)
        if dur_5 > 1.0:
            with parallel:
                self.ttl9.pulse(dur_5*us)
                self.ttl6.pulse(dur_5*us)


        delay(10*us)
        
        self.urukul2_ch2.sw.off()


