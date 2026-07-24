from artiq.experiment import *
from artiq.coredevice.edge_counter import CounterOverflow
import time
import random

import numpy as np
import barium.lib.scripts.artiq_sequences.subsequences.doppler_cooling_2 as doppler_cooling
import barium.lib.scripts.artiq_sequences.subsequences.cabinet_shelving as cabinet_shelving
import barium.lib.scripts.artiq_sequences.subsequences.cabinet_shelving_138 as cabinet_shelving_138 
import barium.lib.scripts.artiq_sequences.subsequences.state_detection as state_detection
import barium.lib.scripts.artiq_sequences.subsequences.state_detection_time_tags as state_detection_time_tags
import barium.lib.scripts.artiq_sequences.subsequences.deshelving_sub as deshelving
import barium.lib.scripts.artiq_sequences.subsequences.state_prep as state_prep
import barium.lib.scripts.artiq_sequences.subsequences.state_prep_138 as state_prep_138
import barium.lib.scripts.artiq_sequences.subsequences.shelving_sub as shelving_sub
import barium.lib.scripts.artiq_sequences.subsequences.protection_beam as protection
import barium.lib.scripts.artiq_sequences.subsequences.microwaves as microwaves 
import barium.lib.scripts.artiq_sequences.subsequences.knill_sequence as knill 
import barium.lib.scripts.artiq_sequences.subsequences.wimperis_sequence as wimperis 
import barium.lib.scripts.artiq_sequences.subsequences.cabinet_shelving_pulse_shaping as cabinet_shelving_ps 

class microwave_rabi_flop(EnvExperiment): 
    def build(self):
        self.setattr_device("core")
        self.dc = doppler_cooling.DopplerCooling(self)
        self.cs = cabinet_shelving.CabinetShelving(self)
        self.cs_138 = cabinet_shelving_138.CabinetShelving(self)
        self.ss_ps = cabinet_shelving_ps.CabinetShelvingPS(self)
        self.sd = state_detection.StateDetection(self)
        self.sd_tt = state_detection_time_tags.StateDetectionTimeTags(self)
        self.ds = deshelving.Deshelving(self)
        self.sp = state_prep.StatePrep(self)
        self.sp_138 = state_prep_138.StatePrep138(self)
        self.ss_2 = shelving_sub.Shelving(self)
        self.p_cool = protection.ProtectionCool(self)
        self.microwaves = microwaves.Microwaves(self)
        self.knill = knill.KnillSequence(self)
        self.wimperis = wimperis.WimperisSequence(self)

        
        self.dc_counts = []
        self.sd_counts = []
        self.time_tag_counts=[]
        self.col_time = 100
            
    @kernel(flags={"fast-math"})
    def run(self):
        
        self.core.reset()
                                 
        i = 0 ;
        tag_write_index = 0

        for i in range(self.cycles):

            y=0
            x=0
            self.core.break_realtime()
            #self.p_cool.run(self.dc_time, self.sp_sp_power,self.sp_repump_power,self.sp_use_133)
            self.dc.run(self.dc_time, self.dc_cool_power,self.dc_repump_power)
            self.sp.run(self.sp_time, self.sp_sp_power,self.sp_repump_power,self.sp_use_133)
