
from barium.lib.scripts.artiq_sequences.pulse_sequence import pulse_sequence



class KnillSub(pulse_sequence):

    required_parameters = [
                      ('KnillSub', 'pi_time')
                      ]

