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

        self.n_bins = 10
        self.pmt1_counts = [0] * self.n_bins
        self.pmt2_counts = [0] * self.n_bins
        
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
        
        bin_dur = dur * us / self.n_bins

        if use_sb:
            self.repump_AOM.sw.off()
            with parallel:
                self.ttl15.off()
                self.ttl11.pulse(dur*us)
                self.PMT_counter.gate_rising(dur*us)
                self.PMT_counter_2.gate_rising(dur*us)
            self.ttl15.on()
        else:
            for i in range(self.n_bins):
                with parallel:
                    self.PMT_counter.gate_rising(bin_dur)
                    self.PMT_counter_2.gate_rising(bin_dur)

            for i in range(self.n_bins):
                self.pmt1_counts[i] = self.PMT_counter.fetch_count()
                self.pmt2_counts[i] = self.PMT_counter_2.fetch_count()

        if change_freq:
            self.cooling_AOM.set(cooling_freq*MHz, amplitude = cooling_amp)

    def set_params(self, dur):
        self.dc_duration = dur

    def get_pmt1_counts(self):
        return self.pmt1_counts

    def get_pmt2_counts(self):
        return self.pmt2_counts

    @kernel(flags={"fast-math"})
    def fetch_count(self) -> TInt32:
        """
        Convenience function so that users don't have to separately instantiate the PMT
        device object to read counts.
        """
        total = 0
        for i in range(self.n_bins):
            total += self.pmt1_counts[i]
            total += self.pmt2_counts[i]
        return total
