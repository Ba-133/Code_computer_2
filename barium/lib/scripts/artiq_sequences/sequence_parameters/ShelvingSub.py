
from barium.lib.scripts.artiq_sequences.pulse_sequence import pulse_sequence



class ShelvingSub(pulse_sequence):

    required_parameters = [
                      ('ShelvingSub', 'duration'),
                      ('ShelvingSub', 'ShelvePower'),
                      ('ShelvingSub', 'RepumpPower')

                          ]

