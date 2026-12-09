import numpy as np
from engine import Engine
from node import Node
from distributions import nhpp_next_arrival


class Network(Engine):

    def __init__(self, config, lam, lam_max, num_custs_required, end_time):
        self.config = config
        self.lam = lam
        self.lam_max = lam_max
        self.num_custs_required = num_custs_required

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

        self.time_next_event[1] = nhpp_next_arrival(self.sim_time, self.lam, self.lam_max)

    def reset_stats(self):
        self.num_departed = 0
        self.total_time_in_system = 0.0
        self.times_in_system = []
        self.area_num_in_system = 0.0
        self.stats_start = self.sim_time
        for node in self.nodes.values():
            node.reset_stats()

    def arrive(self):
        self.time_next_event[1] = nhpp_next_arrival(self.sim_time, self.lam, self.lam_max)
        self.num_in_system += 1
        self.nodes[self.entry_node].arrive(self.sim_time)

    def depart(self, name, server):
        node = self.nodes[name]
        arrival_time, job = node.in_service[server]
        next = self.route(name)
        if next is None:
            node.depart(server)
        elif self.nodes[next].arrive(job):
            node.depart(server)
        else:
            node.status[server] = 2 # blocked
            self.time_next_event[node.first_event + server] = float('inf')
            self.nodes[next].blocked.append((name, server))
            return
        if self.nodes[name].blocked: # newly freed slot
            up, s = self.nodes[name].blocked.pop(0)
            self.depart(up, s) # retry stuck sender

    def route(self, name):
        routes = self.config[name]["routes"]
        u = np.random.uniform(0, 1)
        cumulative = 0.0
        for next_node, p in routes:
            cumulative += p
            if u < cumulative:
                return next_node
        return routes[-1][0]

    def update_time_avg_stats(self):
        super().update_time_avg_stats()
        self.area_num_in_system += self.num_in_system * self.time_since_last_event
        for node in self.nodes.values():
            node.update_time_avg_stats(self.time_since_last_event)

    def stop(self):
        return self.sim_time >= self.end_time