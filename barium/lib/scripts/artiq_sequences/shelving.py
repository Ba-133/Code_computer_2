from artiq.experiment import *
from artiq.coredevice.edge_counter import CounterOverflow
import time

import numpy as np
import barium.lib.scripts.artiq_sequences.subsequences.doppler_cooling_2 as doppler_cooling
import barium.lib.scripts.artiq_sequences.subsequences.shelving_sub as shelving_sub
import barium.lib.scripts.artiq_sequences.subsequences.state_detection as state_detection
import barium.lib.scripts.artiq_sequences.subsequences.deshelving_sub as deshelving
import barium.lib.scripts.artiq_sequences.subsequences.state_prep as state_prep
import barium.lib.scripts.artiq_sequences.subsequences.microwaves as microwaves 



class Shelving(EnvExperiment): 
    def build(self):
        self.setattr_device("core")
        self.dc = doppler_cooling.DopplerCooling(self)
        self.ss = shelving_sub.Shelving(self)
        self.sd = state_detection.StateDetection(self)
        self.ds = deshelving.Deshelving(self)
        self.sp = state_prep.StatePrep(self)
        self.microwaves = microwaves.Microwaves(self)
        self.dc_counts = []
        self.sd_counts = []
        self.col_time = 100
        
            
    @kernel(flags={"fast-math"})
    def run(self):

        self.core.reset()
                                 
        i = 0 ;

        delay(10*ms)

        for i in range(self.cycles):
            y=0
            x=0
            self.core.break_realtime()
            self.dc.run(self.dc_time, self.dc_cool_power,self.dc_repump_power)
            self.sp.run(self.sp_time, self.sp_sp_power,self.sp_repump_power,self.sp_use_133)
            if self.MM_dur > 0:
                self.microwaves.run(self.MM_dur,self.MM_Freq, self.MM_Amp, self.MM_Att, 1.0, 1, 0,self.phases, 0)
            self.ss.run(self.shelve_time, self.shelve_power, self.shelve_repump_power) 
            self.sd.run(self.sd_time, self.sd_cool_power,self.sd_repump_power, False, self.sd_cooling_freq,self.sd_detect_freq,self.sd_cooling_amp,self.sd_detect_amp,self.sd_change_freq)
            self.ds.run(self.deshelve_time, self.deshelve_power, self.deshelve_cool_power, self.deshelve_repump_power)
            x = self.dc.fetch_count()
            delay(1*ms)
            y = self.sd.fetch_count()

            self.dc_counts[i] = x
            self.sd_counts[i] = y


        
    def get_counts(self):
        self.total_counts[0] = self.dc_counts
        self.total_counts[1] = self.sd_counts
        return self.total_counts

    def set_vals(self, keys, vals):
        self.p = dict(zip(keys, vals))
        self.cycles = int(self.p['Shelving.cycles'])
        self.dc_time = float(self.p['DopplerCooling.duration'])
        self.dc_cool_power = float(self.p['DopplerCooling.CoolingPower'])
        self.dc_repump_power = float(self.p['DopplerCooling.RepumpPower'])

        
        self.sp_time = float(self.p['StatePrep.duration'])
        self.sp_sp_power = float(self.p['StatePrep.StatePrepPower'])
        self.sp_repump_power = float(self.p['StatePrep.RepumpPower'])
        self.sp_use_133 = float(self.p['StatePrep.Use_133'])

        self.MM_dur = float(self.p['MicrowavesSub.Pulse_Duration'])
        self.MM_Freq = float(self.p['MicrowavesSub.Frequency'])
        self.MM_Amp = float(self.p['MicrowavesSub.RF_Amp'])
        self.MM_Att = int(self.p['MicrowavesSub.RF_Att'])
        
        
        self.sd_time = float(self.p['StateDetection.duration'])
        self.sd_cool_power = float(self.p['StateDetection.CoolingPower'])
        self.sd_repump_power = float(self.p['StateDetection.RepumpPower'])
        self.sd_cooling_freq = float(self.p['StateDetection.CoolingFrequency'])
        self.sd_cooling_amp = float(self.p['StateDetection.CoolingAmplitude'])
        self.sd_detect_freq = float(self.p['StateDetection.DetectionFrequency'])
        self.sd_detect_amp = float(self.p['StateDetection.DetectionAmplitude'])
        self.sd_change_freq = float(self.p['StateDetection.ChangeFrequency'])



        
        self.deshelve_time = float(self.p['DeshelvingSub.duration'])
        self.deshelve_power = float(self.p['DeshelvingSub.DeshelvingPower'])
        self.deshelve_cool_power = float(self.p['DeshelvingSub.CoolingPower'])
        self.deshelve_repump_power = float(self.p['DeshelvingSub.RepumpPower'])
        
        self.shelve_power = float(self.p['ShelvingSub.ShelvePower'])
        self.shelve_repump_power = float(self.p['ShelvingSub.RepumpPower'])
        self.shelve_time = float(self.p['time'])
        self.dc_counts = [0]*self.cycles
        self.sd_counts = [0]*self.cycles
        self.total_counts = [[0]*self.cycles]*2
        self.phases = []

