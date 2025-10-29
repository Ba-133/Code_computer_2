from artiq.experiment import *
from artiq.coredevice.edge_counter import CounterOverflow
import time
import numpy as np

class SidebandCooling(HasEnvironment):

    def build(self):
        self.setattr_device("ttl5")
        self.setattr_device("deshelving_AOM")
        self.setattr_device("repump_AOM")
        self.setattr_device("cooling_AOM")
        self.setattr_device("urukul1_ch0")



        
    @kernel(flags={"fast-math"})
    def run(self, shelve_dur, deshelve_dur, sbc_cycles, state_prep_cycles, sp_time, ds_power):
        self.cooling_AOM.sw.off()
        self.repump_AOM.sw.off()
        self.deshelving_AOM.set_att(ds_power*dB)
        self.deshelving_AOM.sw.off()
        for i in range(int(state_prep_cycles)):
            for i in range(int(sbc_cycles)):
                self.ttl5.pulse((shelve_dur)*us)
                self.deshelving_AOM.sw.on()
                self.repump_AOM.sw.on()
                delay(deshelve_dur*us)
                self.deshelving_AOM.sw.off()
                self.repump_AOM.sw.off()
            self.repump_AOM.sw.on()
            self.urukul1_ch0.sw.on()
            delay(sp_time*us)
            self.urukul1_ch0.sw.off()
            self.repump_AOM.sw.off()


            
                
                

        
