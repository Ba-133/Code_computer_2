
from barium.lib.scripts.artiq_sequences.pulse_sequence import pulse_sequence


class CabinetCalibration(pulse_sequence):

    required_parameters = [
                      ('CabinetCalibration', 'CabinetCheck'),
                      ('CabinetCalibration', 'CabinetCheckDur'),
                      ('CabinetCalibration', 'CabinetCheckThr'),
                      ('CabinetCalibration','Cabinet_step'),
                      ('CabinetCalibration','Cabinet_gain'),
                      ('CabinetCalibration','Cabinet_bound'),
                      ('CabinetCalibration','Cabinet_cal'),
                      ('CabinetCalibration','Cabinet_fb_allpulse')
                      
                      ]


