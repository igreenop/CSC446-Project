import numpy as np
from engine import Engine
from node import Node
from distributions import nhpp_next_arrival

'''
written by Ian Green
'''


class Network(Engine):

    def __init__(self, config, lam, lam_max, end_time):
        self.config = config
        self.lam = lam
        self.lam_max = lam_max

        num_events = 1 + sum(c["num_servers"] for c in config.values())
        super().__init__(num_events)
 
        self.nodes = {}
        self.handlers = {1: self.arrive}
        event = 2
        for name, c in config.items():
            node = Node(self, c["num_servers"], c["service_time"], event, c.get("max_capacity"))
            self.nodes[name] = node
            for server in range(c["num_servers"]):
                self.handlers[event] = (lambda n = name, s = server: self.depart(n, s))
                event += 1

        self.entry_node = next(iter(config))
        self.num_in_system = 0
        self.num_departed = 0
        self.total_time_in_system = 0.0
        self.area_num_in_system = 0.0
        self.times_in_system = []
        self.stats_start = 0.0
        self.end_time = end_time

        self.window_len = 50.0  # Below is for Welch
        self.next_window_end = self.window_len
        self._area_total = 0.0
        self._area_prev = 0.0
        self.window_series = []

        self.time_next_event[1] = nhpp_next_arrival(self.sim_time, self.lam, self.lam_max)

    #resets stats after warmup/runs
    def reset_stats(self):
        self.num_departed = 0
        self.total_time_in_system = 0.0
        self.times_in_system = []
        self.area_num_in_system = 0.0
        self.stats_start = self.sim_time
        for node in self.nodes.values():
            node.reset_stats()

    #nhpp arrival into entry node
    def arrive(self):
        self.time_next_event[1] = nhpp_next_arrival(self.sim_time, self.lam, self.lam_max)
        self.num_in_system += 1
        self.nodes[self.entry_node].arrive(self.sim_time)

    #server finishes, pass or block to next node
    def depart(self, name, server):
        node = self.nodes[name]
        arrival_time, job = node.in_service[server]
        next = self.route(name)
        if next is None:
            node.depart(server)
            self.num_in_system -= 1 #added depart stat updates
            self.num_departed += 1
            self.total_time_in_system += self.sim_time - job
            self.times_in_system.append(self.sim_time - job)
        elif self.nodes[next].arrive(job):
            node.depart(server)
        else:
            node.status[server] = 2 # blocked
            self.time_next_event[node.first_event + server] = float('inf')
            self.nodes[next].blocked.append((name, server, next))
            return
        if self.nodes[name].blocked: # newly freed slot
            up, s, dest = self.nodes[name].blocked.pop(0)
            up_node = self.nodes[up]
            _, up_job = up_node.in_service[s]
            self.nodes[dest].arrive(up_job)
            up_node.depart(s) # retry stuck sender

    #pick next node from probabilities
    def route(self, name):
        routes = self.config[name]["routes"]
        if routes is None: #added for node 8, the sink
            return None
        u = np.random.uniform(0, 1)
        cumulative = 0.0
        for next_node, p in routes:
            cumulative += p
            if u < cumulative:
                return next_node
        return routes[-1][0]

    #update network/node time avgs and welch window
    def update_time_avg_stats(self):
        super().update_time_avg_stats()
        self.area_num_in_system += self.num_in_system * self.time_since_last_event

        #Written by Antonio Vallarta
        self._area_total += self.num_in_system * self.time_since_last_event #welch stats that dont reset from warmup
        while self.sim_time >= self.next_window_end:
            self.window_series.append((self._area_total - self._area_prev) / self.window_len)
            self._area_prev = self._area_total
            self.next_window_end += self.window_len

        for node in self.nodes.values():
            node.update_time_avg_stats(self.time_since_last_event)

    #stops based on time instead of packets
    def stop(self):
        return self.sim_time >= self.end_time