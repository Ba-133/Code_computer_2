import labrad
from twisted.internet.defer import inlineCallbacks, returnValue
from common.lib.servers.script_scanner.experiment import experiment
from barium.lib.scripts.artiq_sequences.sequence_parameters.Raman import Raman as main_sequence

from labrad.units import WithUnit
import numpy as np
from config.multiplexerclient_config import multiplexer_config
import time
import socket
import os
import datetime as datetime
import ctypes

class microwave_rabi_flop(experiment):

    name = 'Microwave Rabi Flop'
    exp_parameters = [('MicrowaveRabiFlop', 'Sequences_Per_Point'),
                      ('MicrowaveRabiFlop', 'Start_Time'),
                      ('MicrowaveRabiFlop', 'Stop_Time'),
                      ('MicrowaveRabiFlop', 'Time_Step'),
                      ('MicrowaveRabiFlop', 'RF_Amp'),
                      ('MicrowaveRabiFlop', 'RF_Att'),
                      ('MicrowaveRabiFlop', 'Frequency'),
                      ('MicrowaveRabiFlop', 'Mode'),
                      ('MicrowaveRabiFlop', 'Wait_Time'),
                      ('MicrowaveRabiFlop', 'Type'),
                      ('MicrowaveRabiFlop', 'Pulse_Cycles'),
                      ('MicrowaveRabiFlop', 'Cycles_Step'),
                      ('MicrowaveRabiFlop', 'Cycles_Stop'),
                      ('MicrowaveRabiFlop', 'Pi/2_Time'),
                      ('MicrowaveRabiFlop', 'Calibration_Mode'),
                      ('MicrowaveRabiFlop', 'AutoCalibrate'),
                      ('MicrowaveRabiFlop', 'AutoRFCalibrate'),
                      ('MicrowaveRabiFlop', 'AutoRFCal_gain'),
                      ('MicrowaveRabiFlop', 'AutoRFCal_step'),
                      ('MicrowaveRabiFlop', 'Use_138')
                      ]

    try:
        exp_parameters.extend(main_sequence.all_required_parameters())
    except:
        pass

    @classmethod
    def all_required_parameters(cls):
        return cls.exp_parameters


    def initialize(self, cxn, context, ident):

        self.ident = ident
        self.wm_p = multiplexer_config.info
        self.cxn = labrad.connect(name = 'RamanGates')
        self.password = os.environ['LABRADPASSWORD']
        self.flexo =  labrad.connect('flexo', name = socket.gethostname() + 'srs', password=self.password)
        self.cavity_comp =  labrad.connect('10.97.111.237', name = socket.gethostname() + 'srs', password=self.password)


        self.time_tags = []

        
        self.artiq = self.cxn.artiq_server
        self.srs = self.flexo.srs_server
        self.windfreak = self.cxn.windfreak_server3
        self.windfreak2 = self.cxn.windfreak_server4
        self.cavity = self.cavity_comp.cavity_lock_server
        
        #self.spec_analyzer = self.cavity_comp.keysight_exa_peak_server
        #self.spec_analyzer.select_device()

        self.power_meter = self.cavity_comp.hp_438a_power_meter_server
        self.power_meter.select_device()
        
        self.grapher = self.cxn.real_simple_grapher
        self.dv = self.cxn.data_vault
        self.pv = self.cxn.parametervault
        # Define variables to be used
        self.p = self.parameters
        if self.p['MicrowaveRabiFlop.Use_138'] == 'use channel 2 and 3':
            self.p['MicrowaveRabiFlop.Use_138'] = '1'
        self.cycles = self.p['MicrowaveRabiFlop.Sequences_Per_Point']
        self.pulses = int(self.p['MicrowaveRabiFlop.Pulse_Cycles'])
        self.pulse_stop = int(self.p['MicrowaveRabiFlop.Cycles_Stop'])
        self.pulse_step = int(self.p['MicrowaveRabiFlop.Cycles_Step'])

        
        self.start_time = self.p['MicrowaveRabiFlop.Start_Time']
        self.stop_time = self.p['MicrowaveRabiFlop.Stop_Time']
        self.step_time = self.p['MicrowaveRabiFlop.Time_Step']

        self.mode = self.p['MicrowaveRabiFlop.Mode']
        self.type = self.p['MicrowaveRabiFlop.Type']
        self.calibration_mode = self.p['MicrowaveRabiFlop.Calibration_Mode']
        
        if self.type == 'Normal':
            self.p['MicrowaveRabiFlop.Type'] = "0"
        elif self.type == 'Knill':
            self.p['MicrowaveRabiFlop.Type'] = "1"
        elif self.type == "Wimperis":
            self.p['MicrowaveRabiFlop.Type'] = "2"



        if self.calibration_mode == 'Normal':
            self.p['MicrowaveRabiFlop.Calibration_Mode'] = "0"
        elif self.calibration_mode == 'Amplitude':
            self.p['MicrowaveRabiFlop.Calibration_Mode'] = "1"
        elif self.calibration_mode == 'Frequency':
            self.p['MicrowaveRabiFlop.Calibration_Mode'] = "2"
        elif self.calibration_mode == 'Amplitude_Slow':
            self.p['MicrowaveRabiFlop.Calibration_Mode'] = "3"
        elif self.calibration_mode == 'SPAM':
            self.p['MicrowaveRabiFlop.Calibration_Mode'] = "4"
        elif self.calibration_mode == 'Amplitude_PS':
            self.p['MicrowaveRabiFlop.Calibration_Mode'] = "5"
        elif self.calibration_mode == 'Amplitude_Slow_PS':
            self.p['MicrowaveRabiFlop.Calibration_Mode'] = "6"

            
        self.dc_thresh = self.p['DopplerCooling.dc_threshold']

        self.c_shelve_power = self.p['CabinetShelving.Shelving_Power']
        self.c_shelve_freq = self.p['CabinetShelving.Frequency']
        
        self.c_shelve_power_2 = self.p['CabinetShelving.Shelving_Power_2']
        self.c_shelve_freq_2 = self.p['CabinetShelving.Frequency_2']
        
        self.c_shelve_power_3 = self.p['CabinetShelving.Shelving_Power_3']
        self.c_shelve_freq_3 = self.p['CabinetShelving.Frequency_3']

        self.c_shelve_power_4 = self.p['CabinetShelving.Shelving_Power_4']
        self.c_shelve_freq_4 = self.p['CabinetShelving.Frequency_4']

        self.c_shelve_power_5 = self.p['CabinetShelving.Shelving_Power_5']
        self.c_shelve_freq_5 = self.p['CabinetShelving.Frequency_5']

        #commented out 20260723
        #self.dc_threshold = self.pv.get_parameter('StateDetection','Doppler_Cooling_Threshold')
        self.dc_threshold = self.p['DopplerCooling.dc_threshold']
        self.disc = self.pv.get_parameter('StateReadout','state_readout_threshold')


        self.auto_cal = self.p['MicrowaveRabiFlop.AutoCalibrate']
        self.cabinet_check =self.p['CabinetCalibration.CabinetCheck']
        self.check_num=self.p['CabinetCalibration.CabinetCheckDur']
        self.cabinet_thr=self.p['CabinetCalibration.CabinetCheckThr']
        self.max_step_cab=self.p['CabinetCalibration.Cabinet_step']
        self.err_gain_cab=self.p['CabinetCalibration.Cabinet_gain']
        self.err_high_cab=self.p['CabinetCalibration.Cabinet_bound']
        self.cabinet_fb=self.p['CabinetCalibration.Cabinet_cal']
        self.fb_all_pulses=self.p['CabinetCalibration.Cabinet_fb_allpulse']
        
        self.RF_cal = self.p['MicrowaveRabiFlop.AutoRFCalibrate']
        self.max_step_rf=self.p['MicrowaveRabiFlop.AutoRFCal_step']
        self.err_gain_rf=self.p['MicrowaveRabiFlop.AutoRFCal_gain']
        self.test_num=1
        self.err_low = self.p['MicrowaveAutomaticCalibration.Error_Lower_Bound']
        self.err_high = self.p['MicrowaveAutomaticCalibration.Error_Upper_Bound']
        self.err_mean = self.p['MicrowaveAutomaticCalibration.Error_Mean']
        self.err_gain = self.p['MicrowaveAutomaticCalibration.Gain']
        self.max_step = self.p['MicrowaveAutomaticCalibration.Max_Step_Size']
        self.pulse_num_cal = self.p['MicrowaveAutomaticCalibration.Pulse_Number']
        self.current_amp = self.p['MicrowaveRabiFlop.RF_Amp']


        self.use_time_tags = self.pv.get_parameter('StateDetection','Use_Time_Tags')


        # Get contexts for saving the data sets
        self.c_prob = self.cxn.context()
        self.c_hist = self.cxn.context()
        self.c_time_tags = self.cxn.context()
        self.c_amp = self.cxn.context()
        self.c_mw = self.cxn.context()
        self.c_ac = self.cxn.context()
        self.c_cab=self.cxn.context()
        self.c_freqs1=self.cxn.context()
        self.c_hist_dark = self.cxn.context()
        self.c_hist_bright = self.cxn.context()
        self.c_time_tags_dark = self.cxn.context()
        self.c_time_tags_bright = self.cxn.context()
        
        self.set_up_datavault()
       

    def run(self, cxn, context):

        '''
        Main loop ------ the old pulser calls program pulse sequence with the pulse sequence file which
        then pull the required parameters from parameter vault ---- we now retrieve the parameter vault paramaters in
        the experiment file and pass them as arguments to the artiq server and the artiq experiment sequence
        '''

        if self.calibration_mode == "SPAM" and self.mode != "Repeat":
            ctypes.windll.user32.MessageBoxW(
                0,
                "SPAM calibration mode requires Repeat mode.",
                "Invalid Experiment Settings",
                0x10
            )
            return

        if float(self.use_time_tags) and self.mode != "Repeat":
            ctypes.windll.user32.MessageBoxW(
                0,
                "Time-tag detection requires Repeat mode.",
                "Invalid Experiment Settings",
                0x10
            )
            return

        lock_level = .02
        t = np.linspace(float(self.start_time),float(self.stop_time),
                    int((abs(float(self.stop_time)-float(self.start_time))/float(self.step_time)) +1))


        pulse_num  = list(range(int(self.pulses), self.pulse_stop, self.pulse_step))

        
        self.set_srs_frequency(self.c_shelve_freq)
        time.sleep(.3)
        self.set_srs_amplitude(self.c_shelve_power)
        time.sleep(.3)
        self.set_srs_state(True)

        self.set_windfreak_chan(0)
        time.sleep(.3)
        self.set_windfreak_frequency(self.c_shelve_freq_2)
        time.sleep(.3)
        self.set_windfreak_amplitude(self.c_shelve_power_2)
        time.sleep(.3)
        self.set_windfreak_state(True)

        self.set_windfreak_chan(1)
        time.sleep(.3)
        self.set_windfreak_frequency(self.c_shelve_freq_3)
        time.sleep(.3)
        self.set_windfreak_amplitude(self.c_shelve_power_3)
        time.sleep(.3)
        self.set_windfreak_state(True)


        self.set_windfreak_chan_2(0)
        time.sleep(.3)
        self.set_windfreak_frequency_2(self.c_shelve_freq_4)
        time.sleep(.3)
        self.set_windfreak_amplitude_2(self.c_shelve_power_4)
        time.sleep(.3)
        self.set_windfreak_state_2(True)

        self.set_windfreak_chan_2(1)
        time.sleep(.3)
        self.set_windfreak_frequency_2(self.c_shelve_freq_5)
        time.sleep(.3)
        self.set_windfreak_amplitude_2(self.c_shelve_power_5)
        time.sleep(.3)
        self.set_windfreak_state_2(True)
        
        exp_num = 0
        keys_temp = list(self.p.keys())[:-1]

        keys_temp.append('exp_num')
        keys_temp.append('microwave_amp')
        keys_temp.append('pulse_num')
        #"Pulse_Cycles" is the first of pulse_num
        keys_temp.append('time')


        
        params_temp = list(self.p.values())[:-1]

        params_temp.append(float(0))
        params_temp.append(float(self.current_amp))
        params_temp.append(float(pulse_num[0]))
        params_temp.append(float(self.start_time))


        
        keys = []
        params = []
        params_auto = []
        params_cab = []

        for k in range(len(params_temp)):
            try:
                params.append(float(params_temp[k]))
                params_auto.append(float(params_temp[k]))
                params_cab.append(float(params_temp[k]))

                keys.append(keys_temp[k])
            except:
                print(k, keys_temp[k], params_temp[k])

        while True:
            amp_calibration_sucess = True
            cab_calibration_sucess=True
            RF_calibration_sucess = True
            
            i = exp_num
            if self.pause_or_stop():
                return
            print(exp_num)
            idexp = keys.index("exp_num")
            params[idexp] = exp_num

            
            cavity_voltage = self.cavity.get_lock_signal()
            cavity_voltage_avg = self.cavity.get_lock_signal_average()
            if cavity_voltage < lock_level or cavity_voltage_avg < lock_level:
                continue


            self.cavity.reset_signal_drop()


            fid_cab = 0

            ## adding check cabinet shelving code
            if self.cabinet_check =='True':
                if i % int(self.check_num) == 0:
                    #params_auto=params
                    idx = keys.index("MicrowaveRabiFlop.Sequences_Per_Point")
                    idx_freq1=keys.index("CabinetShelving.Frequency")
                    idx_freq2=keys.index("CabinetShelving.Frequency_2")
                    
                    idx_amp1 = keys.index("CabinetShelving.Shelving_Power")
                    idx_amp2 = keys.index("CabinetShelving.Shelving_Power_2")
                    idx_amp3 = keys.index("CabinetShelving.Shelving_Power_3")
                    idx_amp4 = keys.index("CabinetShelving.Shelving_Power_4")
                    amp1_nominal = params_cab[idx_amp1]
                    amp2_nominal = params_cab[idx_amp2]
                    amp3_nominal = params_cab[idx_amp3]
                    amp4_nominal = params_cab[idx_amp4]
                    
                    if self.cabinet_fb == 'True':
                        new_freq1=self.p['CabinetShelving.Frequency']
                        new_freq2=self.p['CabinetShelving.Frequency_2']
                        while cab_calibration_sucess:
                            if self.pause_or_stop():
                                return

                            idx_freq1 = keys.index("CabinetShelving.Frequency")
                            idx_freq2 = keys.index("CabinetShelving.Frequency_2")
                            idx_freq3 = keys.index("CabinetShelving.Frequency_3")
                            idx_freq4 = keys.index("CabinetShelving.Frequency_4")
                            idx_shelving = keys.index("ShelvingSub.duration")

                            # Optional, if your sequence has separate amplitudes for the two tones.
                            # Replace these with the actual keys used in your sequence.
                            idx_amp1 = keys.index("CabinetShelving.Shelving_Power")
                            idx_amp2 = keys.index("CabinetShelving.Shelving_Power_2")
                            idx_amp3 = keys.index("CabinetShelving.Shelving_Power_3")
                            idx_amp4 = keys.index("CabinetShelving.Shelving_Power_4")

                            amp1_nominal = params_cab[idx_amp1]
                            amp2_nominal = params_cab[idx_amp2]
                            amp3_nominal = params_cab[idx_amp3]
                            amp4_nominal = params_cab[idx_amp4]

                            def measure_cabinet_fidelity(params_run):
                                params_run[idx] = 250
                                params_run[idx_shelving] = 0

                                self.artiq.program_pulse_sequence(
                                    "microwave_rabi_flop.py",
                                    keys,
                                    params_run
                                )

                                try:
                                    counts_cab = self.artiq.get_exp_counts()
                                    sd_counts_cab = counts_cab[1]
                                    dc_counts_cab = counts_cab[0]
                                except Exception as e:
                                    print("failed to get counts", e)
                                    return 0

                                ind_cab = np.where(dc_counts_cab < self.dc_threshold)
                                counts_cab = np.delete(sd_counts_cab, ind_cab[0])

                                if len(counts_cab) == 0:
                                    print("no dc counts")
                                    return 0

                                bright_cab = np.where(counts_cab >= self.disc)
                                fid_cab = float(len(bright_cab[0])) / len(counts_cab)

                                return fid_cab

                            # Feedback frequency 1 only

                            params_cab_1 = list(params_cab)

                            # Enable tone 1, disable tone 2.
                            params_cab_1[idx_amp1] = amp1_nominal
                            params_cab_1[idx_amp2] = 63.0   # or 0, or whatever means "off" in your sequence

                            fid_cab_1 = measure_cabinet_fidelity(params_cab_1)
                            print("Cabinet shelving fidelity freq 1", fid_cab_1)

                            if fid_cab_1 > self.err_high_cab:
                                error_cab_1 = fid_cab_1
                                step_cab_1 = max(
                                    -self.max_step_cab,
                                    min(self.err_gain_cab * error_cab_1, self.max_step_cab)
                                )

                                new_freq1 = params_cab[idx_freq1] + step_cab_1

                                print("1762 freq 1", new_freq1)

                                if 2000 < new_freq1 < 5750:
                                    params_cab[idx_freq1] = new_freq1

                            else:
                                print("calibration_success freq 1", fid_cab_1)
                                self.p['CabinetShelving.Frequency'] = new_freq1

                            if self.fb_all_pulses=='True':
                                # Feedback frequency 3 only

                                params_cab_3 = list(params_cab)

                                # Disable other tones, enable tone 3.
                                params_cab_3[idx_amp1] = 63.0
                                params_cab_3[idx_amp2] = 63.0
                                params_cab_3[idx_amp3] = amp3_nominal
                                params_cab_3[idx_amp4] = 63.0

                                fid_cab_3 = measure_cabinet_fidelity(params_cab_3)
                                print("Cabinet shelving fidelity freq 3", fid_cab_3)

                                if fid_cab_3 > self.err_high_cab:
                                    error_cab_3 = fid_cab_3
                                    step_cab_3 = max(
                                        -self.max_step_cab,
                                        min(self.err_gain_cab * error_cab_3, self.max_step_cab)
                                    )

                                    new_freq3 = params_cab[idx_freq3] + step_cab_3

                                    print("1762 freq 3", new_freq3)

                                    if 2000 < new_freq3 < 5750:
                                        params_cab[idx_freq3] = new_freq3

                                else:
                                    print("calibration_success freq 3", fid_cab_3)
                                    self.p['CabinetShelving.Frequency_3'] = new_freq3


                                # Feedback frequency 4 only

                                params_cab_4 = list(params_cab)

                                # Disable other tones, enable tone 4.
                                params_cab_4[idx_amp1] = 63.0
                                params_cab_4[idx_amp2] = 63.0
                                params_cab_4[idx_amp3] = 63.0
                                params_cab_4[idx_amp4] = amp4_nominal

                                fid_cab_4 = measure_cabinet_fidelity(params_cab_4)
                                print("Cabinet shelving fidelity freq 4", fid_cab_4)

                                if fid_cab_4 > self.err_high_cab:
                                    error_cab_4 = fid_cab_4
                                    step_cab_4 = max(
                                        -self.max_step_cab,
                                        min(self.err_gain_cab * error_cab_4, self.max_step_cab)
                                    )

                                    new_freq4 = params_cab[idx_freq4] - step_cab_4

                                    print("1762 freq 4", new_freq4)

                                    if 2000 < new_freq4 < 5750:
                                        params_cab[idx_freq4] = new_freq4

                                else:
                                    print("calibration_success freq 4", fid_cab_4)
                                    self.p['CabinetShelving.Frequency_4'] = new_freq4

                            # Feedback frequency 2 only

                            params_cab_2 = list(params_cab)

                            # Disable tone 1, enable tone 2.
                            params_cab_2[idx_amp1] = 63.0   # or 0, or whatever means "off"
                            params_cab_2[idx_amp2] = amp2_nominal
                            params_cab_2[idx_amp3] = 63.0   # or 0, or whatever means "off"
                            params_cab_2[idx_amp4] = 63.0   # or 0, or whatever means "off"

                            fid_cab_2 = measure_cabinet_fidelity(params_cab_2)
                            print("Cabinet shelving fidelity freq 2", fid_cab_2)

                            if fid_cab_2 > self.err_high_cab:
                                error_cab_2 = fid_cab_2
                                step_cab_2 = max(
                                    -self.max_step_cab,
                                    min(self.err_gain_cab * error_cab_2, self.max_step_cab)
                                )

                                new_freq2 = params_cab[idx_freq2] - step_cab_2

                                print("1762 freq 2", new_freq2)

                                if 2000 < new_freq2 < 5750:
                                    params_cab[idx_freq2] = new_freq2

                            else:
                                print("calibration_success freq 2", fid_cab_2)
                                self.p['CabinetShelving.Frequency_2'] = new_freq2
                                fid_cab=fid_cab_1*fid_cab_2
                                cab_calibration_sucess = False

                    else:        
                        idx_shelving=keys.index("ShelvingSub.duration")
                        params_cab[idx] = 250
                        params_cab[idx_shelving] = 0

                        params_cab[idx_amp1] = amp1_nominal
                        params_cab[idx_amp2] = 63.0
                        params_cab[idx_amp3] = 63.0
                        params_cab[idx_amp4] = 63.0

                        #print([ params_cab[idx_amp1], params_cab[idx_amp2], params_cab[idx_amp3], params_cab[idx_amp4]])
                        
                        self.artiq.program_pulse_sequence("microwave_rabi_flop.py", keys, params_cab)
                        counts_cab = self.artiq.get_exp_counts()
                        try:
                            counts_cab = self.artiq.get_exp_counts()
                            sd_counts_cab = counts_cab[1]
                            dc_counts_cab = counts_cab[0]

                        except:
                            print('failed to get counts')

                        self.ind_cab = np.where(dc_counts_cab < self.dc_threshold)
                        counts_cab = np.delete(sd_counts_cab,self.ind_cab[0])
                        bright_cab = np.where(counts_cab >= self.disc)

                        try:
                            fid_cab = float(len(bright_cab[0]))/len(counts_cab)
                        except:
                            fid_cab = 0
                            ('print no dc counts')
                        print("Cabinet shelving fidelity",fid_cab)
                        if fid_cab > self.cabinet_thr:
                            break

           

            ####adding autocalibration code here###

            fid_ac = 0
            
            if self.auto_cal =='True':
                if i % int(self.check_num) == 0:
                    while amp_calibration_sucess:
                        if self.pause_or_stop():
                            return
                        #params_auto=params
                        idx = keys.index("MicrowaveRabiFlop.Calibration_Mode")
                        idx_pulse = keys.index('pulse_num')
                        #index_exp=params[idx]
                        params_auto[idx] = 1
                        params_auto[idx_pulse]=self.pulse_num_cal
                        #self.artiq.program_pulse_sequence("microwave_rabi_flop.py", keys, params)
                        self.artiq.program_pulse_sequence("microwave_rabi_flop.py", keys, params_auto)
                        counts_ac = self.artiq.get_exp_counts()
                        try:
                            counts_ac = self.artiq.get_exp_counts()
                            sd_counts_ac = counts_ac[1]
                            dc_counts_ac = counts_ac[0]

                        except:
                            print('failed to get counts')

                        self.ind_ac = np.where(dc_counts_ac < self.dc_threshold)
                        counts_ac = np.delete(sd_counts_ac,self.ind_ac[0])
                        bright_ac = np.where(counts_ac >= self.disc)
                        try:
                            fid_ac = float(len(bright_ac[0]))/len(counts_ac)
                        except:
                            fid_ac = 0
                            ('print no dc counts')
                        if fid_ac < self.err_low or fid_ac > self.err_high:
                            error = (self.err_mean-fid_ac)
                            step = max(-self.max_step, min(self.err_gain * error, self.max_step))
                            new_amp = step+self.current_amp
                            #self.artiq.set_dds_amp('microwaves',new_amp)
                            print('microwave amp', new_amp, fid_ac)
                            if new_amp > 0.2 and new_amp < 0.8:
                                self.p['MicrowaveRabiFlop.RF_Amp'] = new_amp
                                params[-3] = new_amp
                                self.current_amp = self.p['MicrowaveRabiFlop.RF_Amp']
                        else:
                            print('calibration_sucess', fid_ac)
                            amp_calibration_sucess = False


            ####end of autocalibration code####




                        
            #microwave_amp = self.spec_analyzer.get_marker_amp()
            if self.RF_cal !="True":
                time.sleep(0.75)
                values = []
                for _ in range(10):
                    #old spectral analyzer reading
                    #values.append(self.spec_analyzer.get_marker_amp())
                    #new power meter reading
                    values.append(self.power_meter.get_power())
                    time.sleep(0.1)  # optional small delay between reads
                mw_amp = sum(values) / len(values)
                microwave_amp = mw_amp
            ##Start of RF calibration##
            if self.RF_cal =="True":
                #print("running")
                while RF_calibration_sucess:
                    if self.pause_or_stop():
                        return
                    try:
                        #This delay is hard coded to get the correct spectral analyzer reading
                        time.sleep(0.75)
                        #mw_amp = self.spec_analyzer.get_marker_amp()
                        params_rf=params
                        idx = keys.index("MicrowaveRabiFlop.Sequences_Per_Point")
                        index_exp=params[idx]
                        params_rf[idx] = 1
                        #This does an average dataset of 10 to get a moore accurate reading
                        values = []
                        for _ in range(10):
                            #old
                            #values.append(self.spec_analyzer.get_marker_amp())
                            #new
                            values.append(self.power_meter.get_power())
                            time.sleep(0.1)  # optional small delay between reads

                        mw_amp = sum(values) / len(values)
                        self.artiq.program_pulse_sequence("microwave_rabi_flop.py", keys, params_rf)
                        params[idx] = index_exp
                        
                        if self.test_num==1:
                            mw_set_point=mw_amp
                        self.test_num=self.test_num+1
                        print('microwave setpoint',mw_set_point)
                        #print('microwave amp reading',mw_amp)
                    except:
                        mw_amp = 0
                        ('print no mw reading')

                    if mw_amp < mw_set_point-0.005 or mw_amp > mw_set_point+0.005:
                        error = (mw_set_point-mw_amp)
                        step = max(-self.max_step_rf, min(self.err_gain_rf * error, self.max_step_rf))
                        new_amp = step+self.current_amp
                        print('microwave amp after feedback', new_amp, mw_amp)
                        if new_amp > 0.2 and new_amp < 0.8:
                            self.p['MicrowaveRabiFlop.RF_Amp'] = new_amp
                            params[-3] = new_amp
                            self.current_amp = self.p['MicrowaveRabiFlop.RF_Amp']
                    else:
                        print('calibration_sucess', mw_amp)
                        print('Now microwave amp',self.current_amp)
                        RF_calibration_sucess = False

            ##end of RF calibration##

                microwave_amp = mw_amp
            if self.mode != 'Repeat':
                if self.calibration_mode == 'Normal' or self.calibration_mode == 'Normal_PS':
                    params[-1] = t[i]
                if self.calibration_mode != 'Normal' and self.calibration_mode != 'Normal_PS':
                    params[-2] = pulse_num[i]
                    
            mean_pmt_count = 0.0
            
            self.artiq.program_pulse_sequence("microwave_rabi_flop.py", keys, params)
            counts = self.artiq.get_exp_counts()

            try:
                counts = self.artiq.get_exp_counts()
                if float(self.use_time_tags):
                    time_tag_counts = self.artiq.get_exp_time_tag_array()
                sd_counts = counts[1]
                dc_counts = counts[0]
                
            except:
                print('failed to get counts')

