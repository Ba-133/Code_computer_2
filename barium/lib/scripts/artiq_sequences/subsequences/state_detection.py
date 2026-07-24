from artiq.experiment import *
from artiq.coredevice.edge_counter import CounterOverflow
import time
import numpy as np

class StateDetection(HasEnvironment):

    def build(self):
        self.setattr_device("PMT")
        self.setattr_device("PMT_2")
        self.setattr_device("ttl14")
        self.setattr_device("ttl15")
        self.setattr_device("ttl11")
        self.setattr_device("ttl16")
        self.setattr_device("ttl17")
        self.setattr_device("PMT_counter")
        self.setattr_device("PMT_counter_2")
        self.setattr_device("repump_AOM")
        self.setattr_device("cooling_AOM")
        
    @kernel(flags={"fast-math"})
    def run(self, dur, cool_power, repump_power, use_sb, cooling_freq, detect_freq, cooling_amp, detect_amp, change_freq):
        self.cooling_AOM.set_att(cool_power*dB)
        self.repump_AOM.set_att(repump_power*dB)


        if change_freq:
            self.cooling_AOM.set(detect_freq*MHz, amplitude = detect_amp)
        
        self.repump_AOM.sw.on()
        self.cooling_AOM.sw.on()

        delay(1*us)

        
        self.ttl14.off()
        self.ttl15.on()
        self.ttl17.on()
        self.ttl16.off()
        self.ttl17.off()
        
        if use_sb:
            self.repump_AOM.sw.off()
            with parallel:
                self.ttl15.off()
                self.ttl11.pulse(dur*us)
                self.PMT_counter.gate_rising(dur*us)
                self.PMT_counter_2.gate_rising(dur*us)
            self.ttl15.on()
        else:
            self.PMT_counter.gate_rising(dur*us)
            self.PMT_counter_2.gate_rising(dur*us)

        if change_freq:
            self.cooling_AOM.set(cooling_freq*MHz, amplitude = cooling_amp)

    def set_params(self, dur):
        self.dc_duration = dur


    @kernel(flags={"fast-math"})
    def fetch_count(self) -> TInt32:
        """
        Convenience function so that users don't have to separately instantiate the PMT
        device object to read counts.
        """
        y = self.PMT_counter_2.fetch_count()
        x = self.PMT_counter.fetch_count()
        return x + y
