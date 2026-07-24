from artiq.experiment import *
from artiq.coredevice.edge_counter import CounterOverflow
import time
import numpy as np
from artiq.coredevice import ad9910

class Ramsey(HasEnvironment):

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
        self.setattr_device("ttl3")
        self.setattr_device("ttl2")



        
    @kernel(flags={"fast-math"})
    def run(self, wait_time,dur,scan_freq, amp, att, timestamp2,ramsey_type):



        if ramsey_type == 0:        
            profile_target = 7
            self.microwaves.cpld.set_profile(profile_target)
            self.microwaves.cpld.io_update.pulse_mu(8) # pulse IO_UPDATE to ensure profile latches
            


            phase_set_delay = 2050*ns

            num_edges_2 = 0

            self.microwaves.set(scan_freq*MHz,amplitude=amp)
            self.microwaves.set_att(att*dB)

                
            #self.urukul2_ch1.set_att(scan_amp*dB)
            #self.urukul2_ch1.set((scan_freq-1)*MHz,amplitude=.526)

            self.microwaves.sw.on()
            #self.urukul2_ch1.sw.on()

            
            self.repump_AOM.sw.off()
            self.cooling_AOM.sw.off()

            delay(10*us)
                   
            self.ttl16.on()
            self.ttl17.on()
            
            self.microwaves.sw.on()
            with parallel:
                self.ttl10.off()
                self.ttl12.off()
                #self.ttl22.off()

            delay(dur*us)
            
            with parallel:
                self.ttl10.on()
                self.ttl12.on()
                #self.ttl22.on()
            self.microwaves.sw.off()

            delay(wait_time*us)

            self.microwaves.sw.on()            
            with parallel:
                self.ttl10.off()
                self.ttl12.off()
                #self.ttl22.off()



            delay(dur*us)
            
            with parallel:
                self.ttl10.on()
                self.ttl12.on()
                #self.ttl22.on()

            self.microwaves.sw.off()

        if ramsey_type == 1:        


            profile_target = 7
            self.microwaves.cpld.set_profile(profile_target)
            self.microwaves.cpld.io_update.pulse_mu(8) # pulse IO_UPDATE to ensure profile latches
            


            phase_set_delay = 2050*ns

            num_edges_2 = 0

            self.microwaves.set(scan_freq*MHz,amplitude=amp)
            self.microwaves.set_att(att*dB)

                
            #self.urukul2_ch1.set_att(scan_amp*dB)
            #self.urukul2_ch1.set((scan_freq-1)*MHz,amplitude=.526)

            self.microwaves.sw.on()
            #self.urukul2_ch1.sw.on()

            
            self.repump_AOM.sw.off()
            self.cooling_AOM.sw.off()

            delay(10*us)
                   
            self.ttl16.on()
            self.ttl17.on()
            gate_open_mu = now_mu()
            self.ttl2._set_sensitivity(1)
            t_trig_mu = 0



            while True:
                t_trig_mu = self.ttl2.timestamp_mu(gate_open_mu + self.core.seconds_to_mu(20*ms))
                if t_trig_mu < 0 or t_trig_mu >= gate_open_mu:
                    break