##            if self.shelve_time > .5:
##                self.ss_2.run(self.shelve_time, self.shelve_power, self.shelve_repump_power)
##            if self.wait_time > 1.0:
##                delay(self.wait_time*us)
##            if self.shelve_time > .5:
##                self.ss_2.run(self.shelve_time, self.shelve_power, self.shelve_repump_power)
##            if self.c_shelve_pulse_duration > 1.0:
##                self.ss.run(self.c_shelve_pulse_duration,self.c_shelve_pulse_duration_2,self.c_shelve_pulse_duration_3,self.c_shelve_pulse_duration_4,self.c_shelve_pulse_duration_5)
            if self.type == 0:
                self.microwaves.run(self.pulse_duration,self.rf_freq, self.rf_amp, self.rf_attenuation, self.pi_2_time, self.pulse_num, self.mode, self.phases, self.exp_num)
            if self.type == 1:
                self.knill.run(self.pulse_duration,self.pi_2_time,self.rf_freq, self.rf_amp,  self.rf_attenuation, self.pulse_num, self.mode,self.phases)
            if self.type == 2:
                self.wimperis.run(self.pulse_duration,self.pi_2_time,self.rf_freq, self.rf_amp,  self.rf_attenuation, self.pulse_num, self.mode,self.phases)
            if self.wait_time > 1.0:
                delay(self.wait_time*us)

            if self.use_138 == 1:
                ## comment out 20260703
                #self.sp_138.run(self.c_shelve_pulse_duration_4,self.c_shelve_pulse_duration_5,self.sp_shelve_dur,self.sp_deshelve_dur,self.sp_cycles)
                self.sp_138.run(self.c_shelve_pulse_duration_2,self.c_shelve_pulse_duration_3,self.c_shelve_pulse_duration_4,self.sp_shelve_dur,self.sp_deshelve_dur,self.sp_cycles,self.MM_dur,self.MM_Freq, self.MM_Amp, self.MM_Att,self.MM_dur_2,self.MM_Freq_2, self.MM_Amp_2, self.MM_Att_2)
                self.cs_138.run(self.c_shelve_pulse_duration,self.c_shelve_pulse_duration_2,self.c_shelve_pulse_duration_3,self.c_shelve_pulse_duration_4,self.c_shelve_pulse_duration_5,self.ss_dds_att)
                #print("run deshelve")
                #self.ds.run(self.deshelve_time, self.deshelve_power, self.deshelve_cool_power, self.deshelve_repump_power)
                
            if self.c_shelve_pulse_duration > 1.0 and self.use_138 == 0:
##                self.cs.run(self.c_shelve_pulse_duration,self.c_shelve_pulse_duration_2,self.c_shelve_pulse_duration_3,self.c_shelve_pulse_duration_4,self.c_shelve_pulse_duration_5,self.ss_dds_att)
                self.cs.run(self.c_shelve_pulse_duration,self.c_shelve_pulse_duration_2,self.c_shelve_pulse_duration_3,self.c_shelve_pulse_duration_4,self.c_shelve_pulse_duration_5,self.ss_dds_att)
                #self.ss_ps.run(self.c_shelve_pulse_duration,self.c_shelve_pulse_duration_2,self.c_shelve_pulse_duration_3,self.c_shelve_pulse_duration_4,self.c_shelve_pulse_duration_5,self.ss_dds_att)
            if self.shelve_time > .5:
                self.ss_2.run(self.shelve_time, self.shelve_power, self.shelve_repump_power)
                
            if self.sd_time_tag:
                #self.sd_tt.set_params(self.sd_time)
                #self.sd_tt.run(self.sd_time, self.sd_cool_power,self.sd_repump_power, False, self.sd_cooling_freq,self.sd_detect_freq,self.sd_cooling_amp,self.sd_detect_amp,self.sd_change_freq)
                num_new_tags = self.sd_tt.run(
                    self.sd_time,
                    self.sd_cool_power,
                    self.sd_repump_power,
                    False,
                    self.sd_cooling_freq,
                    self.sd_detect_freq,
                    self.sd_cooling_amp,
                    self.sd_detect_amp,
                    self.sd_change_freq,
                    self.timestamp2,
                    tag_write_index
                )

                tag_write_index += num_new_tags
                self.time_tag_counts[i]=num_new_tags
                #The state detection is how many events being triggered
                self.sd_counts[i] = num_new_tags
                #print(num_new_tags)
            else:
                self.sd.run(self.sd_time, self.sd_cool_power,self.sd_repump_power, False, self.sd_cooling_freq,self.sd_detect_freq,self.sd_cooling_amp,self.sd_detect_amp,self.sd_change_freq)
            self.ds.run(self.deshelve_time, self.deshelve_power, self.deshelve_cool_power, self.deshelve_repump_power)
            if not self.sd_time_tag:
                x = self.dc.fetch_count()
                delay(30*us)
                y = self.sd.fetch_count()
                self.dc_counts[i] = x
                self.sd_counts[i] = y
            if self.sd_time_tag:
                x = self.dc.fetch_count()
                delay(30*us)
                #y = self.sd_tt.fetch_count()
                self.dc_counts[i] = x
                #self.sd_counts[i] = num_new_tags
                #self.sd_counts[i] = y
                #z = self.sd_tt.fetch_time_tags()

        self.num_time_tags = tag_write_index
        
    def get_counts(self):
        self.total_counts[0] = self.dc_counts
        self.total_counts[1] = self.sd_counts
        return self.total_counts


