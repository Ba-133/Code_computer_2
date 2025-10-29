
from barium.lib.scripts.artiq_sequences.pulse_sequence import pulse_sequence


class StatePrep(pulse_sequence):

    required_parameters = [
                      ('StatePrep', 'duration'),
                      ('StatePrep', 'StatePrepPower'),
                      ('StatePrep', 'RepumpPower'),
                      ('StatePrep', 'Frequency'),
                      ('StatePrep', 'RF_Amplitude'),
                      ('StatePrep', 'Use_133'),
        
                          ]

