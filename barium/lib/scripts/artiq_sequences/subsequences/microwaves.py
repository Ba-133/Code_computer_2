from artiq.experiment import *
from artiq.coredevice.edge_counter import CounterOverflow
import time
import numpy as np
from artiq.coredevice import ad9910
import random
from barium.lib.scripts.artiq_sequences.subsequences.pulse_shaping import dds_pulse_shape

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
        #self.dds_freq_to_set_in_ftw = self.microwaves.frequency_to_ftw(80.0 * MHz)
##        self.pulseshape_profile = 3
##        self.pulseshape = dds_pulse_shape.DDSPulseShape(
##            self,
##            dds_target=self.microwaves,
##
##            # the DDS profile to be used (must be in [0,7])
##            # note: this profile should NOT be used by other sequences etc
##            #   (unless you really have to)
##            ram_profile=self.pulseshape_profile,
##
##            # the RAM start address - the AD9910 has [0, 1023] possible addresses
##            ram_addr_start=0,
##
##            # number of samples to use for the waveform
##            # note: num_samples + ram_addr_start must be less than 1023
##            #   (i.e. the waveform must fit in the available addresses)
##            num_samples=500,
##
##            # max amplitude the waveform should reach (must be in (0, 100), exclusive)
##            # note: don't use 0 or 100, since there's some silly behavior in those cases
##            # note: this can't be adjusted later on - if you really need to change the amplitude,
##            #   you will need to use the attenuator
##            ampl_max_pct=50,
##
##            # the pulse shape we want to use - available ones are in pulse_shaping.PulseShapes.py
##            pulse_shape="blackman",
##        )
        
    @kernel(flags={"fast-math"})
    def run(self, dur, freq, amp, att, pi_2_time, pulses, mode, phases,exp_num):
        
        if mode == 0 and dur > 3.0:

            profile_target = 7
            self.microwaves.cpld.set_profile(profile_target)
            self.microwaves.cpld.io_update.pulse_mu(8) # pulse IO_UPDATE to ensure profile latches
            
            self.microwaves.set_att(att*dB)
            self.microwaves.set(freq*MHz,amplitude=amp)
            #self.urukul2_ch1.sw.on()

##            self.urukul2_ch1.set_att(att*dB)
##            self.urukul2_ch1.set((freq-1)*MHz,amplitude=.47)

            self.microwaves.sw.on()

            with parallel:
                #self.ttl22.off()
                self.ttl12.off()
                self.ttl10.off()
            delay(dur*us)
            with parallel:
                self.ttl12.on()
                self.ttl10.on()
                #self.ttl22.on()
            self.microwaves.sw.off()


##        if mode == 1 and pi_2_time > 3.0:
##
##            profile_target = 7
##            self.microwaves.cpld.set_profile(profile_target)
##            self.microwaves.cpld.io_update.pulse_mu(8) # pulse IO_UPDATE to ensure profile latches
##            
##            self.microwaves.set_att(att*dB)
##            self.microwaves.set(freq*MHz,amplitude=amp)
##
##
##            
####            self.microwaves.set(freq*MHz, amplitude=amp, phase=0.0/360.0, profile=profile_target,
####                                 phase_mode=ad9910.PHASE_MODE_TRACKING,
####                                 ref_time_mu=t_start)
####
####            self.urukul2_ch1.set((freq-1)*MHz, amplitude=.47, phase=210.0/360.0, profile=profile_target,
####                                 phase_mode=ad9910.PHASE_MODE_TRACKING,
####                                 ref_time_mu=t_start)
##
##
##            
##
##            
##            self.microwaves.sw.on()
##            #self.urukul2_ch1.sw.on()
##
##            
##            for i in range(pulses):
##                
##                with parallel:
##                    self.ttl12.off()
##                    self.ttl10.off()
##                    self.ttl22.off()
##
##                delay(pi_2_time*us)
##                with parallel:
##                    self.ttl12.off()
##                    self.ttl10.on()
##                    self.ttl22.on()
##                delay(100*us)
##
##
##            with parallel:
##                self.ttl12.off()
##                self.ttl10.on()
##                self.ttl22.on()

                
        if mode == 1 and pi_2_time > 3.0:

            profile_target = 7
            self.microwaves.cpld.set_profile(profile_target)
            self.microwaves.cpld.io_update.pulse_mu(8) # pulse IO_UPDATE to ensure profile latches
            
            self.microwaves.set_att(att*dB)
            #self.urukul2_ch1.set_att(att*dB)
            #self.microwaves.sw.on()

            phase_set_delay = 2050*ns
                        
            t_start = now_mu() & ~0x7 # align to coarse RTIO
            at_mu(t_start)
            
            self.microwaves.set(freq*MHz, amplitude=amp, phase=0.0/360.0, profile=profile_target,
                                 phase_mode=ad9910.PHASE_MODE_TRACKING,
                                 ref_time_mu=t_start)

