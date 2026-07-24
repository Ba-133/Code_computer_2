from artiq.experiment import *
from artiq.coredevice.edge_counter import CounterOverflow
import time

import numpy as np
import barium.lib.scripts.artiq_sequences.subsequences.doppler_cooling_2 as doppler_cooling
import barium.lib.scripts.artiq_sequences.subsequences.cabinet_shelving as cabinet_shelving 
import barium.lib.scripts.artiq_sequences.subsequences.state_detection as state_detection
import barium.lib.scripts.artiq_sequences.subsequences.deshelving_sub as deshelving
import barium.lib.scripts.artiq_sequences.subsequences.state_prep as state_prep
import barium.lib.scripts.artiq_sequences.subsequences.sideband_cooling as sideband_cooling
import barium.lib.scripts.artiq_sequences.subsequences.raman as raman
import barium.lib.scripts.artiq_sequences.subsequences.raman_sideband_cooling as raman_sideband_cooling
import barium.lib.scripts.artiq_sequences.subsequences.state_prep_138 as state_prep_138
import barium.lib.scripts.artiq_sequences.subsequences.shelving_sub as shelving_sub
import barium.lib.scripts.artiq_sequences.subsequences.protection_beam as protection
import barium.lib.scripts.artiq_sequences.subsequences.microwaves as microwaves 
import barium.lib.scripts.artiq_sequences.subsequences.knill_sequence as knill 

class raman_rabi_flop(EnvExperiment): 
    def build(self):
        self.setattr_device("core")
        self.dc = doppler_cooling.DopplerCooling(self)
        self.ss = cabinet_shelving.CabinetShelving(self)
        self.sd = state_detection.StateDetection(self)
        self.ds = deshelving.Deshelving(self)
        self.sp = state_prep.StatePrep(self)
        self.sbc = sideband_cooling.SidebandCooling(self)
        self.sbc_r = raman_sideband_cooling.RamanSidebandCooling(self)
        self.raman = raman.Raman(self)
        self.sp_138 = state_prep_138.StatePrep138(self)
        self.ss_2 = shelving_sub.Shelving(self)
        self.p_cool = protection.ProtectionCool(self)
        self.microwaves = microwaves.Microwaves(self)
        self.knill = knill.KnillSequence(self)

        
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
            self.p_cool.run(self.dc_time, self.sp_sp_power,self.sp_repump_power,self.sp_use_133)
            self.dc.run(self.dc_time, self.dc_cool_power,self.dc_repump_power)
            self.sp.run(self.sp_time, self.sp_sp_power,self.sp_repump_power,self.sp_use_133)
            if self.use_raman_sbc_r == 1:
                self.sbc_r.run(self.sbc_r_dur, self.sbc_r_rf_freq_scan, self.sbc_r_rf_amp_scan, self.sbc_r_rf_freq_static, self.sbc_r_rf_amp_static, self.sbc_r_sp_power, self.sbc_r_repump_power, self.sbc_r_pulsed, self.sbc_r_pulse_dur, self.sbc_r_op_dur, self.sbc_r_cycles)
                #self.sp.run(self.sp_time, self.sp_sp_power,self.sp_repump_power)
            #if self.use_sbc == 1:
                #self.sbc.run(self.sbc_dur, self.sbc_deshelve_time, self.sbc_sbc_cycles, self.sbc_sp_cycles, self.sbc_sp_time, self.sbc_deshelve_power)
            if self.sp_use_1762:
                self.sp_138.run(self.sp_shelve_dur,self.sp_deshelve_dur, self.sp_cycles) 
            if self.wait_time > 1.0:
                delay(self.wait_time*us)
            if self.type == 1:
                self.raman.run(self.pulse_duration,self.rf_freq_scan, self.rf_amp_scan ,self.rf_freq_static, self.rf_amp_static)
            if self.type == 0:
                self.microwaves.run(self.pulse_duration,self.rf_freq_scan, self.rf_amp_scan)
            if self.type == 2:
                for j in range(self.comp_cycles):
                    self.knill.run(self.pulse_duration,self.pi_time,self.rf_freq_scan, self.rf_amp_scan)
            self.ss.run(self.c_shelve_pulse_duration,self.c_shelve_pulse_duration_2,self.c_shelve_pulse_duration_3,self.c_shelve_pulse_duration_4,self.c_shelve_pulse_duration_5)
            self.ss_2.run(self.shelve_time, self.shelve_power)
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
        self.wait_time = int(self.p['RamanRabiFlop.Wait_Time'])
        self.cycles = int(self.p['RamanRabiFlop.Sequences_Per_Point'])
        self.pulse_duration = float(self.p['time'])
        self.rf_freq_scan = float(self.p['RamanRabiFlop.Scan_AOM_Frequency'])
        self.rf_amp_scan = int(self.p['RamanRabiFlop.RF_Scan_Amp'])
        self.rf_amp_static = int(self.p['RamanRabiFlop.RF_Static_Amp'])
        self.rf_freq_static = float(self.p['RamanRabiFlop.Static_AOM_Frequency'])
        self.type = float(self.p['RamanRabiFlop.Type'])
        self.comp_cycles = int(self.p['RamanRabiFlop.CompPulseCycles'])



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
        
        self.sbc_dur = float(self.p['SidebandCooling.duration'])
        self.sbc_sp_cycles = float(self.p['SidebandCooling.StatePrepCycles'])
        self.sbc_sp_time = float(self.p['SidebandCooling.StatePrepTime'])
        self.sbc_deshelve_power = float(self.p['SidebandCooling.DeshelvingPower'])
        self.sbc_deshelve_time = float(self.p['SidebandCooling.DeshelvingTime'])
        self.use_sbc = float(self.p['SidebandCooling.UseSidebandCooling'])
        self.sbc_sbc_cycles = float(self.p['SidebandCooling.SidebandCycles'])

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


        self.pi_time = int(self.p['KnillSub.pi_time'])

        self.dc_counts = [0]*self.cycles
        self.sd_counts = [0]*self.cycles
        self.total_counts = [[0]*self.cycles]*2


