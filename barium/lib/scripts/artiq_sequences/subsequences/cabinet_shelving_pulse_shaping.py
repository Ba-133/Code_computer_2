from artiq.experiment import *
from artiq.coredevice.edge_counter import CounterOverflow
import time
import numpy as np
from artiq.coredevice import ad9910
from barium.lib.scripts.artiq_sequences.subsequences.pulse_shaping import dds_pulse_shape

class CabinetShelvingPS(HasEnvironment):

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
        self.dds_to_pulse_shape = self.get_device("urukul2_ch2")
        self.dds_freq_to_set_in_ftw = self.dds_to_pulse_shape.frequency_to_ftw(80.0 * MHz)
        self.pulseshape_profile = 3
        
        self.pulseshape = dds_pulse_shape.DDSPulseShape(
            self,
            dds_target=self.dds_to_pulse_shape,

            # the DDS profile to be used (must be in [0,7])
            # note: this profile should NOT be used by other sequences etc
            #   (unless you really have to)
            ram_profile=self.pulseshape_profile,

            # the RAM start address - the AD9910 has [0, 1023] possible addresses
            ram_addr_start=0,

            # number of samples to use for the waveform
            # note: num_samples + ram_addr_start must be less than 1023
            #   (i.e. the waveform must fit in the available addresses)
            num_samples=500,

            # max amplitude the waveform should reach (must be in (0, 100), exclusive)
            # note: don't use 0 or 100, since there's some silly behavior in those cases
            # note: this can't be adjusted later on - if you really need to change the amplitude,
            #   you will need to use the attenuator
            ampl_max_pct=50,

            # the pulse shape we want to use - available ones are in pulse_shaping.PulseShapes.py
            pulse_shape="blackman",
        )

        
    @kernel(flags={"fast-math"})
    def run(self, dur,dur_2,dur_3,dur_4,dur_5,dds_att):

        self.pulseshape.sequence_initialize()
        self.dds_to_pulse_shape.set_ftw(self.dds_freq_to_set_in_ftw)
        self.dds_to_pulse_shape.set_att(dds_att * dB)
        self.dds_to_pulse_shape.set_mu(self.dds_freq_to_set_in_ftw, asf=0x2000,
                        phase_mode=ad9910.PHASE_MODE_CONTINUOUS,
                        profile=self.pulseshape_profile)

        
        time_to_scan_desired_mu = int64(dur*1000)
        time_ram_step, time_to_scan_actual_mu = self.pulseshape.calculate_time(time_to_scan_desired_mu)

        time_to_scan_desired_mu_2 = int64(dur_2*1000) 
        time_ram_step_2, time_to_scan_actual_mu_2 = self.pulseshape.calculate_time(time_to_scan_desired_mu_2)

        time_to_scan_desired_mu_3 = int64(dur_3*1000) 
        time_ram_step_3, time_to_scan_actual_mu_3 = self.pulseshape.calculate_time(time_to_scan_desired_mu_3)

        time_to_scan_desired_mu_4 = int64(dur_4*1000) 
        time_ram_step_4, time_to_scan_actual_mu_4 = self.pulseshape.calculate_time(time_to_scan_desired_mu_4)

        time_to_scan_desired_mu_5 = int64(dur_5*1000) 
        time_ram_step_5, time_to_scan_actual_mu_5 = self.pulseshape.calculate_time(time_to_scan_desired_mu_5)
        
        self.deshelving_AOM.sw.off()
        self.repump_AOM.sw.off()
        self.cooling_AOM.sw.off()
        
        delay(10*us)
        
        self.ttl16.on()
        self.ttl17.on()
        self.ttl19.off()

        delay(10*us)
        if dur > 6.0:
            with parallel:
                self.ttl4.pulse(dur*us)
                self.ttl6.pulse(dur*us)
                self.pulseshape.run(time_ram_step, time_to_scan_desired_mu, phas_pow=0x0)
                
        if dur_2 > 6.0:
            with parallel:
                self.ttl21.pulse(dur_2*us)
                self.ttl6.pulse(dur_2*us)
                self.pulseshape.run(time_ram_step_2, time_to_scan_desired_mu_2, phas_pow=0x0)

        if dur_3 > 6.0:
            with parallel:
                self.ttl20.pulse(dur_3*us)
                self.ttl6.pulse(dur_3*us)
                self.pulseshape.run(time_ram_step_3, time_to_scan_desired_mu_3, phas_pow=0x0)

        if dur_4 > 6.0:
            with parallel:
                self.ttl5.pulse(dur_4*us)
                self.ttl6.pulse(dur_4*us)
                self.pulseshape.run(time_ram_step_4, time_to_scan_desired_mu_4, phas_pow=0x0)

        if dur_5 > 6.0:
            with parallel:
                self.ttl9.pulse(dur_5*us)
                self.ttl6.pulse(dur_5*us)
                self.pulseshape.run(time_ram_step_5, time_to_scan_desired_mu_5, phas_pow=0x0)