##            self.urukul2_ch1.set((freq-1)*MHz, amplitude=.47, phase=210.0/360.0, profile=profile_target,
##                                 phase_mode=ad9910.PHASE_MODE_TRACKING,
##                                 ref_time_mu=t_start)


            t_on = 2*phase_set_delay+6000*ns
            
            at_mu(t_start+self.core.seconds_to_mu(t_on))

            
            self.microwaves.sw.on()
            #self.urukul2_ch1.sw.on()

            
            for i in range(pulses):
                at_mu(t_start+self.core.seconds_to_mu(t_on+(i+1)*(pi_2_time*us+20000*ns)))
                x=0.0
                at_mu(t_start+self.core.seconds_to_mu(t_on+(i+1)*(pi_2_time*us+20000*ns)-phase_set_delay))
        
                self.microwaves.set(freq*MHz, amplitude=amp, phase=x, profile=profile_target,
                                 phase_mode=ad9910.PHASE_MODE_TRACKING,
                                 ref_time_mu=t_start)
                
                at_mu(t_start+self.core.seconds_to_mu(t_on+(i+1)*(pi_2_time*us+20000*ns)))

                with parallel:
                    self.ttl12.off()
                    self.ttl10.off()
                    #self.ttl22.off()

                delay(pi_2_time*us)
                with parallel:
                    self.ttl12.on()
                    self.ttl10.on()
                    #self.ttl22.on()
                    
            at_mu(t_start+self.core.seconds_to_mu(t_on+(pulses+1)*(pi_2_time*us+20000*ns)))
            x=0.0
            at_mu(t_start+self.core.seconds_to_mu(t_on+(pulses+1)*(pi_2_time*us+20000*ns)-phase_set_delay))
    
            self.microwaves.set(freq*MHz, amplitude=amp, phase=x, profile=profile_target,
                             phase_mode=ad9910.PHASE_MODE_TRACKING,
                             ref_time_mu=t_start)
            
            at_mu(t_start+self.core.seconds_to_mu(t_on+(pulses+1)*(pi_2_time*us+20000*ns)))

            

            with parallel:
                self.ttl12.off()
                self.ttl10.off()
                #self.ttl22.off()

            delay(pi_2_time/2*us)
            with parallel:
                self.ttl12.on()
                self.ttl10.on()
                #self.ttl22.on()



            with parallel:
                self.ttl12.on()
                self.ttl10.on()
                #self.ttl22.on()
            self.microwaves.sw.off()
                


                


        if mode == 2 and pi_2_time > 3.0 and pulses < 6000:
            
            profile_target = 6
            self.microwaves.cpld.set_profile(profile_target)
            self.microwaves.cpld.io_update.pulse_mu(8) # pulse IO_UPDATE to ensure profile latches
            
            self.microwaves.set_att(att*dB)
            #self.urukul2_ch1.set_att(att*dB)

            phase_set_delay = 2050*ns
                        
            t_start = now_mu() & ~0x7 # align to coarse RTIO
            at_mu(t_start)
            
            self.microwaves.set(freq*MHz, amplitude=amp, phase=0.0/360.0, profile=profile_target,
                                 phase_mode=ad9910.PHASE_MODE_TRACKING,
                                 ref_time_mu=t_start)

            #self.urukul2_ch1.set((freq-1)*MHz, amplitude=.47, phase=0.0/360.0, profile=profile_target,
             #                    phase_mode=ad9910.PHASE_MODE_TRACKING,
              #                   ref_time_mu=t_start)


            t_on = 2*phase_set_delay+6000*ns
            
            at_mu(t_start+self.core.seconds_to_mu(t_on))

            
            self.microwaves.sw.on()
            #self.urukul2_ch1.sw.on()

            
            for i in range(pulses):

                at_mu(t_start+self.core.seconds_to_mu(t_on+(i+1)*(pi_2_time*us+20000*ns)-phase_set_delay))
        
                self.microwaves.set(freq*MHz, amplitude=amp, phase=180.0*(i%2)/360.0, profile=profile_target,
                                 phase_mode=ad9910.PHASE_MODE_TRACKING,
                                 ref_time_mu=t_start)
                
                at_mu(t_start+self.core.seconds_to_mu(t_on+(i+1)*(pi_2_time*us+20000*ns)))
                with parallel:
                    self.ttl12.off()
                    self.ttl10.off()
                    self.ttl22.off()

                delay(pi_2_time*us)
                with parallel:
                    self.ttl12.off()
                    self.ttl10.on()
                    self.ttl22.on()

            at_mu(t_start+self.core.seconds_to_mu(t_on+(pulses+1)*(pi_2_time*us+20000*ns)-phase_set_delay))
    
            self.microwaves.set(freq*MHz, amplitude=amp, phase=180.0*(pulses%2)/360.0, profile=profile_target,
                             phase_mode=ad9910.PHASE_MODE_TRACKING,
                             ref_time_mu=t_start)
            
            at_mu(t_start+self.core.seconds_to_mu(t_on+(pulses+1)*(pi_2_time*us+20000*ns)))
            with parallel:
                self.ttl12.off()
                self.ttl10.off()
                self.ttl22.off()

            delay(pi_2_time*us)
            
            with parallel:
                self.ttl12.off()
                self.ttl10.on()
                self.ttl22.on()

            delay(2*us)

            with parallel:
                self.ttl12.off()
                self.ttl10.on()
                self.ttl22.on()
                    
            self.microwaves.sw.off()
            #self.urukul2_ch1.sw.off()
            
        if mode == 3 and dur > 3.0:
            
            profile_target = 6
            self.microwaves.cpld.set_profile(profile_target)
            self.microwaves.cpld.io_update.pulse_mu(8) # pulse IO_UPDATE to ensure profile latches
            
            self.microwaves.set_att(att*dB)
            #self.urukul2_ch1.set_att(att*dB)
            self.microwaves.sw.on()

            phase_set_delay = 2050*ns
                        
            t_start = now_mu() & ~0x7 # align to coarse RTIO
            at_mu(t_start)
            
            self.microwaves.set(freq*MHz, amplitude=amp, phase=0.0/360.0, profile=profile_target,
                                 phase_mode=ad9910.PHASE_MODE_TRACKING,
                                 ref_time_mu=t_start)
