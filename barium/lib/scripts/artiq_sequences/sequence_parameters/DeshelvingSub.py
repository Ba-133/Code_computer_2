
from barium.lib.scripts.artiq_sequences.pulse_sequence import pulse_sequence


class DeshelvingSub(pulse_sequence):

    required_parameters = [
                      ('DeshelvingSub', 'duration'),
                      ('DeshelvingSub', 'CoolingPower'),
                      ('DeshelvingSub', 'RepumpPower'),
                      ('DeshelvingSub', 'DeshelvingPower')
                     
                          ]