##    def get_time_tags(self):
##        return self.timestamp2
    def get_time_tag_array(self):
        return self.time_tag_counts    

    def get_time_tags(self):
        # This executes on the host after the kernel has completed.
        return self.timestamp2[:self.num_time_tags]

    def set_vals(self, keys, vals):
        self.p = dict(zip(keys, vals))
        self.wait_time = int(self.p['MicrowaveRabiFlop.Wait_Time'])
        self.cycles = int(self.p['MicrowaveRabiFlop.Sequences_Per_Point'])
        self.pulse_duration = float(self.p['time'])
        self.rf_freq = float(self.p['MicrowaveRabiFlop.Frequency'])
        self.rf_amp = float(self.p['microwave_amp'])
        self.rf_attenuation = int(self.p['MicrowaveRabiFlop.RF_Att'])
        self.type = float(self.p['MicrowaveRabiFlop.Type'])
        self.pulse_num = int(self.p['pulse_num'])
        self.pi_2_time = float(self.p['MicrowaveRabiFlop.Pi/2_Time'])
        self.mode = int(self.p['MicrowaveRabiFlop.Calibration_Mode'])
        use_138 = self.p['MicrowaveRabiFlop.Use_138']
        if use_138 == 'use channel 2 and 3':
            use_138 = 1
        self.use_138 = float(use_138)
        self.exp_num = float(self.p['exp_num'])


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
        self.ss_dds_att = float(self.p['E2LaserSub.DDS_att'])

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
        self.sd_time_tag = float(self.p['StateDetection.Use_Time_Tags'])



        self.MM_dur = float(self.p['MicrowavesSub.Pulse_Duration'])
        self.MM_Freq = float(self.p['MicrowavesSub.Frequency'])
        self.MM_Amp = float(self.p['MicrowavesSub.RF_Amp'])
        self.MM_Att = int(self.p['MicrowavesSub.RF_Att'])
        self.MM_dur_2 = float(self.p['MicrowavesSub.Pulse_Duration_2'])
        self.MM_Freq_2 = float(self.p['MicrowavesSub.Frequency_2'])
        self.MM_Amp_2 = float(self.p['MicrowavesSub.RF_Amp_2'])
        self.MM_Att_2 = int(self.p['MicrowavesSub.RF_Att_2'])

        
        self.deshelve_time = float(self.p['DeshelvingSub.duration'])
        self.deshelve_power = float(self.p['DeshelvingSub.DeshelvingPower'])
        self.deshelve_cool_power = float(self.p['DeshelvingSub.CoolingPower'])
        self.deshelve_repump_power = float(self.p['DeshelvingSub.RepumpPower'])
        low = 209/360
        high = 1
        self.phases = [random.uniform(low, high) for _ in range(self.pulse_num+1)]

        self.dc_counts = [0]*self.cycles
        self.sd_counts = [0]*self.cycles
        self.time_tag_counts=[0]*self.cycles
        self.total_counts = [[0]*self.cycles]*2
        self.timestamp = [0.0]*1000000
        self.timestamp2 = [0.0]*1000000

        self.max_tags_per_cycle = 50

        self.timestamp2 = [
            0.0
            for _ in range(self.cycles * self.max_tags_per_cycle)
        ]

        self.num_time_tags = 0