##
##            self.urukul2_ch1.set((freq-1)*MHz, amplitude=.47, phase=210.0/360.0, profile=profile_target,
##                                 phase_mode=ad9910.PHASE_MODE_TRACKING,
##                                 ref_time_mu=t_start)


            t_on = 2*phase_set_delay+6000*ns
            
            at_mu(t_start+self.core.seconds_to_mu(t_on))

            
            #self.microwaves.sw.on()
            #self.urukul2_ch1.sw.on()

            
            for i in range(pulses):
                at_mu(t_start+self.core.seconds_to_mu(t_on+(i+1)*(pi_2_time*us+10000*ns)))
                x=phases[i]
                at_mu(t_start+self.core.seconds_to_mu(t_on+(i+1)*(pi_2_time*us+10000*ns)-phase_set_delay))
        
                self.microwaves.set(freq*MHz, amplitude=amp, phase=x, profile=profile_target,
                                 phase_mode=ad9910.PHASE_MODE_TRACKING,
                                 ref_time_mu=t_start)
                
                at_mu(t_start+self.core.seconds_to_mu(t_on+(i+1)*(pi_2_time*us+10000*ns)))
                
                with parallel:
                    self.ttl12.off()
                    self.ttl10.off()
                    #self.ttl22.off()

                delay(pi_2_time*us)
                with parallel:
                    self.ttl12.on()
                    self.ttl10.on()
                    #self.ttl22.on()


            with parallel:
                self.ttl12.on()
                self.ttl10.on()
                #self.ttl22.on()

