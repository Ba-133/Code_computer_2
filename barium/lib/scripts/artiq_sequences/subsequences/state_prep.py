from artiq.experiment import *
import time
import numpy as np

class StatePrep(HasEnvironment):

    def build(self):
        self.setattr_device("cooling_AOM")
        self.setattr_device("urukul1_ch0")
        self.setattr_device("repump_AOM")
        self.setattr_device("deshelving_AOM")
        self.setattr_device("ttl11")
        self.setattr_device("ttl14")
        self.setattr_device("ttl15")
        self.setattr_device("ttl18")
        self.setattr_device("ttl16")
        self.setattr_device("ttl17")
        self.setattr_device("ttl19")
        self.setattr_device("microwaves")
        self.setattr_device("ttl10")
        self.setattr_device("ttl12")
        self.setattr_device("ttl22")

    @kernel(flags={"fast-math"})
    def run(self, dur, sp_power, repump_power, use_133):
        if dur > .1:
            if use_133:

                with parallel:
                    self.ttl12.on()
                    self.ttl10.on()
                    #self.ttl22.on()
                self.microwaves.sw.off()

                self.cooling_AOM.set_att(sp_power*dB)
                self.repump_AOM.set_att(repump_power*dB)

                delay(10*us)

                self.ttl11.on()
                self.ttl14.on()
                self.ttl15.off()

                delay(dur*us)

                self.cooling_AOM.sw.off()
                self.repump_AOM.sw.off()
                self.deshelving_AOM.sw.off()

                delay(10*us)

                self.ttl16.on()
                self.ttl17.on()
                self.ttl11.off()
                self.ttl19.off()

                delay(10*us)



            else:
                self.urukul1_ch0.set_att(sp_power*dB)
                self.repump_AOM.set_att(repump_power*dB)
                
                self.urukul1_ch0.sw.on()
                self.cooling_AOM.sw.off()
                self.deshelving_AOM.sw.off()

                delay(10*us)
                
                self.ttl16.on()
                self.ttl18.on()
                self.ttl19.off()

                delay(dur*us)

                self.ttl18.off()
                self.ttl17.on()
                
            delay(10*us)
            
            self.urukul1_ch0.sw.off()
            self.repump_AOM.sw.off()
        else:
            pass



