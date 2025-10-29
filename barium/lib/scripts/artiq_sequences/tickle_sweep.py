from artiq.experiment import *
from artiq.coredevice.edge_counter import CounterOverflow
import time

import numpy as np
import barium.lib.scripts.artiq_sequences.subsequences.doppler_cooling_2 as doppler_cooling


class Tickle_Sweep(EnvExperiment): 
    def build(self):
        self.setattr_device("core")
        self.dc = doppler_cooling.DopplerCooling(self)
        self.dc_counts = []
        self.sd_counts = []
        self.col_time = 100
            
    @kernel(flags={"fast-math"})
    def run(self):

        self.core.reset()
                                 
        i = 0 ;

        
        for i in range(1):
            y=0
            x=0
            self.core.break_realtime()
            self.dc.run(self.dc_time, self.dc_cool_power,self.dc_repump_power)
            x = self.dc.fetch_count()
            delay(30*us)

            self.dc_counts[i] = x


        
    def get_counts(self):
        self.total_counts[0] = self.dc_counts
        self.total_counts[1] = self.sd_counts
        return self.total_counts

    def set_vals(self, keys, vals):
        self.p = dict(zip(keys, vals))

        self.dc_time = float(self.p['DopplerCooling.duration'])
        self.dc_cool_power = float(self.p['DopplerCooling.CoolingPower'])
        self.dc_repump_power = float(self.p['DopplerCooling.RepumpPower'])
   

        
        self.dc_counts = [0]
        self.sd_counts = [0]
        self.total_counts = [[0]]*2


