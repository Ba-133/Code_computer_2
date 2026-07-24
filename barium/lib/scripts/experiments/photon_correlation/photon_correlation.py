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


class photon_correlation(experiment):

    name = 'Photon Correlation'

    exp_parameters = [
                      ('PhotonCorrelation', 'Collection_Time'),
                      ('PhotonCorrelation', 'Cycles')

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
        self.cxn = labrad.connect(name = 'Photon Correlation')
        self.artiq = self.cxn.artiq_server
        self.laser = self.cxn.software_laser_lock_server2()
        self.grapher = self.cxn.real_simple_grapher
        self.dv = self.cxn.data_vault
        
        # Define variables to be used
        self.p = self.parameters
        self.col_time = self.p['PhotonCorrelation.Collection_Time']
        self.repeat_num = self.p['PhotonCorrelation.Cycles']


        # Get contexts for saving the data sets
        self.c_prob = self.cxn.context()
        self.c_tags = self.cxn.context()
        self.set_up_datavault()
       

    def run(self, cxn, context):

        '''
        Main loop ------ the old pulser calls program pulse sequence with the pulse sequence file which
        then pull the required paraemters from parameter vault ---- we now retrieve the parameter vault paramaters in
        the experiment file and pass them as arguments to the artiq server and the artiq experiment sequence
        '''

        exp_num = 0
        #print("run parameters",self.p)
        keys_temp = list(self.p.keys())[:-1]
        params_temp = list(self.p.values())[:-1]
        keys = []
        params = []
        num_bins = int(100)

        for k in range(len(params_temp)):
            try:
                params.append(float(params_temp[k]))
                keys.append(keys_temp[k])
            except:
                print(k, keys_temp[k], params_temp[k])

                
        for i in range(int(1)):
            if self.pause_or_stop():
                return
            mean_pmt_count = 0.0
            s = time.time()
            #print("keys and parameters:",keys,params)

            self.artiq.program_pulse_sequence("photon_correlation.py", keys, params)
            s1 = time.time()
        
            try:
                counts = self.artiq.get_exp_counts()
                pmt_counts = counts[1]

            except:
                print('failed to get counts')

            try:
                time_tags = self.artiq.get_exp_time_tags()
                time_tags=time_tags.tolist()
##                count = 0
##                for i in range(len(time_tags)):
##                    if time_tags[i] != 0
##                        count = count+1
##                new_time_tags = np.zeros(count)
##                for i in range(len(time_tags)):
##                    if time_tags[i] != 0
##                        new_time_tags = time_tags[i]
                while time_tags and time_tags[-1] == 0:
                    time_tags.pop()
            except:
                print('failed to get counts')
            s2 = time.time()
                
            mean_pmt_count = np.mean(pmt_counts)
        
##            bins = range((num_bins))
        s3 = time.time()
        demod = demodulate(time_tags,31.4e6,self.col_time)
        print('1st sb', abs(demod),cmath.phase(demod))
        demod2 = demodulate(time_tags,2*31.4e6,self.col_time)
        print('2nd sb', abs(demod2),cmath.phase(demod2)) 
        print(num_bins)
        #print(time_tags)
        print('time tags', len(time_tags))


        low= 0

        ##import json


        f3 = time.time()
##        moment=time.strftime("%Y-%b-%d__%H_%M_%S",time.localtime())
##        with open('C:/time_tags/output'+moment+'.txt', 'w') as filehandle:
##            json.dump(time_tags, filehandle)
##        for i in range(len(time_tags)):
##            self.dv.add(1,time_tags[i],context = self.c_tags)
        f4 = time.time()
        
            
        if len(time_tags) != 0:
            low = min(time_tags)
            
        period = 4/(31.4e6)
        print(low)
        for i in range(len(time_tags)):
            if time_tags[i] >  low+period:
                time_tags[i] = (time_tags[i] % period)+low
        
        hist, bins = np.histogram(time_tags, bins = num_bins)
        
        hmean = np.mean(hist)
        hmax = np.max(hist)
        print('mean',hmean)
        f1 = time.time()
        for i in range(num_bins-1):
            #if hist[i] != 0 and hist[i] > hmax-2*hmean:
            if hist[i] > 10:
                #if bins[i]> .000193 and bins[i] < .000194:
                self.dv.add(bins[i], hist[i], context = self.c_prob)
                exp_num += 1
        f = time.time()

        print('graph time', f1-f,'sequence time', s1-s, 'pop time', s2-s1,'tag save time', f4-f3, 'total', f-s)
        

    def set_up_datavault(self):
        # set up folder
        date = datetime.datetime.now()
        year  = str(date.year)
        month = '%02d' % date.month  # Padded with a zero if one digit
        day   = '%02d' % date.day    # Padded with a zero if one digit
        trunk = year + '_' + str(month) + '_' + str(day)

        # Open new data sets for prob and saving histogram data
        self.dv.cd(['',year,month,trunk],True, context = self.c_prob)
        dataset = self.dv.new('Photon_correlation',[('time', 's')],[('Counts', 'Counts', 'num')], context = self.c_prob)
        self.grapher.plot(dataset, 'spectrum', False)
        # add dv params
        for parameter in self.p:
            self.dv.add_parameter(parameter, self.p[parameter], context = self.c_prob)

        self.dv.cd(['',year,month,trunk],True, context = self.c_tags)
        dataset1 = self.dv.new('Photon_correlation_tags',[('time', 's')], [('Counts', 'Counts', 'num')], context = self.c_tags)
        # add dv params
        for parameter in self.p:
            self.dv.add_parameter(parameter, self.p[parameter], context = self.c_tags)


        # Set live plotting


def demodulate(t_tags,freq,ct):
    h = 0
    for i in range(len(t_tags)):
         h = h+cmath.exp(1j*freq*2*np.pi*t_tags[i])
    return h


if __name__ == '__main__':
    cxn = labrad.connect()
    scanner = cxn.scriptscanner
    exprt = photon_correlation(cxn=cxn)
    ident = scanner.register_external_launch(exprt.name)
    exprt.execute(ident)
