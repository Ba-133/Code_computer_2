from artiq.experiment import *
from artiq.coredevice.edge_counter import CounterOverflow
import time
from artiq.coredevice.core import rtio_get_counter
import numpy as np

class PhotonCorrelation(EnvExperiment): 
    def build(self):
        self.setattr_device("core")
        self.setattr_device("PMT")
        self.setattr_device("PMT_counter")
        self.setattr_device("core_dma")
        self.setattr_device("ttl3")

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

        for i in range(self.cycles):
            num_edges_temp = 0
            #self.core.reset()



            t_trig_mu = 0
            t_trig_mu_2 = 0
            gate_open_mu = now_mu()
            x  = int(self.col_time)



    ####    This is the slower more robust nadlinger

##            start = now_mu()

##            self.ttl3._set_sensitivity(1)
##            while True:
##                t_trig_mu = self.ttl3.timestamp_mu(start + self.max_wait_mu)        
##                if t_trig_mu < 0 or t_trig_mu >= start:
##                    break
##
##            at_mu(self.core.get_rtio_counter_mu() + self.slack_mu)
##            self.ttl3._set_sensitivity(0)
            

###------------implementing a faster way that does not require core.reset becuase it reads out all triggered counts manually

            
            gate_end_mu = self.ttl3.gate_rising(.1*us)
            t_trig_mu = self.ttl3.timestamp_mu(gate_end_mu)
            delay(1*us)
            while self.num_edges2 < len(self.timestamp2):
                t = self.ttl3.timestamp_mu(gate_end_mu)
                delay(10*us)
                if t == -1:
                    break        

                
            if t_trig_mu <0 :
                print('No Trigger')

            if t_trig_mu > 0:
                at_mu(t_trig_mu)
                delay(20*us)
                
                gate_end_mu_2 = self.PMT.gate_rising(self.col_time*us)
                while num_edges < len(self.timestamp):
                    t = self.PMT.timestamp_mu(gate_end_mu_2)
                    delay(20*us)
                    if t == -1:
                        break
                    self.timestamp[num_edges] = self.core.mu_to_seconds(t-t_trig_mu)
                    num_edges += 1
                    num_edges_temp += 1

        print('col_time',self.col_time)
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
        self.cycles = int(self.p['PhotonCorrelation.Cycles'])
        self.col_time = float(self.p['PhotonCorrelation.Collection_Time'])
        self.dc_counts = [0]*self.cycles
        self.sd_counts = [0]*self.cycles
        self.timestamp = [0.0]*1000000
        self.timestamp2 = [0.0]*1000
        self.total_counts = [[0]*self.cycles]*2
