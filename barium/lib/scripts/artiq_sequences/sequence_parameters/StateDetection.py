
from barium.lib.scripts.artiq_sequences.pulse_sequence import pulse_sequence


class StateDetection(pulse_sequence):

    required_parameters = [
                      ('StateDetection', 'duration'),
                      ('StateDetection', 'CoolingPower'),
                      ('StateDetection', 'RepumpPower'),
                      ('StateDetection', 'DetectionFrequency'),
                      ('StateDetection', 'DetectionAmplitude'),
                      ('StateDetection', 'CoolingFrequency'),
                      ('StateDetection', 'CoolingAmplitude'),
                      ('StateDetection', 'ChangeFrequency'),
                      ('StateDetection', 'State_Detection_Threshold'),
                      ('StateDetection', 'Use_Time_Tags')
                          ]
