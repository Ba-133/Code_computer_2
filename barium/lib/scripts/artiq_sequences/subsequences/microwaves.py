from artiq.experiment import *
from artiq.coredevice.edge_counter import CounterOverflow
import time
import numpy as np
from artiq.coredevice import ad9910
import random

class Microwaves(HasEnvironment):

    def build(self):
        self.setattr_device("core")
        self.setattr_device("microwaves")
        self.setattr_device("repump_AOM")
        self.setattr_device("cooling_AOM")
        self.setattr_device("urukul2_ch1")
        self.setattr_device("ttl10")
        self.setattr_device("ttl12")
        self.setattr_device("ttl16")
        self.setattr_device("ttl17")
        self.setattr_device("ttl22")



        
    @kernel(flags={"fast-math"})
    def run(self, dur, freq, amp, att, pi_2_time, pulses, mode, phases):
        
        if mode == 0 and dur > .1:
            self.microwaves.set_att(att*dB)
            self.microwaves.set(freq*MHz,amplitude=amp)
            
            self.urukul2_ch1.set_att(att*dB)
            self.urukul2_ch1.set((freq-1)*MHz,amplitude=.47)

            self.microwaves.sw.on()
            self.urukul2_ch1.sw.on()

            with parallel:
                self.ttl12.off()
                self.ttl10.off()
                self.ttl22.on()
            delay(dur*us)
            with parallel:
                self.ttl12.off()
                self.ttl10.on()
                self.ttl22.off()

            self.microwaves.sw.off()

##        if mode == 0 and pi_2_time > 3.0:
##
##            self.microwaves.set_att(att*dB)
##            
##            self.ttl12.off()
##            self.microwaves.set(freq*MHz,amplitude=amp)
##            delay(1*us)
##            self.ttl12.on()
##                            
##            with parallel:
##                self.ttl12.on()
##                self.ttl10.off()
##                
##            delay(dur*us)
##            
####            with parallel:
####                self.ttl12.off()
####                self.ttl10.on()
##
##            self.ttl12.off()                    
##            self.microwaves.set(375*MHz,amplitude=amp)
##            delay(1*us)
##            self.ttl12.on()

            
        if mode == 1 and pi_2_time > 3.0:
            
            self.microwaves.set_att(att*dB)
            self.microwaves.set(freq*MHz,amplitude=amp)
            
            self.urukul2_ch1.set_att(att*dB)
            self.urukul2_ch1.set((freq-1)*MHz,amplitude=.47)

            self.microwaves.sw.on()
            self.urukul2_ch1.sw.on()

            
            for i in range(pulses):
                with parallel:
                    self.ttl12.off()
                    self.ttl10.off()
                    self.ttl22.on()

                delay(pi_2_time*us)
                
                with parallel:
                    self.ttl12.off()
                    self.ttl10.on()
                    self.ttl22.off()

                delay(500*ns)
                

                
            #self.microwaves.sw.off()

        ##frequency changing mode

            
