from artiq.experiment import *
from artiq.coredevice.edge_counter import CounterOverflow
import time
import numpy as np

class LineScan(HasEnvironment):

    def build(self):
        self.setattr_device("PMT")
        self.setattr_device("PMT_2")
        self.setattr_device("ttl14")
        self.setattr_device("ttl11")
        self.setattr_device("PMT_counter")
        self.setattr_device("PMT_counter_2")
        self.setattr_device("repump_AOM")
        self.setattr_device("cooling_AOM")
        
    @kernel(flags={"fast-math"})
    def run(self, dur, cool_power, repump_power, wait_dur, use_sb = False):
        self.cooling_AOM.set_att(cool_power*dB)
        self.repump_AOM.set_att(repump_power*dB)
        if use_sb:
            with sequential:
                self.ttl14.on()
                delay(wait_dur*us)
                with parallel:
                    self.cooling_AOM.sw.on()
                    self.ttl11.pulse(dur*us)
                    self.PMT_counter.gate_rising(dur*us)
                    self.PMT_counter_2.gate_rising(dur*us)

                self.ttl14.off()
        else:
            self.PMT_counter.gate_rising(dur*us)
            self.PMT_counter_2.gate_rising(dur*us)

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
