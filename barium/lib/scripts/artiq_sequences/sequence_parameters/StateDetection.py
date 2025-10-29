
from barium.lib.scripts.artiq_sequences.pulse_sequence import pulse_sequence


class StateDetection(pulse_sequence):

    required_parameters = [
                      ('StateDetection', 'duration'),
                      ('StateDetection', 'CoolingPower'),
                      ('StateDetection', 'RepumpPower'),
                        ('StateDetection', 'Doppler_Cooling_Threshold')

                          ]