##            time_tags = []
##            if float(self.use_time_tags):
##                try:
####                    time_tags = self.artiq.get_exp_time_tags()
####                    time_tags = time_tags.tolist()
##                    self.time_tags = list(self.artiq.get_exp_time_tags())
##                except Exception as e:
##                    print('failed to get time tags', e)

            self.time_tags = []

            if float(self.use_time_tags):
                try:
                    self.time_tags = list(
                        self.artiq.get_exp_time_tags()
                    )

                    # Remove unused zero entries at the end.
                    while self.time_tags and self.time_tags[-1] == 0:
                        self.time_tags.pop()
                    print("Received time tags:", len(self.time_tags))

                except Exception as e:
                    self.time_tags = []
                    print("Failed to get time tags:", repr(e))

                
            # protection beam code
            if len(dc_counts)>5 and np.mean(dc_counts[-4:])<self.dc_threshold:
                print("Saving the ion")
                self.artiq.set_ttl(18,True)
                self.artiq.toggle_dds('urukul1_ch0',True)
                ## changed on 20260723
                ##break
                return

            self.ind = np.where(dc_counts < self.dc_threshold)
            counts = np.delete(sd_counts,self.ind[0])
            bright = np.where(counts >= self.disc)

            try:
                fid = float(len(bright[0]))/len(counts)
            except:
                fid = 0
                ('print no dc counts')            

            cavity_voltage = self.cavity.get_lock_signal()
            cavity_voltage_avg = self.cavity.get_lock_signal_average()
            cavity_drop = self.cavity.get_signal_drop()
            if cavity_voltage < lock_level or cavity_voltage_avg < lock_level or cavity_drop:
                continue

            if float(self.use_time_tags):
                if self.mode == 'Repeat':
                    scan_point = i
                elif self.calibration_mode != 'Normal' and self.calibration_mode != 'Normal_PS':
                    scan_point = pulse_num[i]
                else:
                    scan_point = t[i]

                tag_data = np.column_stack((
                    np.full(
                        len(self.time_tags),
                        float(scan_point),
                        dtype=float
                    ),
                    np.arange(
                        len(self.time_tags),
                        dtype=float
                    ),
                    np.asarray(
                        self.time_tags,
                        dtype=float
                    )
                ))
                if self.calibration_mode == 'SPAM':
                    if exp_num%2==1:
                        self.dv.add(tag_data, context=self.c_time_tags_dark)
                    else:
                        self.dv.add(tag_data, context=self.c_time_tags_bright)                            
                else:
                    self.dv.add(tag_data, context=self.c_time_tags)
            
            # If we are in repeat save the data point and rerun the point in the while loop
            if self.mode == 'Repeat':
                if self.auto_cal =='True':
                    self.dv.add(i, fid_ac, context = self.c_ac)
                if self.cabinet_check =='True':
                    self.dv.add(i, fid_cab, context = self.c_cab)
                    if self.cabinet_fb == 'True':
                        self.dv.add([i, new_freq1, new_freq2], context=self.c_freqs1)
                self.dv.add(i , fid, context = self.c_prob)
                self.dv.add(i , microwave_amp, context = self.c_amp)
                self.dv.add(i , self.current_amp, context = self.c_mw)
                #commented 20260722
                if float(self.use_time_tags):
                    data = np.column_stack((np.arange(len(sd_counts)),dc_counts,sd_counts,time_tag_counts))
                else:
                    data = np.column_stack((np.arange(len(sd_counts)),dc_counts,sd_counts))
                if self.calibration_mode == 'SPAM':
                    if exp_num%2==1:
                        self.dv.add(data, context = self.c_hist_dark)
                        self.dv.add_parameter('hist_dark'+str(i) + 'c' + str(int(self.cycles)), \
                                      True, context = self.c_hist_dark)
                    else:
                        self.dv.add(data, context = self.c_hist_bright)
                        self.dv.add_parameter('hist_bright'+str(i) + 'c' + str(int(self.cycles)), \
                                      True, context = self.c_hist_bright)
                else:    
                    self.dv.add(data, context = self.c_hist)
                    self.dv.add_parameter('hist'+str(i) + 'c' + str(int(self.cycles)), \
                                  True, context = self.c_hist)
                exp_num += 1
                if exp_num + 1 > len(t):
                    return
                continue

            if self.calibration_mode != 'Normal' and self.calibration_mode != 'Normal_PS':
                if self.auto_cal =='True':
                    self.dv.add(i, fid_ac, context = self.c_ac)
                if self.cabinet_check =='True':
                    self.dv.add(i, fid_cab, context = self.c_cab)
                    if self.cabinet_fb == 'True':
                        self.dv.add([i, new_freq1, new_freq2], context=self.c_freqs1)
                self.dv.add(pulse_num[i] , fid, context = self.c_prob)
                self.dv.add(pulse_num[i] , microwave_amp, context = self.c_amp)
                self.dv.add(pulse_num[i] , self.current_amp, context = self.c_mw)

                data = np.column_stack((np.arange(len(sd_counts)),dc_counts,sd_counts))
                self.dv.add(data, context = self.c_hist)
                self.dv.add_parameter('hist'+str(i) + 'c' + str(int(self.cycles)), \
                              True, context = self.c_hist)
                exp_num += 1
                if exp_num + 1 > len(pulse_num):
                    return
                continue

            self.dv.add(t[i], fid, context = self.c_prob)
            self.dv.add(t[i], microwave_amp, context = self.c_amp)
            self.dv.add(t[i], self.current_amp, context = self.c_mw)
            if self.auto_cal =='True':
                self.dv.add(i, fid_ac, context = self.c_ac)
            if self.cabinet_check =='True':
                self.dv.add(i, fid_cab, context = self.c_cab)
                if self.cabinet_fb == 'True':
                        self.dv.add([i, new_freq1, new_freq2], context=self.c_freqs1)
            data = np.column_stack((np.arange(len(sd_counts)),dc_counts,sd_counts))
            self.dv.add(data, context = self.c_hist)
            self.dv.add_parameter('hist'+str(i) + 'c' + str(int(self.cycles)), True, context = self.c_hist)
            exp_num += 1
            
            if self.calibration_mode == 'Normal' or self.calibration_mode == 'Normal_PS':
                if exp_num + 1 > len(t):
                    return
            if self.calibration_mode != 'Normal' and self.calibration_mode != 'Normal_PS':
                
                if exp_num + 1 > len(pulse_num):
                    print(len(pulse_num))
                    return
            continue


        self.set_srs_state(False)
