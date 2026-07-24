from artiq.experiment import *
from artiq.coredevice.edge_counter import CounterOverflow
import time
import numpy as np

from artiq.coredevice import ad9910

class WimperisSequence(HasEnvironment):

    def build(self):
        self.setattr_device("core")
        self.setattr_device("microwaves")
        self.setattr_device("urukul2_ch1")
        self.setattr_device("repump_AOM")
        self.setattr_device("cooling_AOM")
        self.setattr_device("ttl10")
        self.setattr_device("ttl12")
        self.setattr_device("ttl16")
        self.setattr_device("ttl17")
        self.setattr_device("ttl22")



        
    @kernel(flags={"fast-math"})
    def run(self, dur,pi_2_time,freq, amp, att, pulses, mode, phases):
        if mode == 0 and dur > 3.0:
            
            # set correct profiles
            
            profile_target = 6
            self.microwaves.cpld.set_profile(profile_target)
            self.microwaves.cpld.io_update.pulse_mu(8) # pulse IO_UPDATE to ensure profile latches

            
            self.microwaves.set_att(att*dB)
            self.urukul2_ch1.set_att(att*dB)

            phase_set_delay = 2050*ns
            #t_pi = pi_time*us
            
            t_pi = dur*us
            t_start = now_mu() & ~0x7 # align to coarse RTIO
            
            at_mu(t_start)

            self.microwaves.set(freq*MHz, amplitude=amp, phase=313.4/360.0, profile=profile_target,
                                 phase_mode=ad9910.PHASE_MODE_TRACKING,
                                 ref_time_mu=t_start)

            
            self.urukul2_ch1.set(freq*MHz, amplitude=amp, phase=305.0/360.0, profile=profile_target,
                                 phase_mode=ad9910.PHASE_MODE_TRACKING,
                                 ref_time_mu=t_start)
            
            t_on = 2*phase_set_delay+6000*ns
            
            at_mu(t_start+self.core.seconds_to_mu(t_on))

            
            self.microwaves.sw.on()
            self.urukul2_ch1.sw.on()

            with parallel:
                self.ttl12.off()
                self.ttl10.off()
                self.ttl22.off()





            at_mu(t_start+self.core.seconds_to_mu(t_on+t_pi-phase_set_delay))
            
            self.microwaves.set(freq*MHz, amplitude=amp, phase=104.5/360.0, profile=profile_target,
                                     phase_mode=ad9910.PHASE_MODE_TRACKING,
                                     ref_time_mu=t_start)

            at_mu(t_start+self.core.seconds_to_mu(t_on+2*t_pi-phase_set_delay))
            
            self.microwaves.set(freq*MHz, amplitude=amp, phase=0.0/360.0, profile=profile_target,
                                     phase_mode=ad9910.PHASE_MODE_TRACKING,
                                     ref_time_mu=t_start)


            at_mu(t_start+self.core.seconds_to_mu(t_on+3*t_pi-phase_set_delay))
            
            self.microwaves.set(freq*MHz, amplitude=amp, phase=255.5/360.0, profile=profile_target,
                                     phase_mode=ad9910.PHASE_MODE_TRACKING,
                                     ref_time_mu=t_start)

            at_mu(t_start+self.core.seconds_to_mu(t_on+4*t_pi-phase_set_delay))
            
            self.microwaves.set(freq*MHz, amplitude=amp, phase=46.6/360.0, profile=profile_target,
                                     phase_mode=ad9910.PHASE_MODE_TRACKING,
                                     ref_time_mu=t_start)
            
            # it takes 2050 ns to set the phase, thus we must start the set function at pi time- 2050 ns


            at_mu(t_start+self.core.seconds_to_mu(t_on+5*dur*us))

            with parallel:
                self.ttl12.on()
                self.ttl10.on()
                self.ttl22.on()

            
            
            self.microwaves.sw.off()
            self.urukul2_ch1.sw.off()

        if mode == 1 and pi_2_time  > 3.0:

            
            # set correct profiles
            
            profile_target = 6
            self.microwaves.cpld.set_profile(profile_target)
            self.microwaves.cpld.io_update.pulse_mu(8) # pulse IO_UPDATE to ensure profile latches

            
            self.microwaves.set_att(att*dB)
            self.urukul2_ch1.set_att(att*dB)

            phase_set_delay = 2050*ns
            #t_pi = pi_time*us
            
            t_start = now_mu() & ~0x7 # align to coarse RTIO
            
            at_mu(t_start)

            x = 313.4/360.0
            self.microwaves.set(freq*MHz, amplitude=amp, phase=313.4/360.0, profile=profile_target,
                                 phase_mode=ad9910.PHASE_MODE_TRACKING,
                                 ref_time_mu=t_start)

            
            self.urukul2_ch1.set(freq*MHz, amplitude=amp, phase=305.0/360.0, profile=profile_target,
                                 phase_mode=ad9910.PHASE_MODE_TRACKING,
                                 ref_time_mu=t_start)
            
            t_on = 2*phase_set_delay+6000*ns
            
            at_mu(t_start+self.core.seconds_to_mu(t_on))

            
            self.microwaves.sw.on()
            self.urukul2_ch1.sw.on()

            with parallel:
                self.ttl12.off()
                self.ttl10.off()
                self.ttl22.off()




            for i in range(pulses):

                at_mu(t_start+self.core.seconds_to_mu(t_on+5*i*(pi_2_time*us+5000*ns)+pi_2_time*us-phase_set_delay))
                

                    
                self.microwaves.set(freq*MHz, amplitude=amp, phase=((104.5)%360)/360.0, profile=profile_target,
                                         phase_mode=ad9910.PHASE_MODE_TRACKING,
                                         ref_time_mu=t_start)

                at_mu(t_start+self.core.seconds_to_mu(t_on+5*i*(pi_2_time*us+5000*ns)+2*pi_2_time*us-phase_set_delay))
                
                self.microwaves.set(freq*MHz, amplitude=amp, phase=((0.0)%360)/360.0, profile=profile_target,
                                         phase_mode=ad9910.PHASE_MODE_TRACKING,
                                         ref_time_mu=t_start)


                at_mu(t_start+self.core.seconds_to_mu(t_on+5*i*(pi_2_time*us+5000*ns)+3*pi_2_time*us-phase_set_delay))
                
                self.microwaves.set(freq*MHz, amplitude=amp, phase=((255.5)%360)/360.0, profile=profile_target,
                                         phase_mode=ad9910.PHASE_MODE_TRACKING,
                                         ref_time_mu=t_start)

                at_mu(t_start+self.core.seconds_to_mu(t_on+5*i*(pi_2_time*us+5000*ns)+4*pi_2_time*us-phase_set_delay))
                
                self.microwaves.set(freq*MHz, amplitude=amp, phase=((46.6)%360)/360.0, profile=profile_target,
                                         phase_mode=ad9910.PHASE_MODE_TRACKING,
                                         ref_time_mu=t_start)
                

                at_mu(t_start+self.core.seconds_to_mu(t_on+5*i*(pi_2_time*us+5000*ns)+4*pi_2_time*us))

                
                delay(200*ns)
                x=313.4/360.0
                delay(200*ns)
                
                at_mu(t_start+self.core.seconds_to_mu(t_on+5*i*(pi_2_time*us+5000*ns)+5*pi_2_time*us-phase_set_delay))

                
                
                self.microwaves.set(freq*MHz, amplitude=amp, phase=((313.4)%360)/360.0, profile=profile_target,
                                         phase_mode=ad9910.PHASE_MODE_TRACKING,
                                         ref_time_mu=t_start)
                
                at_mu(t_start+self.core.seconds_to_mu(t_on+5*i*(pi_2_time*us+5000*ns)+5*pi_2_time*us))
                
                with parallel:
                    self.ttl12.on()
                    self.ttl10.on()
                    self.ttl22.on()
                delay(4600*ns)
                with parallel:
                    self.ttl12.off()
                    self.ttl10.off()
                    self.ttl22.off()
                    


            with parallel:
                self.ttl12.off()
                self.ttl10.off()
                self.ttl22.off()

            delay(pi_2_time/2*us)
            with parallel:
                self.ttl12.off()
                self.ttl10.on()
                self.ttl22.on()
                
            with parallel:
                self.ttl12.on()
                self.ttl10.on()
                self.ttl22.on()
            
            #self.microwaves.sw.off()
            #self.urukul2_ch1.sw.off()
        

        if mode == 3 and pi_2_time  > 3.0 and pulses < 400:
            
            # set correct profiles
            
            profile_target = 6
            self.microwaves.cpld.set_profile(profile_target)
            self.microwaves.cpld.io_update.pulse_mu(8) # pulse IO_UPDATE to ensure profile latches

            
            self.microwaves.set_att(att*dB)
            self.urukul2_ch1.set_att(att*dB)

            phase_set_delay = 2050*ns
            #t_pi = pi_time*us
            
            t_start = now_mu() & ~0x7 # align to coarse RTIO
            
            at_mu(t_start)

            x = 313.4/360.0
            self.microwaves.set(freq*MHz, amplitude=amp, phase=313.4/360.0, profile=profile_target,
                                 phase_mode=ad9910.PHASE_MODE_TRACKING,
                                 ref_time_mu=t_start)

            
            self.urukul2_ch1.set(freq*MHz, amplitude=amp, phase=305.0/360.0, profile=profile_target,
                                 phase_mode=ad9910.PHASE_MODE_TRACKING,
                                 ref_time_mu=t_start)
            
            t_on = 2*phase_set_delay+6000*ns
            
            at_mu(t_start+self.core.seconds_to_mu(t_on))

            
            self.microwaves.sw.on()
            self.urukul2_ch1.sw.on()

            with parallel:
                self.ttl12.off()
                self.ttl10.off()
                self.ttl22.off()




            for i in range(pulses):

                at_mu(t_start+self.core.seconds_to_mu(t_on+5*i*(pi_2_time*us+5000*ns)+pi_2_time*us-phase_set_delay))
                

                    
                self.microwaves.set(freq*MHz, amplitude=amp, phase=((x*360.0-208.9)%360)/360.0, profile=profile_target,
                                         phase_mode=ad9910.PHASE_MODE_TRACKING,
                                         ref_time_mu=t_start)

                at_mu(t_start+self.core.seconds_to_mu(t_on+5*i*(pi_2_time*us+5000*ns)+2*pi_2_time*us-phase_set_delay))
                
                self.microwaves.set(freq*MHz, amplitude=amp, phase=((x*360.0-104.5)%360)/360.0, profile=profile_target,
                                         phase_mode=ad9910.PHASE_MODE_TRACKING,
                                         ref_time_mu=t_start)


                at_mu(t_start+self.core.seconds_to_mu(t_on+5*i*(pi_2_time*us+5000*ns)+3*pi_2_time*us-phase_set_delay))
                
                self.microwaves.set(freq*MHz, amplitude=amp, phase=((x*360.0+255.5)%360)/360.0, profile=profile_target,
                                         phase_mode=ad9910.PHASE_MODE_TRACKING,
                                         ref_time_mu=t_start)

                at_mu(t_start+self.core.seconds_to_mu(t_on+5*i*(pi_2_time*us+5000*ns)+4*pi_2_time*us-phase_set_delay))
                
                self.microwaves.set(freq*MHz, amplitude=amp, phase=((x*360.0-208.9)%360)/360.0, profile=profile_target,
                                         phase_mode=ad9910.PHASE_MODE_TRACKING,
                                         ref_time_mu=t_start)
                

                at_mu(t_start+self.core.seconds_to_mu(t_on+i*(5*pi_2_time*us+5000*ns)+4*pi_2_time*us))

                
                delay(200*ns)
                x=phases[i]
                delay(200*ns)
                
                at_mu(t_start+self.core.seconds_to_mu(t_on+5*i*(pi_2_time*us+5000*ns)+5*pi_2_time*us-phase_set_delay/2))

                
                
                self.microwaves.set(freq*MHz, amplitude=amp, phase=((x*360.0)%360)/360.0, profile=profile_target,
                                         phase_mode=ad9910.PHASE_MODE_TRACKING,
                                         ref_time_mu=t_start)
                
                at_mu(t_start+self.core.seconds_to_mu(t_on+5*i*(pi_2_time*us+5000*ns)+5*pi_2_time*us))
                
                with parallel:
                    self.ttl12.on()
                    self.ttl10.on()
                    self.ttl22.on()
                delay(4600*ns)
                with parallel:
                    self.ttl12.off()
                    self.ttl10.off()
                    self.ttl22.off()
                    

            with parallel:
                self.ttl12.on()
                self.ttl10.on()
                self.ttl22.on()
            
            #self.microwaves.sw.off()
            #self.urukul2_ch1.sw.off()
