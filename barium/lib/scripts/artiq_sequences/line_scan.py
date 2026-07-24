from artiq.experiment import *
from artiq.coredevice.edge_counter import CounterOverflow
import time

import numpy as np
import barium.lib.scripts.artiq_sequences.subsequences.doppler_cooling_2 as doppler_cooling
import barium.lib.scripts.artiq_sequences.subsequences.line_scan as line_scan
import barium.lib.scripts.artiq_sequences.subsequences.deshelving_sub as deshelving
import barium.lib.scripts.artiq_sequences.subsequences.state_prep as state_prep
import barium.lib.scripts.artiq_sequences.subsequences.doppler_cooling as doppler_cooling_raw


class LineScan(EnvExperiment): 
    def build(self):
        self.setattr_device("core")
        self.dc = doppler_cooling.DopplerCooling(self)
        self.sd = line_scan.LineScan(self)
        self.ds = deshelving.Deshelving(self)
        self.sp = state_prep.StatePrep(self)
        self.dc_raw = doppler_cooling_raw.DopplerCooling(self)
        self.dc_counts = []
        self.sd_counts = []
        self.col_time = 100
            
    @kernel(flags={"fast-math"})
    def run(self):

        self.core.reset()
                                 
        i = 0 ;

        
        for i in range(self.cycles):
            y=0
            x=0
            self.core.break_realtime()
            self.dc.run(self.dc_time, self.dc_cool_power,self.dc_repump_power)
            #self.sp.run(self.sp_time, self.sp_sp_power,self.sp_repump_power)
            self.sd.run(self.sd_time, self.sd_cool_power,self.sd_repump_power, self.wait_dur, True)
            #self.dc_raw.run(self.dc_time, self.dc_cool_power,self.dc_repump_power)
            x = self.dc.fetch_count()
            delay(30*us)
            y = self.sd.fetch_count()
            
            self.dc_counts[i] = x
            self.sd_counts[i] = y


        
    def get_counts(self):
        self.total_counts[0] = self.dc_counts
        self.total_counts[1] = self.sd_counts
        return self.total_counts

    def set_vals(self, keys, vals):
        self.p = dict(zip(keys, vals))
        self.cycles = int(self.p['LineScan.Sequences_Per_Point'])
        self.wait_dur = int(self.p['LineScan.Wait_Duration'])
        self.dc_time = float(self.p['DopplerCooling.duration'])
        self.dc_cool_power = float(self.p['DopplerCooling.CoolingPower'])
        self.dc_repump_power = float(self.p['DopplerCooling.RepumpPower'])
        self.sp_time = float(self.p['StatePrep.duration'])
        self.sp_sp_power = float(self.p['StatePrep.StatePrepPower'])
        self.sp_repump_power = float(self.p['StatePrep.RepumpPower'])

        
        self.sd_time = float(self.p['StateDetection.duration'])
        self.sd_cool_power = float(self.p['StateDetection.CoolingPower'])
        self.sd_repump_power = float(self.p['StateDetection.RepumpPower'])
        self.sd_cooling_freq = float(self.p['StateDetection.CoolingFrequency'])
        self.sd_cooling_amp = float(self.p['StateDetection.CoolingAmplitude'])
        self.sd_detect_freq = float(self.p['StateDetection.DetectionFrequency'])
        self.sd_detect_amp = float(self.p['StateDetection.DetectionAmplitude'])
        self.sd_change_freq = float(self.p['StateDetection.ChangeFrequency'])          

        
        self.dc_counts = [0]*self.cycles
        self.sd_counts = [0]*self.cycles
        self.total_counts = [[0]*self.cycles]*2


