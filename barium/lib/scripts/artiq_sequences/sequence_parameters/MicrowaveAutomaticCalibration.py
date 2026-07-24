
from barium.lib.scripts.artiq_sequences.pulse_sequence import pulse_sequence


class MicrowaveAutomaticCalibration(pulse_sequence):

    required_parameters = [
                      ('MicrowaveAutomaticCalibration', 'Error_Lower_Bound'),
                      ('MicrowaveAutomaticCalibration', 'Error_Upper_Bound'),
                      ('MicrowaveAutomaticCalibration', 'Error_Mean'),
                      ('MicrowaveAutomaticCalibration', 'Gain'),
                      ('MicrowaveAutomaticCalibration', 'Pulse_Number'),
                      ('MicrowaveAutomaticCalibration', 'Max_Step_Size')

                          ]

