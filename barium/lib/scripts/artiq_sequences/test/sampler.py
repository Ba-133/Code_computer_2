from artiq.experiment import *
import numpy as np
class sampler(EnvExperiment):
    def build(self):
        self.setattr_device("core")
        self.setattr_device("sampler0")
        self.n = 100
        self.samples = [0.0]*self.n
        self.total_counts = [[0]*self.n]*2

    @kernel(flags={"fast-math"})
    def run(self):
    
        self.core.reset()                       #resets core device      
        self.sampler0.init()

        self.core.break_realtime()
        for i in range(8):                                         #loops for each sampler channel 
            self.sampler0.set_gain_mu(7-i, 0)  
        voltages = [0.0]*8
        for i in range(self.n):
            delay(90*us)
            self.sampler0.sample(voltages)
            self.samples[i] = voltages[0]

    def get_counts(self):
        self.total_counts[0] = self.samples
        self.total_counts[1] = self.samples
        return self.total_counts


    def set_vals(self, keys, vals):
        pass
