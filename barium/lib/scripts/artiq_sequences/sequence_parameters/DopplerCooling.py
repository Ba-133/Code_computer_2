
from barium.lib.scripts.artiq_sequences.pulse_sequence import pulse_sequence


class DopplerCooling(pulse_sequence):

    required_parameters = [
                      ('DopplerCooling', 'duration'),
                      ('DopplerCooling', 'CoolingPower'),
                      ('DopplerCooling', 'RepumpPower'),
                      ('DopplerCooling', 'dc_threshold')
                          ]

