import labrad
from twisted.internet.defer import inlineCallbacks, returnValue
from common.lib.servers.script_scanner.experiment import experiment

from labrad.units import WithUnit
import numpy as np
from config.multiplexerclient_config import multiplexer_config
import time
import socket
import os
import datetime as datetime
import cmath

class parametric_excitation(experiment):

    name = 'Parametric Excitation '

    exp_parameters = [
                      ('ParametricExcitation', 'Collection_Time'),
                      ('ParametricExcitation', 'Cycles'),
                      ('ParametricExcitation', 'Modulation_Amplitude'),
                      ('ParametricExcitation', 'Start_Frequency'),
                      ('ParametricExcitation', 'Stop_Frequency'),
                      ('ParametricExcitation', 'Frequency_Step')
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
        self.cxn = labrad.connect(name = 'Parametric Excitation')
        self.artiq = self.cxn.artiq_server
        self.laser = self.cxn.software_laser_lock_server2()
        self.grapher = self.cxn.real_simple_grapher
        self.dv = self.cxn.data_vault
        
        # Define variables to be used
        self.p = self.parameters
        self.col_time = self.p['ParametricExcitation.Collection_Time']
        self.repeat_num = self.p['ParametricExcitation.Cycles']
        self.start_frequency = self.p['ParametricExcitation.Start_Frequency']
        self.stop_frequency = self.p['ParametricExcitation.Stop_Frequency']
        self.step_frequency = self.p['ParametricExcitation.Frequency_Step']

        # Get contexts for saving the data sets
        self.c_prob = self.cxn.context()
        self.c_arg = self.cxn.context()
        self.set_up_datavault()
       

    def run(self, cxn, context):

        '''
        Main loop ------ the old pulser calls program pulse sequence with the pulse sequence file which
        then pull the required paraemters from parameter vault ---- we now retrieve the parameter vault paramaters in
        the experiment file and pass them as arguments to the artiq server and the artiq experiment sequence
        '''


        freq = np.linspace(float(self.start_frequency),float(self.stop_frequency),\
                    int((abs(float(self.stop_frequency)-float(self.start_frequency))/float(self.step_frequency)) +1))

        exp_num = 0

        keys_temp = list(self.p.keys())[:-1]
        keys_temp.append('freq')
        params_temp = list(self.p.values())[:-1]
        params_temp.append(float(self.start_frequency))
        keys = []
        params = []
        num_bins = int(500)

        for k in range(len(params_temp)):
            try:
                params.append(float(params_temp[k]))
                keys.append(keys_temp[k])
            except:
                print(k, keys_temp[k], params_temp[k])


                


                
        for i in range(len(freq)):
            if self.pause_or_stop():
                return
            mean_pmt_count = 0.0
            s = time.time()
            params[-1] = freq[i]
            self.artiq.program_pulse_sequence("parametric_excitation.py", keys, params)

            try:
                counts = self.artiq.get_exp_counts()
                pmt_counts = counts[1]

            except:
                print('failed to get counts')
            
            s3 = time.time()
            try:
                time_tags = self.artiq.get_exp_time_tags()
                time_tags=time_tags.tolist()
                while time_tags and time_tags[-1] == 0:
                    time_tags.pop()
            except:
                print('failed to get counts')
                
            mean_pmt_count = np.mean(pmt_counts)
        
            s2 = time.time()
            f1 = time.time()
            low= 0


            
##            if len(time_tags) != 0:
##                low = min(time_tags)
##            period = 4/(freq[i]*1e6)
##            for z in range(len(time_tags)):
##                if time_tags[z] >  low+period:
##                    time_tags[z] = time_tags[z] % period+low
##            
##            hist, bins = np.histogram(time_tags, bins = num_bins)
##            hmean = np.mean(hist)
##            hmax = np.max(hist)
##            f1 = time.time()
##            for j in range(num_bins-1):
##                if hist[i] != 0:
##                #if hist[j] > 10:
##                    self.dv.add(bins[j], i*20+hist[j], context = self.c_prob)
##                    exp_num += 1



            ##switch to just graphing the demodulation amplitude
            demod = demodulate(time_tags,freq[i],self.col_time)
            self.dv.add(freq[i], abs(demod), context = self.c_prob)
            self.dv.add(freq[i], cmath.phase(demod), context = self.c_arg)

        f = time.time()
        print('graph time', f1-f,'sequence time', s3-s, 'count_time', s2-s, 'total', f-s)
        

    def set_up_datavault(self):
        # set up folder
        date = datetime.datetime.now()
        year  = str(date.year)
        month = '%02d' % date.month  # Padded with a zero if one digit
        day   = '%02d' % date.day    # Padded with a zero if one digit
        trunk = year + '_' + str(month) + '_' + str(day)

        # Open new data sets for prob and saving histogram data
        self.dv.cd(['',year,month,trunk],True, context = self.c_prob)
        dataset = self.dv.new('Parametric_Excitation',[('time', 's')],[('Counts', 'Counts', 'num')], context = self.c_prob)
        self.grapher.plot(dataset, 'spectrum', False)
        # add dv params
        for parameter in self.p:
            self.dv.add_parameter(parameter, self.p[parameter], context = self.c_prob)

        self.dv.cd(['',year,month,trunk],True, context = self.c_arg)
        dataset1 = self.dv.new('Parametric_Excitation_Phase',[('freq', 'MHz')], [('Counts', 'Counts', 'num')], context = self.c_arg)
        # add dv params
        for parameter in self.p:
            self.dv.add_parameter(parameter, self.p[parameter], context = self.c_arg)
        
        # Set live plotting
        self.grapher.plot(dataset1, 'mm_compensation', False)


def demodulate(t_tags,freq,ct):
    h = 0
    for i in range(len(t_tags)):
         h = h+cmath.exp(1j*freq*1e6*2*np.pi*t_tags[i])
    #h = abs(h)
    return h


if __name__ == '__main__':
    cxn = labrad.connect()
    scanner = cxn.scriptscanner
    exprt = parametric_excitation(cxn=cxn)
    ident = scanner.register_external_launch(exprt.name)
    exprt.execute(ident)