##
            self.microwaves.sw.off()
            self.urukul2_ch1.sw.off()


        if mode == 4 and dur > 3.0:

            if exp_num % 2 == 1:
                profile_target = 7
                self.microwaves.cpld.set_profile(profile_target)
                self.microwaves.cpld.io_update.pulse_mu(8) # pulse IO_UPDATE to ensure profile latches
                
                self.microwaves.set_att(att*dB)
                self.microwaves.set(freq*MHz,amplitude=amp)
                #self.urukul2_ch1.sw.on()

    ##            self.urukul2_ch1.set_att(att*dB)
    ##            self.urukul2_ch1.set((freq-1)*MHz,amplitude=.47)

                self.microwaves.sw.on()

                with parallel:
                    #self.ttl22.off()
                    self.ttl12.off()
                    self.ttl10.off()
                delay(dur*us)
                with parallel:
                    self.ttl12.on()
                    self.ttl10.on()
                    #self.ttl22.on()
                self.microwaves.sw.off()
            else:
                pass

            
##        if mode == 4 and pi_2_time > 3.0 and pulses < 6000:
##            dds_freq_to_set_in_ftw = self.microwaves.frequency_to_ftw(freq * MHz)
##            self.pulseshape.sequence_initialize()
##            self.microwaves.set_ftw(dds_freq_to_set_in_ftw)
##            self.microwaves.set_att(att * dB)
##            self.microwaves.set_mu(dds_freq_to_set_in_ftw, asf=0x2000,
##                            phase_mode=ad9910.PHASE_MODE_TRACKING,
##                            profile=self.pulseshape_profile)
##
##
##
##            time_to_scan_desired_mu = int64(dur*1000)
##            time_ram_step, time_to_scan_actual_mu = self.pulseshape.calculate_time(time_to_scan_desired_mu)
##
##
##            with sequential:
##                self.ttl22.off()
##                self.ttl12.off()
##                self.ttl10.off()
##                self.pulseshape.run(time_ram_step, time_to_scan_desired_mu, phas_pow=0x0)
##
##            #delay(dur*us)
##            with sequential:
##                self.ttl12.off()
##                self.ttl10.on()
##                self.ttl22.on()
##
##
##
##        if mode == 5 and pi_2_time > 3.0 and pulses < 6000:
##
##            slack = 35000
##            dds_freq_to_set_in_ftw = self.microwaves.frequency_to_ftw(freq * MHz)
##            self.pulseshape.sequence_initialize()
##            self.microwaves.set_ftw(dds_freq_to_set_in_ftw)
##            self.microwaves.set_att(att * dB)
##            self.microwaves.set_mu(dds_freq_to_set_in_ftw, asf=0x2000,
##                            phase_mode=ad9910.PHASE_MODE_TRACKING,
##                            profile=self.pulseshape_profile)
##
##
##
##            time_to_scan_desired_mu = self.core.seconds_to_mu(pi_2_time*us)
##            time_ram_step, time_to_scan_actual_mu = self.pulseshape.calculate_time(time_to_scan_desired_mu)
##            time_pulse_actual_mu = self.pulseshape.configure_train(time_to_scan_desired_mu)
##
##            profile_target = self.pulseshape_profile
##            self.microwaves.cpld.set_profile(profile_target)
##            self.microwaves.cpld.io_update.pulse_mu(8) # pulse IO_UPDATE to ensure profile latches
##            
##            self.microwaves.set_att(att*dB)
##            self.urukul2_ch1.set_att(att*dB)
##
##            phase_set_delay = 2050*ns
##                        
##            t_start = now_mu() & ~0x7 # align to coarse RTIO
##            at_mu(t_start)
##            
##            self.microwaves.set(freq*MHz, amplitude=amp, phase=0.0/360.0, profile=profile_target,
##                                 phase_mode=ad9910.PHASE_MODE_TRACKING,
##                                 ref_time_mu=t_start)
####
##            self.urukul2_ch1.set((freq)*MHz, amplitude=.47, phase=210.0/360.0, profile=profile_target,
##                                 phase_mode=ad9910.PHASE_MODE_TRACKING,
##                                 ref_time_mu=t_start)
####
####
##            t_on = 2*phase_set_delay+6000*ns
##            
##            at_mu(t_start+self.core.seconds_to_mu(t_on))
##
####            
##            #self.microwaves.sw.on()
##            self.urukul2_ch1.sw.on()
####
##            
##            for i in range(pulses):
##                at_mu(t_start+self.core.seconds_to_mu(t_on+(i+1)*(pi_2_time*us+slack*ns)))
##                x=0.0
##                phas_pow = int((0.0/360.0) * 65536) & 0xFFFF   # if phases[] in degrees
##                at_mu(t_start+self.core.seconds_to_mu(t_on+(i+1)*(pi_2_time*us+slack*ns)-phase_set_delay))
##        
####                self.microwaves.set(freq*MHz, amplitude=amp, phase=x, profile=profile_target,
####                                 phase_mode=ad9910.PHASE_MODE_TRACKING,
####                                 ref_time_mu=t_start)
####                
##                at_mu(t_start+self.core.seconds_to_mu(t_on+(i+1)*(pi_2_time*us+slack*ns)))
##                delay(2*us)
##
##                with parallel:
##                    self.ttl12.off()
##                    self.ttl10.off()
##                    self.ttl22.off()
##                    self.pulseshape.run(time_ram_step, time_to_scan_desired_mu, phas_pow=phas_pow)
##                delay(2*us)
##                #delay(pi_2_time*us)
##                with parallel:
##                    self.ttl12.off()
##                    self.ttl10.on()
##                    self.ttl22.on()
##
##
##
##            with parallel:
##                self.ttl12.off()
##                self.ttl10.on()
##                self.ttl22.on()
##
##
##
##
##
##
##
##        if mode == 6 and pi_2_time > 3.0 and pulses < 6000:
##
##            slack = 3500
##            dds_freq_to_set_in_ftw = self.microwaves.frequency_to_ftw(freq * MHz)
##            self.pulseshape.sequence_initialize()
##            self.microwaves.set_ftw(dds_freq_to_set_in_ftw)
##            self.microwaves.set_att(att * dB)
##            self.microwaves.set_mu(dds_freq_to_set_in_ftw, asf=0x2000,
##                            phase_mode=ad9910.PHASE_MODE_TRACKING,
##                            profile=self.pulseshape_profile)
##
##
##
##            time_to_scan_desired_mu = int64(pi_2_time*1000)
##            time_ram_step, time_to_scan_actual_mu = self.pulseshape.calculate_time(time_to_scan_desired_mu)
##            
##            profile_target = self.pulseshape_profile
##            self.microwaves.cpld.set_profile(profile_target)
##            self.microwaves.cpld.io_update.pulse_mu(8) # pulse IO_UPDATE to ensure profile latches
##            
##            self.microwaves.set_att(att*dB)
##            #self.urukul2_ch1.set_att(att*dB)
##
##            phase_set_delay = 2050*ns
##                        
##            t_start = now_mu() & ~0x7 # align to coarse RTIO
##            at_mu(t_start)
##            
##            self.microwaves.set(freq*MHz, amplitude=amp, phase=0.0/360.0, profile=profile_target,
##                                 phase_mode=ad9910.PHASE_MODE_TRACKING,
##                                 ref_time_mu=t_start)
####
######            self.urukul2_ch1.set((freq-1)*MHz, amplitude=.47, phase=210.0/360.0, profile=profile_target,
######                                 phase_mode=ad9910.PHASE_MODE_TRACKING,
######                                 ref_time_mu=t_start)
####
####
##            t_on = 2*phase_set_delay+6000*ns
##            
##            #at_mu(t_start+self.core.seconds_to_mu(t_on))
##
####            
##            #self.microwaves.sw.on()
####            #self.urukul2_ch1.sw.on()
####
##            
##            for i in range(pulses):
##                at_mu(t_start+self.core.seconds_to_mu(t_on+(i+1)*(pi_2_time*us+slack*ns)))
##                x=phases[i]
##                at_mu(t_start+self.core.seconds_to_mu(t_on+(i+1)*(pi_2_time*us+slack*ns)-phase_set_delay))
##        
##                self.microwaves.set(freq*MHz, amplitude=amp, phase=x, profile=profile_target,
##                                 phase_mode=ad9910.PHASE_MODE_TRACKING,
##                                 ref_time_mu=t_start)
####                
##                at_mu(t_start+self.core.seconds_to_mu(t_on+(i+1)*(pi_2_time*us+slack*ns)))
##                delay(2*us)
##
##                with parallel:
##                    self.ttl12.off()
##                    self.ttl10.off()
##                    self.ttl22.off()
##                self.pulseshape.run(time_ram_step, time_to_scan_desired_mu, phas_pow=0x0)
##                delay(2*us)
##                #delay(pi_2_time*us)
##                with parallel:
##                    self.ttl12.off()
##                    self.ttl10.on()
##                    self.ttl22.on()
##
##
##
##            with parallel:
##                self.ttl12.off()
##                self.ttl10.on()
##                self.ttl22.on() 
