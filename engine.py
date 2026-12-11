import numpy as np
'''
written by Ian Green
'''

class Engine:

    def __init__(self, num_events):
        self.num_events = num_events
        self.sim_time = 0.0
        self.time_last_event = 0.0
        self.time_since_last_event = 0.0
        self.time_next_event = [float('inf')] * (num_events + 1)
        self.next_event_type = 0
        self.handlers = {}

    #run all events untill stop(), restarts stats once sim_time passes
    def main(self, warmup= 0.0):
        warmed = (warmup <= 0) #

        while not self.stop():
            self.timing()
            self.update_time_avg_stats()
            self.handlers[self.next_event_type]()

            if not warmed and self.sim_time >= warmup: #once hit warmup time we reset the statistics back to baseline
                self.reset_stats()
                warmed = True

        self.report()

    #advance sim_time to earliest event
    def timing(self):
        self.min_time_next_event = float('inf')
        self.next_event_type = 0

        for i in range(1, self.num_events + 1):
            if self.time_next_event[i] < self.min_time_next_event:
                self.min_time_next_event = self.time_next_event[i]
                self.next_event_type = i

        if self.next_event_type == 0:
            raise Exception("All entries in the event list are infinite.")

        self.sim_time = self.min_time_next_event

    #record time since last event
    def update_time_avg_stats(self):
        self.time_since_last_event = self.sim_time - self.time_last_event
        self.time_last_event = self.sim_time

    #stops
    def stop(self):
        return False

    #overridden in network
    def report(self):
        pass

    #variate with mean
    def expon(self, mean):
        return -mean * np.log(np.random.uniform(0, 1))