##        if mode == 1 and pi_2_time > 3.0:
##
##            self.microwaves.set_att(att*dB)
##            
##            self.ttl12.off()
##            self.microwaves.set(freq*MHz,amplitude=amp)
##            delay(1*us)
##            self.ttl12.on()
##            
##            for i in range(pulses):
##                
##                with parallel:
##                    self.ttl12.on()
##                    self.ttl10.off()
##                    
##                delay(pi_2_time*us)
##                
##                with parallel:
##                    self.ttl12.off()
##                    self.ttl10.on()
##                delay(50*ns)
##
##            self.ttl12.off()                    
##            self.microwaves.set(375*MHz,amplitude=amp)
##            delay(1*us)
##            self.ttl12.on()

        if mode == 2 and pi_2_time > 3.0 and pulses < 6000:
            
            profile_target = 6
            self.microwaves.cpld.set_profile(profile_target)
            self.microwaves.cpld.io_update.pulse_mu(8) # pulse IO_UPDATE to ensure profile latches
            
            self.microwaves.set_att(att*dB)
            self.urukul2_ch1.set_att(att*dB)

            phase_set_delay = 2050*ns
                        
            t_start = now_mu() & ~0x7 # align to coarse RTIO
            at_mu(t_start)
            
            self.microwaves.set(freq*MHz, amplitude=amp, phase=0.0/360.0, profile=profile_target,
                                 phase_mode=ad9910.PHASE_MODE_TRACKING,
                                 ref_time_mu=t_start)

            self.urukul2_ch1.set((freq-1)*MHz, amplitude=.47, phase=0.0/360.0, profile=profile_target,
                                 phase_mode=ad9910.PHASE_MODE_TRACKING,
                                 ref_time_mu=t_start)


            t_on = 2*phase_set_delay+6000*ns
            
            at_mu(t_start+self.core.seconds_to_mu(t_on))

            
            self.microwaves.sw.on()
            self.urukul2_ch1.sw.on()

            
            for i in range(pulses):

                at_mu(t_start+self.core.seconds_to_mu(t_on+(i+1)*(pi_2_time*us+10000*ns)-phase_set_delay))
        
                self.microwaves.set(freq*MHz, amplitude=amp, phase=180.0*(i%2)/360.0, profile=profile_target,
                                 phase_mode=ad9910.PHASE_MODE_TRACKING,
                                 ref_time_mu=t_start)
                
                at_mu(t_start+self.core.seconds_to_mu(t_on+(i+1)*(pi_2_time*us+10000*ns)))
                with parallel:
                    self.ttl12.off()
                    self.ttl10.off()
                    self.ttl22.on()

                delay(pi_2_time*us)
                with parallel:
                    self.ttl12.off()
                    self.ttl10.on()
                    self.ttl22.off()


                    
            self.microwaves.sw.off()
            self.urukul2_ch1.sw.off()
            
        if mode == 3 and pi_2_time > 3.0 and pulses < 6000:
            
            profile_target = 6
            self.microwaves.cpld.set_profile(profile_target)
            self.microwaves.cpld.io_update.pulse_mu(8) # pulse IO_UPDATE to ensure profile latches
            
            self.microwaves.set_att(att*dB)
            self.urukul2_ch1.set_att(att*dB)

            phase_set_delay = 2050*ns
                        
            t_start = now_mu() & ~0x7 # align to coarse RTIO
            at_mu(t_start)
            
            self.microwaves.set(freq*MHz, amplitude=amp, phase=0.0/360.0, profile=profile_target,
                                 phase_mode=ad9910.PHASE_MODE_TRACKING,
                                 ref_time_mu=t_start)
##
            self.urukul2_ch1.set((freq-1)*MHz, amplitude=.47, phase=210.0/360.0, profile=profile_target,
                                 phase_mode=ad9910.PHASE_MODE_TRACKING,
                                 ref_time_mu=t_start)


            t_on = 2*phase_set_delay+6000*ns
            
            at_mu(t_start+self.core.seconds_to_mu(t_on))

            
            self.microwaves.sw.on()
            self.urukul2_ch1.sw.on()

            
            for i in range(pulses):
                x=phases[i]
                at_mu(t_start+self.core.seconds_to_mu(t_on+(i+1)*(pi_2_time*us+10000*ns)-phase_set_delay))
        
                self.microwaves.set(freq*MHz, amplitude=amp, phase=x, profile=profile_target,
                                 phase_mode=ad9910.PHASE_MODE_TRACKING,
                                 ref_time_mu=t_start)
                
                at_mu(t_start+self.core.seconds_to_mu(t_on+(i+1)*(pi_2_time*us+10000*ns)))
                
                with parallel:
                    self.ttl12.off()
                    self.ttl10.off()
                    self.ttl22.on()

                delay(pi_2_time*us)
                with parallel:
                    self.ttl12.off()
                    self.ttl10.on()
                    self.ttl22.off()


                    
            self.microwaves.sw.off()
            self.urukul2_ch1.sw.off()
