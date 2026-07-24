##from artiq.experiment import *
##from artiq.coredevice.edge_counter import CounterOverflow
##import time
##import numpy as np
##
##class StateDetectionTimeTags(HasEnvironment):
##
##    def build(self):
##        self.setattr_device("core")
##        self.setattr_device("core_dma")
##        self.setattr_device("PMT")
##        self.setattr_device("PMT_2")
##        self.setattr_device("ttl14")
##        self.setattr_device("ttl15")
##        self.setattr_device("ttl11")
##        self.setattr_device("ttl16")
##        self.setattr_device("ttl17")
##        self.setattr_device("PMT_counter")
##        self.setattr_device("PMT_counter_2")
##        self.setattr_device("repump_AOM")
##        self.setattr_device("cooling_AOM")
##
##
##        self.timestamp = [0.0]*1000
##    @kernel(flags={"fast-math"})
##    def run(self, dur, cool_power, repump_power, use_sb, cooling_freq, detect_freq, cooling_amp, detect_amp, change_freq):
##        num_edges= 0
##
##        self.cooling_AOM.set_att(cool_power*dB)
##        self.repump_AOM.set_att(repump_power*dB)
##
##        if change_freq:
##            self.cooling_AOM.set(detect_freq*MHz, amplitude = detect_amp)
##        
##        self.repump_AOM.sw.on()
##        self.cooling_AOM.sw.on()
##
##        delay(1*us)
##        
##        self.ttl14.off()
##        self.ttl15.on()
##        self.ttl17.on()
##        self.ttl16.off()
##        self.ttl17.off()
##        
##        delay(10*us)
##
##        t_trig_mu = now_mu()
##
##
##        gate_end_mu = self.PMT.gate_rising(dur*us)
##        delay(50*us)
##        while num_edges < 5:
##            t = self.PMT.timestamp_mu(gate_end_mu)
##            if t == -1:
##                break
##            self.timestamp[num_edges] = self.core.mu_to_seconds(t-t_trig_mu)
##            num_edges += 1
##        
####        self.PMT_counter.gate_rising(dur*us)
##
####        self.PMT_counter_2.gate_rising(dur*us)
##
##        if change_freq:
##            self.cooling_AOM.set(cooling_freq*MHz, amplitude = cooling_amp)
##
##    def set_params(self, dur):
##        self.dc_duration = dur
##        self.timestamp = [0.0]*1000
##
##    @kernel(flags={"fast-math"})
##    def fetch_count(self) -> TInt32:
##        """
##        Convenience function so that users don't have to separately instantiate the PMT
##        device object to read counts.
##        """
##        y = self.PMT_counter_2.fetch_count()
##        x = self.PMT_counter.fetch_count()
##        return x + y
##
##    def fetch_time_tags(self):
##        return self.timestamp



from artiq.experiment import *


class StateDetectionTimeTags(HasEnvironment):

    def build(self):
        self.setattr_device("core")
        self.setattr_device("core_dma")
        self.setattr_device("PMT")
        self.setattr_device("PMT_2")

        self.setattr_device("ttl11")
        self.setattr_device("ttl14")
        self.setattr_device("ttl15")
        self.setattr_device("ttl16")
        self.setattr_device("ttl17")

        self.setattr_device("PMT_counter")
        self.setattr_device("PMT_counter_2")

        self.setattr_device("repump_AOM")
        self.setattr_device("cooling_AOM")

    @kernel(flags={"fast-math"})
    def run(
        self,
        dur,
        cool_power,
        repump_power,
        use_sb,
        cooling_freq,
        detect_freq,
        cooling_amp,
        detect_amp,
        change_freq,
        timestamps,
        write_index
    ) -> TInt32:
        """
        Perform state detection and write time tags into the supplied
        fixed-size timestamp buffer.

        Returns the number of timestamps written during this detection.
        """

        num_edges = 0
        num_edges_2 = 0

        self.cooling_AOM.set_att(cool_power * dB)
        self.repump_AOM.set_att(repump_power * dB)

        if change_freq:
            self.cooling_AOM.set(
                detect_freq * MHz,
                amplitude=detect_amp
            )

        self.repump_AOM.sw.on()
        self.cooling_AOM.sw.on()

        delay(1 * us)

        self.ttl14.off()
        self.ttl15.on()
        self.ttl16.off()

        # The original on/off calls had the same RTIO timestamp.
        self.ttl17.on()
        delay(1 * us)
        self.ttl17.off()

        delay(10 * us)

        # Beginning of the PMT detection gate.
        t_trig_mu = now_mu()

        # gate_rising advances the RTIO timeline to the end of the gate.
        gate_end_mu = self.PMT.gate_rising(dur * us)
        gate_end_mu_2 = self.PMT_2.gate_rising(dur * us)
        delay(50*us)
        # Read at most twenty photons from this detection cycle.
        while num_edges < 20:
            if write_index + num_edges >= len(timestamps):
                break

           # t = self.PMT.timestamp_mu(gate_end_mu)
            t = self.PMT.timestamp_mu(gate_end_mu)

            # No more rising edges before gate_end_mu.
            if t == -1:
                break

            timestamps[write_index + num_edges] = \
                self.core.mu_to_seconds(t - t_trig_mu)

            num_edges += 1

##        gate_end_mu = self.PMT_counter.gate_rising(dur * us)
##        delay(50*us)
##        while num_edges < 20:
##            if write_index + num_edges >= len(timestamps):
##                break
##
##           # t = self.PMT.timestamp_mu(gate_end_mu)
##            t = self.PMT_counter.fetch_timestamped_count(gate_end_mu)
##
##            # No more rising edges before gate_end_mu.
##            if t == -1:
##                break
##
##            timestamps[write_index + num_edges] = \
##                self.core.mu_to_seconds(t - t_trig_mu)
##
##            num_edges += 1
            

        while num_edges_2 < 20:
            if write_index + num_edges_2 >= len(timestamps):
                break

           # t = self.PMT.timestamp_mu(gate_end_mu)
            t_2 = self.PMT_2.timestamp_mu(gate_end_mu_2)

            # No more rising edges before gate_end_mu.
            if t_2 == -1:
                break

            timestamps[write_index + num_edges + num_edges_2] = \
                self.core.mu_to_seconds(t_2 - t_trig_mu)

            num_edges_2 += 1

        num_edges=num_edges+num_edges_2
        # timestamp_mu may have blocked while waiting for the PMT gate.
        # Restore RTIO slack before performing another DDS operation.
        self.core.break_realtime()

        if change_freq:
            self.cooling_AOM.set(
                cooling_freq * MHz,
                amplitude=cooling_amp
            )

        return num_edges

    @kernel(flags={"fast-math"})
    def fetch_count(self) -> TInt32:
        y = self.PMT_counter_2.fetch_count()
        x = self.PMT_counter.fetch_count()
        return x + y
