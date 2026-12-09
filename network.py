import numpy as np
from engine import Engine
from node import Node
from distributions import nhpp_next_arrival


class Network(Engine):

    def __init__(self, config, lam, lam_max, num_custs_required):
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
            node = Node(self, c["num_servers"], c["service_time"], event)
            self.nodes[name] = node
            for server in range(c["num_servers"]):
                self.handlers[event] = (lambda n=name, s=server: self.depart(n, s))
                event += 1

        self.entry_node = next(iter(config))
        self.num_in_system = 0
        self.num_departed = 0
        self.total_time_in_system = 0.0
        self.area_num_in_system = 0.0
        self.times_in_system = []

        self.time_next_event[1] = nhpp_next_arrival(self.sim_time, self.lam, self.lam_max)

    def arrive(self):
        self.time_next_event[1] = nhpp_next_arrival(self.sim_time, self.lam, self.lam_max)
        self.num_in_system += 1
        self.nodes[self.entry_node].arrive(self.sim_time)

    def depart(self, name, server):
        arrival_time = self.nodes[name].depart(server)
        next_node = self.route(name)
        if next_node is None:
            self.num_departed += 1
            self.num_in_system -= 1
            self.total_time_in_system += self.sim_time - arrival_time
            self.times_in_system.append(self.sim_time - arrival_time)
        else:
            self.nodes[next_node].arrive(arrival_time)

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
        return self.num_departed >= self.num_custs_required

    def report(self):
        self.results = {
            "avg_time_in_system": self.total_time_in_system / self.num_departed,
            "avg_num_in_system": self.area_num_in_system / self.sim_time,
            "throughput": self.num_departed / self.sim_time,
            "nodes": {name: node.report() for name, node in self.nodes.items()},
        }
