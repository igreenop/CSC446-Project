class Node:
    '''
    written by Ian Green
    simple node structure, keeps track of stats per node, and tracks if the node has been blocked (node 3 specific)
    '''

    def __init__(self, sim, num_servers, service_time, first_event, max_capacity = None):
        self.sim = sim
        self.num_servers = num_servers
        self.service_time = service_time
        self.first_event = first_event

        self.status = [0] * num_servers
        self.in_service = [None] * num_servers
        self.start_service_time = [0.0] * num_servers
        self.num_in_q = 0
        self.time_arrival = []
        self.max_capacity = max_capacity

        self.num_custs_done = 0
        self.num_custs_delayed = 0
        self.total_of_delays = 0.0
        self.total_service_time = 0.0
        self.total_time_in_system = 0.0
        self.area_num_in_q = 0.0
        self.area_num_in_system = 0.0
        self.area_status = 0.0
        self.blocked = []
        self.area_blocked = 0.0
        self.num_arrival_attempts = 0
        self.num_refused = 0
        self.stats_start = 0.0

    #resets stats after warmup/runs
    def reset_stats(self):
        self.num_custs_done = 0
        self.num_custs_delayed = 0
        self.total_of_delays = 0.0
        self.total_service_time = 0.0
        self.total_time_in_system = 0.0
        self.area_num_in_q = 0.0
        self.area_num_in_system = 0.0
        self.area_status = 0.0

        self.area_blocked = 0.0
        self.num_refused = 0
        self.num_arrival_attempts = 0

        self.stats_start = self.sim.sim_time


    #puts a job onto queue, schedule based on delay and arrival time
    def start_service(self, server, arrival_time, job):
        self.status[server] = 1
        self.in_service[server] = (arrival_time, job)
        self.start_service_time[server] = self.sim.sim_time
        self.total_of_delays += self.sim.sim_time - arrival_time
        self.num_custs_delayed += 1
        self.sim.time_next_event[self.first_event + server] = self.sim.sim_time + self.service_time()

    #accepts a job into a queue, false if blocked
    def arrive(self, job = None):
        self.num_arrival_attempts += 1
        if self.max_capacity is not None and self.num_in_q >= self.max_capacity:
            self.num_refused += 1
            return False
        for server in range(self.num_servers):
            if self.status[server] == 0:
                self.start_service(server, self.sim.sim_time, job)
                return True
        self.num_in_q += 1
        self.time_arrival.append((self.sim.sim_time, job))
        return True

    def depart(self, server):
        arrival_time, job = self.in_service[server]
        self.total_service_time += self.sim.sim_time - self.start_service_time[server]
        self.total_time_in_system += self.sim.sim_time - arrival_time
        self.num_custs_done += 1

        if self.num_in_q == 0:
            self.status[server] = 0
            self.in_service[server] = None
            self.sim.time_next_event[self.first_event + server] = float('inf')
        else:
            self.num_in_q -= 1
            first_arrival, first_job = self.time_arrival.pop(0)
            self.start_service(server, first_arrival, first_job)

        return job

    #add area under queue length + num in node + blocked
    def update_time_avg_stats(self, time_since_last_event):
        busy = self.status.count(1)
        blocked = self.status.count(2)
        self.area_num_in_q += self.num_in_q * time_since_last_event
        self.area_num_in_system += (self.num_in_q + busy + blocked) * time_since_last_event
        self.area_status += busy * time_since_last_event
        self.area_blocked += blocked * time_since_last_event

