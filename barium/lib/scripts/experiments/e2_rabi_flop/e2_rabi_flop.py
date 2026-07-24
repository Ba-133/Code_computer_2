import labrad
from twisted.internet.defer import inlineCallbacks, returnValue
from common.lib.servers.script_scanner.experiment import experiment
from barium.lib.scripts.artiq_sequences.sequence_parameters.E2LaserSub import E2LaserSub as main_sequence

from labrad.units import WithUnit
import numpy as np
from config.multiplexerclient_config import multiplexer_config
import time
import socket
import os
import datetime as datetime


class e2_rabi_flop(experiment):

    name = 'E2 Rabi Flop'
    exp_parameters = [('E2RabiFlop', 'Sequences_Per_Point'),
                      ('E2RabiFlop', 'Start_Time'),
                      ('E2RabiFlop', 'Stop_Time'),
                      ('E2RabiFlop', 'Time_Step'),
                      ('E2RabiFlop', 'Frequency'),                      
                      ('E2RabiFlop', 'dc_threshold'),
                      ('E2RabiFlop', 'RF_Amplitude'),
                      ('E2RabiFlop', 'exps_to_average'),
                      ('E2RabiFlop', 'Mode'),
                      ('E2RabiFlop', 'Sideband_Num'),
                      ('E2RabiFlop', 'RF_Freq'),
                      ('E2RabiFlop', 'Wait_Time'),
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
        self.cxn = labrad.connect(name = 'e2RabiFlop')
        self.password = os.environ['LABRADPASSWORD']
        self.flexo =  labrad.connect('flexo', name = socket.gethostname() + 'WindFreak', password=self.password)
        self.artiq = self.cxn.artiq_server
        self.srs = self.flexo.srs_server
        self.windfreak = self.cxn.windfreak_server3
        self.windfreak2 = self.cxn.windfreak_server4


        self.grapher = self.cxn.real_simple_grapher
        self.dv = self.cxn.data_vault
        self.pv = self.cxn.parametervault
        # Define variables to be used
        self.p = self.parameters
        self.cycles = self.p['E2RabiFlop.Sequences_Per_Point']
        self.averages = self.p['E2RabiFlop.exps_to_average']
        self.channel=self.p['E2LaserSub.channel']
        
## added 0721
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
## added 0721
        
        self.start_time = self.p['E2RabiFlop.Start_Time']
        self.stop_time = self.p['E2RabiFlop.Stop_Time']
        self.step_time = self.p['E2RabiFlop.Time_Step']
        self.frequency = self.p['E2RabiFlop.Frequency']

        self.mode = self.p['E2RabiFlop.Mode']

        self.rf_amp = self.p['E2RabiFlop.RF_Amplitude']

        self.dc_thresh = self.p['E2RabiFlop.dc_threshold']
        self.rf_freq = self.p['E2RabiFlop.RF_Freq']
        self.sb_num = int(self.p['E2RabiFlop.Sideband_Num'])
        self.wait_time = int(self.p['E2RabiFlop.Wait_Time'])
        self.sbc_freq = self.p['SidebandCooling.Frequency']
        self.sbc_power = self.p['SidebandCooling.Power']
        self.disc = self.pv.get_parameter('StateReadout','state_readout_threshold')

        # Get contexts for saving the data sets
        self.c_prob = self.cxn.context()
        self.c_hist = self.cxn.context()
        self.set_up_datavault()
       

    def run(self, cxn, context):

        '''
        Main loop ------ the old pulser calls program pulse sequence with the pulse sequence file which
        then pull the required parameters from parameter vault ---- we now retrieve the parameter vault paramaters in
        the experiment file and pass them as arguments to the artiq server and the artiq experiment sequence
        '''


        t = np.linspace(float(self.start_time),float(self.stop_time),
                    int((abs(float(self.stop_time)-float(self.start_time))/float(self.step_time)) +1))

        if self.channel==1:
            self.set_srs_frequency(self.frequency)
            time.sleep(.3)
            self.set_srs_amplitude(self.rf_amp)
            time.sleep(.3)
            self.set_srs_state(True)

##added 0721
        if self.channel==2:
            self.set_windfreak_chan(0)
            time.sleep(.3)
            self.set_windfreak_frequency(self.frequency)
            time.sleep(.3)
            self.set_windfreak_amplitude(self.c_shelve_power_2)
            time.sleep(.3)
            self.set_windfreak_state(True)
        if self.channel==3:
            self.set_windfreak_chan(1)
            time.sleep(.3)
            self.set_windfreak_frequency(self.frequency)
            time.sleep(.3)
            self.set_windfreak_amplitude(self.c_shelve_power_3)
            time.sleep(.3)
            self.set_windfreak_state(True)

        if self.channel==4:
            self.set_windfreak_chan_2(0)
            time.sleep(.3)
            self.set_windfreak_frequency_2(self.frequency)
            time.sleep(.3)
            self.set_windfreak_amplitude_2(self.c_shelve_power_4)
            time.sleep(.3)
            self.set_windfreak_state_2(True)
        if self.channel==5:
            self.set_windfreak_chan_2(1)
            time.sleep(.3)
            self.set_windfreak_frequency_2(self.frequency)
            time.sleep(.3)
            self.set_windfreak_amplitude_2(self.c_shelve_power_5)
            time.sleep(.3)
            self.set_windfreak_state_2(True)
## added 0721
        
        exp_num = 0
        keys_temp = list(self.p.keys())[:-1]
        keys_temp.append('time')
        params_temp = list(self.p.values())[:-1]
        params_temp.append(float(self.p['E2LaserSub.Pulse_Duration']))
        keys = []
        params = []
        for k in range(len(params_temp)):
            try:
                params.append(float(params_temp[k]))
                keys.append(keys_temp[k])
            except:
                print(k, keys_temp[k], params_temp[k])
        for i in range(len(t)):
            fid_arr = np.zeros(self.sb_num+1)
            for j in range(self.sb_num+1):
                if self.pause_or_stop():
                    return
                if self.sb_num != 0:
                    self.set_srs_frequency(self.frequency+j*float(self.rf_freq))
                    time.sleep(.3)

                if self.mode != 'Repeat':               
                    params[-1] = t[i]

                mean_pmt_count = 0.0
                self.artiq.program_pulse_sequence("e2_rabi_flop.py", keys, params)
                counts = self.artiq.get_exp_counts()

                try:
                    counts = self.artiq.get_exp_counts()
                    pmt_counts = counts[1]

                except:
                    print('failed to get counts')

                if j == 0:
                    hist_counts = pmt_counts
                self.disc = self.pv.get_parameter('StateReadout','state_readout_threshold')
                mean_pmt_count = np.mean(pmt_counts)
                bright = np.where(pmt_counts >= self.disc)
                fid = float(len(bright[0]))/len(pmt_counts)
                fid_arr[j] = fid
                #fid_arr = np.insert(fid_arr,0,t[i],axis=0)
                # If we are in repeat save the data point and rerun the point in the while loop
            if self.mode == 'Repeat':
                if self.sb_num == 0:
                    self.dv.add(t[i], fid_arr[0], context = self.c_prob)
                if self.sb_num == 1:
                    self.dv.add(t[i], fid_arr[0], fid_arr[1], context = self.c_prob)
                
                data = np.column_stack((np.arange(len(hist_counts)),hist_counts))
                self.dv.add(data, context = self.c_hist)
                self.dv.add_parameter('hist'+str(i) + 'c' + str(int(self.cycles)), \
                              True, context = self.c_hist)
                continue
            if self.sb_num == 0:
                self.dv.add(t[i], fid_arr[0], context = self.c_prob)
            if self.sb_num == 1:
                self.dv.add(t[i], fid_arr[0], fid_arr[1], context = self.c_prob)
            data = np.column_stack((np.arange(len(hist_counts)),hist_counts))
            self.dv.add(data, context = self.c_hist)
            self.dv.add_parameter('hist'+str(i) + 'c' + str(int(self.cycles)), True, context = self.c_hist)
            exp_num += 1
            
        self.set_srs_state(False)
        self.set_windfreak_state(False)
        self.set_windfreak_state_2(False)


    def set_up_datavault(self):
        # set up folder
        date = datetime.datetime.now()
        year  = str(date.year)
        month = '%02d' % date.month  # Padded with a zero if one digit
        day   = '%02d' % date.day    # Padded with a zero if one digit
        trunk = year + '_' + str(month) + '_' + str(day)

        # Open new data sets for prob and saving histogram data
        self.dv.cd(['',year,month,trunk],True, context = self.c_prob)
        temp = []
        for i in range(self.sb_num+1):
            temp.append(('Probability', 'Probability_'+ str(i), 'num'))
        dataset = self.dv.new('E2RabiFlop_prob',[('num', 'arb')], temp, context = self.c_prob)
        self.grapher.plot(dataset, 'rabi_flopping', False)
        # add dv params
        for parameter in self.p:
            self.dv.add_parameter(parameter, self.p[parameter], context = self.c_prob)


        self.dv.cd(['',year,month,trunk],True, context = self.c_hist)
        dataset1 = self.dv.new('E2LaserSweep_hist',[('freq', 'MHz')], [('Counts', 'Counts', 'num')], context = self.c_hist)
        # add dv params
        for parameter in self.p:
            self.dv.add_parameter(parameter, self.p[parameter], context = self.c_hist)
        self.dv.add_parameter('Readout Threshold', self.disc, context = self.c_hist)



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
    exprt = e2_rabi_flop(cxn=cxn)
    ident = scanner.register_external_launch(exprt.name)
    exprt.execute(ident)
