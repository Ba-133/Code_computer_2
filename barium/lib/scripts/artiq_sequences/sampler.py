from artiq.experiment import *
from artiq.coredevice.edge_counter import CounterOverflow
import time

import numpy as np

class Sampler(EnvExperiment): 
    def build(self):
        self.setattr_device("core")
        self.setattr_device("sampler0")


            

    @kernel(flags={"fast-math"})
    def run(self):

                                 
        self.core.reset()                       #resets core device      
        self.sampler0.init()
        self.core.break_realtime()
        self.sampler0.set_gain_mu(0, 0)  

        voltages = [0.0]*8
        for i in range(self.cycles):
            delay(20*us)
            self.sampler0.sample(voltages)
            self.sd_counts[i] = voltages[0]





        
    def get_counts(self):
        self.total_counts[0] = self.dc_counts
        self.total_counts[1] = self.sd_counts
        return self.total_counts

    def get_time_tags(self):
        return self.timestamp
    
    def set_vals(self, keys, vals):
        self.p = dict(zip(keys, vals))
        self.cycles = int(self.p['Sampler.Cycles'])
        self.dc_counts = [0]*self.cycles
        self.sd_counts = [0.0]*self.cycles
        self.timestamp = [0.0]*10000
        self.total_counts = [[0]*self.cycles]*2
