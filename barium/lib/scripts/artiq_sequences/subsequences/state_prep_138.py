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
        self.setattr_device("ttl21")
        self.setattr_device("ttl5")
        self.setattr_device("ttl6")
        self.setattr_device("ttl10")
        self.setattr_device("ttl12")
        self.setattr_device("ttl9")
        self.setattr_device("microwaves")        
        self.setattr_device("deshelving_AOM")
        self.setattr_device("repump_AOM")
        self.setattr_device("cooling_AOM")
        self.urukul2_ch2 = self.get_device("urukul2_ch2")


        
    @kernel(flags={"fast-math"})
    def run(self, dur_4,dur_5,dur_6,shelve_dur,deshelve_dur,cycles,dur_1, freq_1, amp_1, att_1,dur_2, freq_2, amp_2, att_2):

        profile_target = 7
        self.urukul2_ch2.cpld.set_profile(profile_target)
        self.urukul2_ch2.cpld.io_update.pulse_mu(8) # pulse IO_UPDATE to ensure profile latches
        self.urukul2_ch2.set_att(12 * dB)

        self.urukul2_ch2.sw.on()
        delay(10*us)


        self.microwaves.cpld.set_profile(profile_target)
        self.microwaves.cpld.io_update.pulse_mu(8) # pulse IO_UPDATE to ensure profile latches
        
        self.microwaves.set_att(att_1*dB)
        self.microwaves.set(freq_1*MHz,amplitude=amp_1)

        
        self.deshelving_AOM.set_att(4*dB)       
        self.repump_AOM.set_att(15*dB)
        
        self.deshelving_AOM.sw.on()
        self.repump_AOM.sw.on()


        delay(10*us)
        
        self.ttl17.on()
        self.ttl19.off()

        delay(10*us)

        
        for i in range(int(cycles)):
            for j in range(4):
                if dur_4 > 1.0:
                    with parallel:
                        self.ttl21.pulse(dur_4*us)
                        #self.ttl5.pulse(dur_4*us)
                        self.ttl6.pulse(dur_4*us)

                    delay(1*us)
                    
                    self.ttl17.off()
                    self.ttl19.on()

                    delay(deshelve_dur*us)
                    
                    self.ttl17.on()
                    self.ttl19.off()

                    delay(1*us)
                
            if dur_1 > 1.0:
                self.microwaves.sw.on()

                with parallel:
                    self.ttl12.off()
                    self.ttl10.off()
                delay(dur_1*us)
                with parallel:
                    self.ttl12.on()
                    self.ttl10.on()
                self.microwaves.sw.off()
                delay(1*us)

##ADDED  20260718        
            with parallel:
                self.ttl21.pulse(dur_4*us)
                #self.ttl5.pulse(dur_4*us)
                self.ttl6.pulse(dur_4*us)

            delay(1*us)
            
            self.ttl17.off()
            self.ttl19.on()

            delay(deshelve_dur*us)
            
            self.ttl17.on()
            self.ttl19.off()

            delay(1*us)
            
            if dur_2 > 1.0:
                self.microwaves.cpld.set_profile(profile_target)
                self.microwaves.cpld.io_update.pulse_mu(8) # pulse IO_UPDATE to ensure profile latches
                
                self.microwaves.set_att(att_2*dB)
                self.microwaves.set(freq_2*MHz,amplitude=amp_2)
                
                self.microwaves.sw.on()

                with parallel:
                    self.ttl12.off()
                    self.ttl10.off()
                delay(dur_2*us)
                with parallel:
                    self.ttl12.on()
                    self.ttl10.on()
                self.microwaves.sw.off()
                delay(1*us)
## end
                
            if dur_5 > 1.0:
                with parallel:
                    self.ttl20.pulse(dur_5*us)
                    self.ttl6.pulse(dur_5*us)
                    
            self.ttl17.off()
            self.ttl19.on()

            delay(deshelve_dur*us)
            
            self.ttl17.on()
            self.ttl19.off()

            delay(1*us)

##            if dur_6 > 1.0:
##                with parallel:
##                    self.ttl5.pulse(dur_6*us)
##                    self.ttl6.pulse(dur_6*us)
##                    
##            self.ttl17.off()
##            self.ttl19.on()
##
##            delay(deshelve_dur*us)
##            
##            self.ttl17.on()
##            self.ttl19.off()
##
##            delay(1*us)
            
        delay(10*us)
        
        self.urukul2_ch2.sw.off()

        self.deshelving_AOM.sw.off()
        self.repump_AOM.sw.off()