##        self.set_windfreak_state(False)
##        time.sleep(.3)
##        self.set_windfreak_chan(0)
##        time.sleep(.3)
##        self.set_windfreak_state(False)


    def set_up_datavault(self):
        # set up folder
        date = datetime.datetime.now()
        year  = str(date.year)
        month = '%02d' % date.month  # Padded with a zero if one digit
        day   = '%02d' % date.day    # Padded with a zero if one digit
        trunk = year + '_' + str(month) + '_' + str(day)

        # Open new data sets for prob and saving histogram data
        self.dv.cd(['',year,month,trunk],True, context = self.c_prob)
        dataset = self.dv.new('MicrowaveRabiFlop_prob',[('freq', 'MHz')], [('Probability', 'Probability', 'num')], context = self.c_prob)
        self.grapher.plot(dataset, 'rabi_flopping', False)
        # add dv params
        for parameter in self.p:
            self.dv.add_parameter(parameter, self.p[parameter], context = self.c_prob)

        self.dv.cd(['',year,month,trunk],True, context = self.c_hist)
        self.dv.cd(['',year,month,trunk],True, context = self.c_hist_dark)
        self.dv.cd(['',year,month,trunk],True, context = self.c_hist_bright)
            
        if float(self.use_time_tags):
            ##for SPAM data taking, alternating bright and dark
            if self.calibration_mode == 'SPAM':
                dataset1 = self.dv.new('MicrowaveRabiFlop_hist_dark',[('freq', 'MHz')], [('Counts', 'Counts', 'num'),('Counts', 'Counts', 'num'),('Counts', 'Counts', 'num')], context = self.c_hist_dark)
                dataset2 = self.dv.new('MicrowaveRabiFlop_hist_bright',[('freq', 'MHz')], [('Counts', 'Counts', 'num'),('Counts', 'Counts', 'num'),('Counts', 'Counts', 'num')], context = self.c_hist_bright)
            else:
                dataset1 = self.dv.new('MicrowaveRabiFlop_hist',[('freq', 'MHz')], [('Counts', 'Counts', 'num'),('Counts', 'Counts', 'num'),('Counts', 'Counts', 'num')], context = self.c_hist)
        else:
            if self.calibration_mode == 'SPAM':
                dataset1 = self.dv.new('MicrowaveRabiFlop_hist_dark',[('freq', 'MHz')], [('Counts', 'Counts', 'num'),('Counts', 'Counts', 'num')], context = self.c_hist_dark)
                dataset2 = self.dv.new('MicrowaveRabiFlop_hist_bright',[('freq', 'MHz')], [('Counts', 'Counts', 'num'),('Counts', 'Counts', 'num')], context = self.c_hist_bright)
            else:
                dataset1 = self.dv.new('MicrowaveRabiFlop_hist',[('freq', 'MHz')], [('Counts', 'Counts', 'num'),('Counts', 'Counts', 'num')], context = self.c_hist)

        # add dv params

        if self.calibration_mode == "SPAM":
            for parameter in self.p:
                self.dv.add_parameter(
                    parameter,
                    self.p[parameter],
                    context=self.c_hist_dark
                )

                self.dv.add_parameter(
                    parameter,
                    self.p[parameter],
                    context=self.c_hist_bright
                )
        else:
            for parameter in self.p:
                self.dv.add_parameter(
                    parameter,
                    self.p[parameter],
                    context=self.c_hist
                )
        