##
##        gate_end_mu = self.ttl2.gate_rising(20*ms)
##        t_trig_mu = self.ttl2.timestamp_mu(gate_end_mu)
##        while num_edges_2 < len(timestamp2):
##            t = self.ttl2.timestamp_mu(gate_end_mu)
##            delay(10*us)
##            if t == -1:
##                break  
##
##        if t_trig_mu < 0:
##            print('No Trigger')

            
            at_mu(self.core.get_rtio_counter_mu() + self.core.seconds_to_mu(20*us))
            self.ttl2._set_sensitivity(0)

            if t_trig_mu < 0:
                print('No Trigger')



            if t_trig_mu > 0:
                at_mu(t_trig_mu)


                delay(200*us)
                delay(wait_time*us)


                at_mu(t_trig_mu+self.core.seconds_to_mu(200*us+wait_time*us))

                self.microwaves.set(scan_freq*MHz, amplitude=.5, phase=0.0/360.0, profile=profile_target,
                                     phase_mode=ad9910.PHASE_MODE_TRACKING,
                                     ref_time_mu=t_trig_mu)

                at_mu(t_trig_mu+self.core.seconds_to_mu(200*us+wait_time*us+phase_set_delay))
             
                with sequential:
                    self.ttl10.off()
                    self.ttl12.off()
                    #self.ttl22.off()

                delay(dur*us)
                
                with sequential:
                    self.ttl10.on()
                    self.ttl12.off()
                    #self.ttl22.on()

                delay(8.33*us)
                #delay(4.165*us)

                with sequential:
                    self.ttl10.off()
                    self.ttl12.off()
                    #self.ttl22.off()

                delay(dur*2*us)
                
                with sequential:
                    self.ttl10.on()
                    self.ttl12.off()
                    #self.ttl22.on()
                    
                delay(8.33*us)
                #delay(4.165*us)

                at_mu(t_trig_mu+self.core.seconds_to_mu(200*us+wait_time*us+dur*4*us+8.33*3*us))

                self.microwaves.set(scan_freq*MHz, amplitude=.5, phase=90.0/360.0, profile=profile_target,
                                     phase_mode=ad9910.PHASE_MODE_TRACKING,
                                     ref_time_mu=t_trig_mu)

                at_mu(t_trig_mu+self.core.seconds_to_mu(200*us+wait_time*us+dur*4*us+8.33*3*us+phase_set_delay))
                
                with sequential:
                    self.ttl10.off()
                    self.ttl12.off()
                    #self.ttl22.off()

                delay(dur*us)
                
                with sequential:
                    self.ttl10.on()
                    self.ttl12.off()
                    #self.ttl22.on()


        if ramsey_type == 2:        


            profile_target = 7
            self.microwaves.cpld.set_profile(profile_target)
            self.microwaves.cpld.io_update.pulse_mu(8) # pulse IO_UPDATE to ensure profile latches
            


            phase_set_delay = 2050*ns

            num_edges_2 = 0

            self.microwaves.set(scan_freq*MHz,amplitude=amp)
            self.microwaves.set_att(att*dB)

                
            #self.urukul2_ch1.set_att(scan_amp*dB)
            #self.urukul2_ch1.set((scan_freq-1)*MHz,amplitude=.526)

            self.microwaves.sw.on()
            #self.urukul2_ch1.sw.on()

            
            self.repump_AOM.sw.off()
            self.cooling_AOM.sw.off()

            delay(10*us)
                   
            self.ttl16.on()
            self.ttl17.on()
            gate_open_mu = now_mu()
            self.ttl2._set_sensitivity(1)
            t_trig_mu = 0



            while True:
                t_trig_mu = self.ttl2.timestamp_mu(gate_open_mu + self.core.seconds_to_mu(20*ms))
                if t_trig_mu < 0 or t_trig_mu >= gate_open_mu:
                    break
##
##        gate_end_mu = self.ttl2.gate_rising(20*ms)
##        t_trig_mu = self.ttl2.timestamp_mu(gate_end_mu)
##        while num_edges_2 < len(timestamp2):
##            t = self.ttl2.timestamp_mu(gate_end_mu)
##            delay(10*us)
##            if t == -1:
##                break  
##
##        if t_trig_mu < 0:
##            print('No Trigger')

            
            at_mu(self.core.get_rtio_counter_mu() + self.core.seconds_to_mu(20*us))
            self.ttl2._set_sensitivity(0)

            if t_trig_mu < 0:
                print('No Trigger')



            if t_trig_mu > 0:
                at_mu(t_trig_mu)


                delay(200*us)


                at_mu(t_trig_mu+self.core.seconds_to_mu(200*us))

                self.microwaves.set(scan_freq*MHz, amplitude=.5, phase=0.0/360.0, profile=profile_target,
                                     phase_mode=ad9910.PHASE_MODE_TRACKING,
                                     ref_time_mu=t_trig_mu)

                at_mu(t_trig_mu+self.core.seconds_to_mu(200*us+phase_set_delay))
             
                with sequential:
                    self.ttl10.off()
                    self.ttl12.off()
                    #self.ttl22.off()

                delay(dur*us)
                
                with sequential:
                    self.ttl10.on()
                    self.ttl12.off()
                    #self.ttl22.on()

                delay(wait_time*us)


                at_mu(t_trig_mu+self.core.seconds_to_mu(200*us+wait_time*us+dur*us))

                self.microwaves.set(scan_freq*MHz, amplitude=.5, phase=90.0/360.0, profile=profile_target,
                                     phase_mode=ad9910.PHASE_MODE_TRACKING,
                                     ref_time_mu=t_trig_mu)

                at_mu(t_trig_mu+self.core.seconds_to_mu(200*us+wait_time*us+dur*us+phase_set_delay))
                
                with sequential:
                    self.ttl10.off()
                    self.ttl12.off()
                    #self.ttl22.off()

                delay(dur*us)
                
                with sequential:
                    self.ttl10.on()
                    self.ttl12.off()
                    #self.ttl22.on()

