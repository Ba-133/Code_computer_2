from artiq.experiment import *
from artiq.coredevice.edge_counter import CounterOverflow
import time
from artiq.coredevice.core import rtio_get_counter
import numpy as np
from artiq.coredevice import ad9910

class ParametricExcitation(EnvExperiment): 
    def build(self):
        self.setattr_device("core")
        self.setattr_device("PMT")
        self.setattr_device("PMT_counter")
        self.setattr_device("core_dma")
        self.setattr_device("urukul1_ch3")
        self.setattr_device("ttl16")

        self.counts = []
        self._num_points = 80
        self._num_loops = 10
        self.num_edges2 = 0
            
        self.max_wait_mu = 1
        self.slack_mu = 100000
        

    @kernel(flags={"fast-math"})
    def run(self):
        num_edges = 0
        num_edges_2 = 0
        t=0
        self.core.reset()
        self.core.break_realtime()
        gate_open_mu = 0
        ftw = self.urukul1_ch3.frequency_to_ftw(self.mod_freq * MHz)
        self.urukul1_ch3.set_att(self.mod_amp*dB)
        self.urukul1_ch3.set(self.mod_freq*MHz, amplitude=.5)

        delay(100*ms)

    

        
        for i in range(self.cycles):
            num_edges_temp = 0
            #self.core.reset()


            at_mu(now_mu())
            t_ref = now_mu()+ 8_000
            self.urukul1_ch3.set_mu(
            ftw,
            phase_mode=ad9910.PHASE_MODE_TRACKING,
            ref_time_mu=t_ref,
            )


            at_mu(t_ref)
            #self.ttl16.on()
            self.urukul1_ch3.sw.on()
            delay(10*ms)
            gate_end_mu_2 = self.PMT.gate_rising(self.col_time*us)

            delay(10*us)            
            #self.ttl16.off()
            self.urukul1_ch3.sw.off()
            while num_edges < len(self.timestamp):
                t = self.PMT.timestamp_mu(gate_end_mu_2)
                delay(20*us)
                if t == -1:
                    break
                self.timestamp[num_edges] = self.core.mu_to_seconds(t-t_ref)
                num_edges += 1
                num_edges_temp += 1
        
        
        delay(1*ms)

        x = 0
        self.sd_counts[0] = x


        
    def get_counts(self):
        self.total_counts[0] = self.dc_counts
        self.total_counts[1] = self.sd_counts
        return self.total_counts

    def get_time_tags(self):
        return self.timestamp
    
    def set_vals(self, keys, vals):
        self.p = dict(zip(keys, vals))
        self.cycles = int(self.p['ParametricExcitation.Cycles'])
        self.col_time = float(self.p['ParametricExcitation.Collection_Time'])
        self.mod_amp = float(self.p['ParametricExcitation.Modulation_Amplitude'])
        self.mod_freq = float(self.p['freq'])

        self.dc_counts = [0]*self.cycles
        self.sd_counts = [0]*self.cycles
        self.timestamp = [0.0]*50000
        self.timestamp2 = [0.0]*1000
        self.total_counts = [[0]*self.cycles]*2
