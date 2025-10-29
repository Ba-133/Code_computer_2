
from barium.lib.scripts.artiq_sequences.pulse_sequence import pulse_sequence



class MicrowavesSub(pulse_sequence):

    required_parameters = [
                      ('MicrowavesSub', 'Pulse_Duration'),
                      ('MicrowavesSub', 'Frequency'),
                      ('MicrowavesSub', 'RF_Amp'),
                      ('MicrowavesSub', 'RF_Att'),
                          ]