##        for parameter in self.p:
##            self.dv.add_parameter(parameter, self.p[parameter], context = self.c_hist)
            self.dv.add_parameter('Readout Threshold', self.disc, context = self.c_hist)

        if float(self.use_time_tags):
            if self.calibration_mode == "SPAM":
                self.dv.cd(['',year,month,trunk],True, context = self.c_time_tags)
                self.dv.cd(['',year,month,trunk],True, context = self.c_time_tags_dark)
                self.dv.cd(['',year,month,trunk],True, context = self.c_time_tags_bright)
                self.dv.new(
                    'MicrowaveRabiFlop_time_tags_dark',
                    [('Scan Point', 'num'), ('Tag Index', 'num')],
                    [('Time Tag', 'Time Tag', 's')],
                    context = self.c_time_tags_dark
                )
                self.dv.new(
                    'MicrowaveRabiFlop_time_tags_bright',
                    [('Scan Point', 'num'), ('Tag Index', 'num')],
                    [('Time Tag', 'Time Tag', 's')],
                    context = self.c_time_tags_bright
                )
                for parameter in self.p:
                    ##This need to open a dataset first
                    self.dv.add_parameter(parameter, self.p[parameter], context = self.c_time_tags_dark)
                    self.dv.add_parameter(parameter, self.p[parameter], context = self.c_time_tags_bright)
            else:
                self.dv.cd(['',year,month,trunk],True, context = self.c_time_tags)
                self.dv.new(
                    'MicrowaveRabiFlop_time_tags',
                    [('Scan Point', 'num'), ('Tag Index', 'num')],
                    [('Time Tag', 'Time Tag', 's')],
                    context = self.c_time_tags
                )
                for parameter in self.p:
                    self.dv.add_parameter(parameter, self.p[parameter], context = self.c_time_tags)

        self.dv.cd(['',year,month,trunk],True, context = self.c_amp)
        dataset = self.dv.new('MicrowaveRabiFlop_amp',[('freq', 'MHz')], [('Amp', 'Amp', 'num')], context = self.c_amp)

        self.dv.cd(['',year,month,trunk],True, context = self.c_mw)
        dataset = self.dv.new('MicrowaveRabiFlop_DDS',[('freq', 'MHz')], [('Amp', 'Amp', 'num')], context = self.c_mw)

        if self.auto_cal =='True':
            self.dv.cd(['',year,month,trunk],True, context = self.c_ac)
            dataset = self.dv.new('MicrowaveRabiFlop_AutoCal',[('freq', 'MHz')],[('Fid_AC', 'Fid_AC', 'num')],context = self.c_ac)
        if self.cabinet_check =='True':
            self.dv.cd(['',year,month,trunk],True, context = self.c_cab)
            dataset = self.dv.new('MicrowaveRabiFlop_Cab',[('freq', 'MHz')],[('Fid_AC', 'Fid_AC', 'num')],context = self.c_cab)
            if self.cabinet_fb == 'True':
                self.dv.cd(['', year, month, trunk], True, context=self.c_freqs1)

                dataset = self.dv.new(
                    'MicrowaveRabiFlop_Frequencies',
                    [('point', 'num')],   # independent variable; use ('freq', 'MHz') if i is frequency
                    [
                        ('Freq1', 'Freq1', 'MHz'),
                        ('Freq2', 'Freq2', 'MHz')
                    ],
                    context=self.c_freqs1
                )
