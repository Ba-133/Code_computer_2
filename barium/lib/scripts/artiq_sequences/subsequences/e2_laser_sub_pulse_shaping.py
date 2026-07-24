from artiq.experiment import *
from artiq.coredevice.edge_counter import CounterOverflow
import time
import numpy as np
from artiq.coredevice import ad9910

### modified ####
from barium.lib.scripts.artiq_sequences.subsequences.pulse_shaping import dds_pulse_shape
### modified ####

class E2LaserPS(HasEnvironment):

    def build(self):
        self.setattr_device("ttl4")
        self.setattr_device("ttl6")
        self.setattr_device("ttl16")
        self.setattr_device("ttl17")
        self.setattr_device("ttl19")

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
    def run(self, dur, ds_power, dds_freq, dds_att):
##        if ds_power < 30:
##            self.deshelving_AOM.sw.on()
##            self.deshelving_AOM.set_att(ds_power*dB)
##        else:
##            self.deshelving_AOM.sw.off()


        ### modified ####
        # initialize hardware for pulseshape sequence
        self.pulseshape.sequence_initialize()
        # this is the time we're going to use for our pulse
        time_to_scan_desired_mu = int64(dur*1000) # 5us
        # configure the DDS we're going to pulse shape with (need to set frequency and attenuation)
        # note: we use set_ftw instead of set or set_mu since, when in RAM mode, the DDS ignores
        #   the frequency selected by set/set_mu, using instead the value in set_ftw.
        # todo: note about phase accumulator when not in RAM mode - will accumulate phase
        # note: this also doesn't HAVE to be set every loop - if set_ftw doesn't have to be changed every
        #   cycle, and it not changed by anyone else, we could instead set it immediately
        #   after the sequence has initialized (i.e. after self.pulseshape.initialize())
        self.dds_to_pulse_shape.set_ftw(self.dds_freq_to_set_in_ftw)
        self.dds_to_pulse_shape.set_att(dds_att * dB)
        # note: if we want the phase to be continuous/coherent, we need to set the frequency
        #   in the single-tone profile to be the same as that in the FTW register
        #   this is b/c whenever the AD9910 is not in RAM mode, it uses the single-tone profiles, and will
        #   thus accumulate phase BETWEEN pulses according to the frequency in the single-tone profile.
        self.dds_to_pulse_shape.set_mu(self.dds_freq_to_set_in_ftw, asf=0x2000,
                        phase_mode=ad9910.PHASE_MODE_CONTINUOUS,
                        profile=self.pulseshape_profile)
        # we want to calculate the ACTUAL pulse time, which can be different from the desired pulse
        #   time b/c the DDS has limited time step size
        # we also need to get the RAM timestep size, which we'll need for pulseshape.run()
        time_ram_step, time_to_scan_actual_mu = self.pulseshape.calculate_time(time_to_scan_desired_mu)
        ### modified ####







        
        self.deshelving_AOM.sw.off()
        self.repump_AOM.sw.off()
        self.cooling_AOM.sw.off()
        
        delay(10*us)
        
        self.ttl16.on()
        self.ttl17.on()
        self.ttl19.off()

        delay(10*us)
        with parallel:
            self.ttl4.pulse(dur*us)
            self.ttl6.pulse(dur*us)
            self.pulseshape.run(time_ram_step, time_to_scan_desired_mu, phas_pow=0x0)

        ### modified ####
        # clean up pulseshape sequence to leave hardware in a safe state
        self.pulseshape.sequence_cleanup()
        ### modified ####


