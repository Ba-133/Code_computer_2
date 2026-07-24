from artiq.experiment import *
from artiq.coredevice.edge_counter import CounterOverflow
import time

import numpy as np
import barium.lib.scripts.artiq_sequences.subsequences.doppler_cooling_2 as doppler_cooling
import barium.lib.scripts.artiq_sequences.subsequences.cabinet_shelving as cabinet_shelving 
import barium.lib.scripts.artiq_sequences.subsequences.state_detection as state_detection
import barium.lib.scripts.artiq_sequences.subsequences.deshelving_sub as deshelving
import barium.lib.scripts.artiq_sequences.subsequences.state_prep as state_prep
import barium.lib.scripts.artiq_sequences.subsequences.state_prep_138 as state_prep_138
import barium.lib.scripts.artiq_sequences.subsequences.shelving_sub as shelving_sub
import barium.lib.scripts.artiq_sequences.subsequences.protection_beam as protection
import barium.lib.scripts.artiq_sequences.subsequences.ramsey as ramsey 

class ramsey_exp(EnvExperiment): 
    def build(self):
        self.setattr_device("core")
        self.dc = doppler_cooling.DopplerCooling(self)
        self.ss = cabinet_shelving.CabinetShelving(self)
        self.sd = state_detection.StateDetection(self)
        self.ds = deshelving.Deshelving(self)
        self.sp = state_prep.StatePrep(self)
        self.sp_138 = state_prep_138.StatePrep138(self)
        self.ss_2 = shelving_sub.Shelving(self)
        self.p_cool = protection.ProtectionCool(self)
        self.ramsey = ramsey.Ramsey(self)

        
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
            #self.p_cool.run(self.dc_time, self.sp_sp_power,self.sp_repump_power,self.sp_use_133)
            self.dc.run(self.dc_time, self.dc_cool_power,self.dc_repump_power)
            self.sp.run(self.sp_time, self.sp_sp_power,self.sp_repump_power,self.sp_use_133)
##            if self.sp_use_1762:
##                self.sp_138.run(self.sp_shelve_dur,self.sp_deshelve_dur, self.sp_cycles) 
            self.ramsey.run(self.delay_time,self.pulse_duration,self.rf_freq, self.rf_amp,self.rf_att, self.timestamp2, self.type)
            #self.ss.run(self.c_shelve_pulse_duration,self.c_shelve_pulse_duration_2,self.c_shelve_pulse_duration_3,self.c_shelve_pulse_duration_4,self.c_shelve_pulse_duration_5)
            self.ss_2.run(self.shelve_time, self.shelve_power, self.shelve_repump_power)
            self.sd.run(self.sd_time, self.sd_cool_power,self.sd_repump_power, False, self.sd_cooling_freq,self.sd_detect_freq,self.sd_cooling_amp,self.sd_detect_amp,self.sd_change_freq)
            self.ds.run(self.deshelve_time, self.deshelve_power, self.deshelve_cool_power, self.deshelve_repump_power)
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

        
        self.delay_time = int(self.p['time'])
        self.cycles = int(self.p['Ramsey.Sequences_Per_Point'])
        self.pulse_duration = float(self.p['Ramsey.Pulse_Duration'])
        self.rf_freq = float(self.p['Ramsey.Frequency'])
        self.rf_amp = float(self.p['Ramsey.RF_Amp'])
        self.rf_att = float(self.p['Ramsey.RF_Att'])

        self.type = int(self.p['Ramsey.Type'])

        
        self.dc_time = float(self.p['DopplerCooling.duration'])
        self.dc_cool_power = float(self.p['DopplerCooling.CoolingPower'])
        self.dc_repump_power = float(self.p['DopplerCooling.RepumpPower'])
        
        self.sp_time = float(self.p['StatePrep.duration'])
        self.sp_sp_power = float(self.p['StatePrep.StatePrepPower'])
        self.sp_repump_power = float(self.p['StatePrep.RepumpPower'])
        self.sp_use_133 = float(self.p['StatePrep.Use_133'])

        self.sp_use_1762 = float(self.p['StatePrep138.Use_1762'])
        self.sp_shelve_dur = float(self.p['StatePrep138.Shelve_Duration'])
        self.sp_deshelve_dur = float(self.p['StatePrep138.Deshelve_Duration'])
        self.sp_cycles = float(self.p['StatePrep138.Prep_Cycles'])

        self.c_shelve_pulse_duration = float(self.p['CabinetShelving.Pulse_Duration'])
        self.c_shelve_pulse_duration_2 = float(self.p['CabinetShelving.Pulse_Duration_2'])
        self.c_shelve_pulse_duration_3 = float(self.p['CabinetShelving.Pulse_Duration_3'])
        self.c_shelve_pulse_duration_4 = float(self.p['CabinetShelving.Pulse_Duration_4'])
        self.c_shelve_pulse_duration_5 = float(self.p['CabinetShelving.Pulse_Duration_5'])


        self.shelve_power = float(self.p['ShelvingSub.ShelvePower'])
        self.shelve_time = float(self.p['ShelvingSub.duration'])
        self.shelve_repump_power = float(self.p['ShelvingSub.RepumpPower'])

         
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
        

        
        self.dc_counts = [0]*self.cycles
        self.sd_counts = [0]*self.cycles
        self.total_counts = [[0]*self.cycles]*2
        self.timestamp2 = [0.0]*1000