##        for c in [self.c_amp, self.c_mw]:
##            self.dv.cd(['', year, month, trunk], True, context=c)
##            dataset = self.dv.new(
##                'MicrowaveRabiFlop_amp',
##                [('freq', 'MHz')],
##                [('Amp', 'Amp', 'num')],
##                context=c
##            )

        
    def set_srs_state(self, state):
        if state:            
            self.srs.turn_on_RF()
        else:
            self.srs.turn_off_RF()
            
                
    def set_srs_amplitude(self, amp):
        self.srs.set_power(amp)
                
    def set_srs_frequency(self, freq):
        self.srs.set_freq(freq)

    def set_windfreak_chan(self, chan):
        ''' takes integer value and         Sets the channel, 0=A, 1=B '''
        self.windfreak.set_channel(chan)
        
    def set_windfreak_state(self, state):
        self.windfreak.set_output(state)
                
    def set_windfreak_amplitude(self, amp):
        self.windfreak.set_power(amp)
                
    def set_windfreak_frequency(self, freq):
        self.windfreak.set_freq(freq)


    def set_windfreak_chan_2(self, chan):
        ''' takes integer value and         Sets the channel, 0=A, 1=B '''
        self.windfreak2.set_channel(chan)
        
    def set_windfreak_state_2(self, state):
        self.windfreak2.set_output(state)
                
    def set_windfreak_amplitude_2(self, amp):
        self.windfreak2.set_power(amp)
                
    def set_windfreak_frequency_2(self, freq):
        self.windfreak2.set_freq(freq)




        
if __name__ == '__main__':
    cxn = labrad.connect()
    scanner = cxn.scriptscanner
    exprt = microwave_rabi_flop(cxn=cxn)
    ident = scanner.register_external_launch(exprt.name)
    exprt.execute(ident)
