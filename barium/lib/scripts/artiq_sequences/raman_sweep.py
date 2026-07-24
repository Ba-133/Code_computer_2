from artiq.experiment import *
from artiq.coredevice.edge_counter import CounterOverflow
import time

import numpy as np
import barium.lib.scripts.artiq_sequences.subsequences.doppler_cooling_2 as doppler_cooling
import barium.lib.scripts.artiq_sequences.subsequences.state_detection as state_detection
import barium.lib.scripts.artiq_sequences.subsequences.deshelving_sub as deshelving
import barium.lib.scripts.artiq_sequences.subsequences.state_prep as state_prep
import barium.lib.scripts.artiq_sequences.subsequences.raman_sideband_cooling as raman_sideband_cooling
import barium.lib.scripts.artiq_sequences.subsequences.raman as raman
import barium.lib.scripts.artiq_sequences.subsequences.cabinet_shelving as cabinet_shelving 
import barium.lib.scripts.artiq_sequences.subsequences.microwaves as microwaves 
import barium.lib.scripts.artiq_sequences.subsequences.shelving_sub as shelving_sub


class raman_sweep(EnvExperiment): 
    def build(self):
        self.setattr_device("core")
        self.dc = doppler_cooling.DopplerCooling(self)
        self.ss = cabinet_shelving.CabinetShelving(self)
        self.sd = state_detection.StateDetection(self)
        self.ds = deshelving.Deshelving(self)
        self.sp = state_prep.StatePrep(self)
        self.sbc_r = raman_sideband_cooling.RamanSidebandCooling(self)
        self.raman = raman.Raman(self)
        self.microwaves = microwaves.Microwaves(self)
        self.ss_2 = shelving_sub.Shelving(self)

        
        self.dc_counts = []
        self.sd_counts = []
        self.col_time = 100
            
    @kernel(flags={"fast-math"})
    def run(self):

        self.core.reset()
                                 
        i = 0 ;
        print('f', self.freq)

        for i in range(self.cycles):
            y=0
            x=0
            self.core.break_realtime()
            self.dc.run(self.dc_time, self.dc_cool_power,self.dc_repump_power)
            self.sp.run(self.sp_time, self.sp_sp_power,self.sp_repump_power,self.sp_use_133)
            if self.use_raman_sbc_r == 1:
                self.sbc_r.run(self.sbc_r_dur, self.sbc_r_rf_freq_scan, self.sbc_r_rf_amp_scan, self.sbc_r_rf_freq_static, self.sbc_r_rf_amp_static, self.sbc_r_sp_power, self.sbc_r_repump_power, self.sbc_r_pulsed, self.sbc_r_pulse_dur, self.sbc_r_op_dur, self.sbc_r_cycles)
            if self.type:
                self.raman.run(self.pulse_duration,self.freq, self.rf_amp_scan ,self.rf_freq_static, self.rf_amp_static)
            else:
                self.microwaves.run(self.pulse_duration,self.freq, 0.5,  self.rf_amp_scan,1.0,1,0,self.phases)
            if self.c_shelve_pulse_duration > 1.0:
                self.ss.run(self.c_shelve_pulse_duration,self.c_shelve_pulse_duration_2,self.c_shelve_pulse_duration_3,self.c_shelve_pulse_duration_4,self.c_shelve_pulse_duration_5,self.ss_dds_att)
            if self.shelve_time > .5:
                self.ss_2.run(self.shelve_time, self.shelve_power,self.shelve_repump_power)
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
        self.cycles = int(self.p['RamanSweep.Sequences_Per_Point'])
        self.pulse_duration = float(self.p['RamanSweep.Pulse_Duration'])
        self.freq = float(self.p['freq'])
        self.rf_amp_scan = int(self.p['RamanSweep.RF_Scan_Amp'])
        self.rf_amp_static = int(self.p['RamanSweep.RF_Static_Amp'])
        self.rf_freq_static = float(self.p['RamanSweep.AOM2_Frequency'])
        self.type = float(self.p['RamanSweep.Type'])

        self.dc_time = float(self.p['DopplerCooling.duration'])
        self.dc_cool_power = float(self.p['DopplerCooling.CoolingPower'])
        self.dc_repump_power = float(self.p['DopplerCooling.RepumpPower'])
        
        self.sp_time = float(self.p['StatePrep.duration'])
        self.sp_sp_power = float(self.p['StatePrep.StatePrepPower'])
        self.sp_repump_power = float(self.p['StatePrep.RepumpPower'])
        self.sp_use_133 = float(self.p['StatePrep.Use_133'])
        
        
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
        self.shelve_time = float(self.p['ShelvingSub.duration'])
        self.shelve_repump_power = float(self.p['ShelvingSub.RepumpPower'])
        self.ss_dds_att = float(self.p['E2LaserSub.DDS_att'])




        self.c_shelve_pulse_duration = float(self.p['CabinetShelving.Pulse_Duration'])
        self.c_shelve_pulse_duration_2 = float(self.p['CabinetShelving.Pulse_Duration_2'])
        self.c_shelve_pulse_duration_3 = float(self.p['CabinetShelving.Pulse_Duration_3'])
        self.c_shelve_pulse_duration_4 = float(self.p['CabinetShelving.Pulse_Duration_4'])
        self.c_shelve_pulse_duration_5 = float(self.p['CabinetShelving.Pulse_Duration_5'])


        
        self.sbc_r_dur = float(self.p['RamanSidebandCooling.Duration'])
        self.sbc_r_rf_amp_scan = float(self.p['RamanSidebandCooling.RF_Scan_Amp'])
        self.sbc_r_rf_amp_static = float(self.p['RamanSidebandCooling.RF_Static_Amp'])
        self.sbc_r_rf_freq_scan = float(self.p['RamanSidebandCooling.Scan_AOM_Frequency'])
        self.sbc_r_rf_freq_static = float(self.p['RamanSidebandCooling.Static_AOM_Frequency'])
        self.sbc_r_sp_power = float(self.p['RamanSidebandCooling.StatePrepPower'])
        self.sbc_r_repump_power = float(self.p['RamanSidebandCooling.RepumpPower'])
        self.use_raman_sbc_r = float(self.p['RamanSidebandCooling.UseSidebandCooling'])
        self.sbc_r_pulsed = float(self.p['RamanSidebandCooling.Pulsed'])
        self.sbc_r_pulse_dur = float(self.p['RamanSidebandCooling.Pulse_Duration'])
        self.sbc_r_op_dur = float(self.p['RamanSidebandCooling.OP_Duration'])
        self.sbc_r_cycles = int(self.p['RamanSidebandCooling.Pulse_Cycles'])


        
        self.dc_counts = [0]*self.cycles
        self.sd_counts = [0]*self.cycles
        self.total_counts = [[0]*self.cycles]*2
        self.phases = []


