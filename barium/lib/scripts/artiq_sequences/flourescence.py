from artiq.experiment import *
from artiq.coredevice.edge_counter import CounterOverflow
import time

import numpy as np

class PhotonCounterCurrent2(EnvExperiment): 
    def build(self):
        self.setattr_device("core")
        self.setattr_device("PMT")
        self.setattr_device("PMT_counter")
        self.setattr_device("core_dma")
        self.setattr_device("ttl8")

        self.counts = []
        self._num_points = 80
        self._num_loops = 10
            

    @kernel(flags={"fast-math"})
    def run(self):

                                 
##        i = 0 ;
##        
##
##        for p in range(1):
##            y=0
##            self.core.break_realtime()
##            gate_end_mu = 0
##            start = now_mu()
##
##            with self.core_dma.record("dma_seq"):
##                self.ttl8.pulse(3*us)
##                for j in range(self._num_points):
##                    self.PMT_counter.gate_rising_mu(3000)
##                    delay_mu(16)
##
##
##
##
##
##            self.core.break_realtime()
##            delay_mu(1000)
##            handle_dma_seq = self.core_dma.get_handle('dma_seq')
##            self.core.break_realtime()
##
##
##
##            try:
##                delay_mu(1000000)
##                for q in range(self._num_loops):
##                    delay_mu(1000)
##                    self.core_dma.playback_handle(handle_dma_seq)
##                
##                    for r in range(self._num_points):
##                        self.timestamp[r+q*self._num_points] = self.PMT_counter.fetch_count()
##                        delay_mu(32)
##
##                self.core.break_realtime()
##                delay(30*us)
##
##                self.core.break_realtime()
##
##            except RTIOOverflow:
##                self.core.break_realtime()
##                delay_mu(1000000)
##                print('problem!')
##                self.core.break_realtime()
        num_edges = 0
        t=0
        self.core.reset()
        self.core.break_realtime()
        for i in range(self.cycles):

            delay(50*ms)
            gate_end_mu = 0
            start = now_mu()
            with parallel:
                gate_end_mu = self.PMT.gate_rising(self.col_time * us)
                self.ttl8.pulse(3*us)
            print(i)

            delay(50*ms)
            while num_edges < len(self.timestamp):
                t = self.PMT.timestamp_mu(gate_end_mu)
                delay(1*ms)
                if t == -1:
                    break
                self.timestamp[num_edges] = self.core.mu_to_seconds(t-start)
                num_edges += 1



##
##            with parallel:
##                self.PMT_counter.gate_rising(1*us)
##                self.ttl8.pulse(3*us)
##
##                
##            for j in range(int(self.col_time)):
##                delay(10*ns)
##                self.PMT_counter.gate_rising(2*us)
##
##            for j in range(int(self.col_time)):
##                try:
##                    t = self.PMT_counter.fetch_count()
##                    self.timestamp[j] = t
##                except RTIOOverflow:
##                    continue

                
            #print(self.core.mu_to_seconds(now_mu()-start))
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
        self.cycles = int(self.p['FlourescenceDetection.Cycles'])
        self.delay_time = self.p['FlourescenceDetection.Delay_Time']
        self.col_time = self.p['FlourescenceDetection.Collection_Time']
        self.dc_counts = [0]*self.cycles
        self.sd_counts = [0]*self.cycles
        self.timestamp = [0.0]*10000
        self.total_counts = [[0]*self.cycles]*2
