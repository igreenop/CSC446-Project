#runs scenarios with randlambda_report * Wom number seeds and prints the tables

import sys
import random
from network import Network
import numpy as np
import distributions

'''
written by Antonio Vallarta
'''

BASE_LAM = 0.6
PEAK_LAM = 0.72
WARMUP = 500
RUN = 48000
END_TIME = WARMUP + RUN

#node configuration (name, routes, num servers, distribution, capacity for node 3)
def build_config():
    '''service time dists: {log-norm:(mean,sd), exponential:(lam), triangular:(min,mode,max), 
                            weibull:(a,b), Erlang-k:(shape, service-rate), gamma:(a, b), uniform:(a,b)}'''
    config_dict = {"n1":{"routes": [("n2",1)],              "num_servers": 3, "service_time": lambda: distributions.log_norm((4,1.2))     },
                   "n2":{"routes": [("n3",0.9),("n6",0.1)], "num_servers": 2, "service_time": lambda: distributions.exponential((0.5,))    },
                   "n3":{"routes": [("n4",0.6),("n5",0.4)], "num_servers": 4, "service_time": lambda: distributions.triangular((1,2,4)),  "max_capacity": 15},
                   "n4":{"routes": [("n7",1),],             "num_servers": 5, "service_time": lambda: distributions.weibull((1.5,6))      },
                   "n5":{"routes": [("n7",1),],             "num_servers": 3, "service_time": lambda: distributions.erlang_k((3,8))       },
                   "n6":{"routes": [("n7",1),],             "num_servers": 1, "service_time": lambda: distributions.gamma((2,5))          },
                   "n7":{"routes": [("n8",1),],             "num_servers": 4, "service_time": lambda: distributions.uniform((2,5))        },
                   "n8":{"routes": None,                    "num_servers": 1, "service_time": lambda: 0}}
    return config_dict


#seed rngs, build network and run one replication
def run(seed, lam, lam_max, end_time, warmup):
    #so each rep has unique seed, by using it's unique replication number
    random.seed(seed)
    np.random.seed(seed)

 
    net = Network(build_config(), lam, lam_max, end_time)
    net.main(warmup) #calls engine main
    return net


#print node and network stats, return the stats as a dict
def print_report(net, seed):
    stats = {}
    t = net.sim_time - net.stats_start
    print(f"\n=== seed {seed} | sim time {net.sim_time:,.1f} ===")
    print(f"{'node':<6}{'done':>10}{'avg delay':>12}{'avg in Q':>11}{'avg in sys':>12}{'util':>8}{'refused':>9}{'backpressure':>16}{'lambda':>13}{'W':>8}{'L':>8}")
    for name, n in net.nodes.items():
        avg_delay = n.total_of_delays / n.num_custs_delayed if n.num_custs_delayed else 0.0
        avg_q = n.area_num_in_q / t
        avg_sys = n.area_num_in_system / t
        util = n.area_status / (n.num_servers * t)
        backpressure = n.num_refused / n.num_arrival_attempts
        lambda_report = n.num_custs_done / t
        W = n.total_time_in_system / n.num_custs_done
        L = lambda_report * W
        print(f"{name:<6}{n.num_custs_done:>10}{avg_delay:>12.3f}{avg_q:>11.3f}{avg_sys:>12.3f}{util:>8.3f}{n.num_refused:>9}{backpressure:>16}{lambda_report:>13.2f}{W:>8.2f}{L:>8.2f}")
        if name == "n8":
            continue
        stats[f"{name} util"] = util
        stats[f"{name} Lq"] = avg_q
        stats[f"{name} L"] = avg_sys
        stats[f"{name} lam*W"] = L
        if name == "n3":
            stats["n3 block"] = backpressure
 
    avg_time = net.total_time_in_system / net.num_departed if net.num_departed else 0.0
    print(f"network: departed={net.num_departed}, "
          f"avg time in system={avg_time:.3f}, "
          f"99th percentile latency={np.percentile(net.times_in_system, 99):.3f}, "
          f"avg number in system={net.area_num_in_system / t:.3f}, "
          f"throughput={net.num_departed / t:.3f}")

    stats["throughput"] = net.num_departed / t
    stats["mean latency"] = avg_time
    stats["p99 latency"] = np.percentile(net.times_in_system, 99)
    return stats

import numpy as np

#written by Ian Green
#prints 95% confidence interval for stats from report
def print_CI(run_stats):
    n = len(run_stats)
    t_crit = 2.365  # t(0.975, 7)
    print("\n95% Confidence Intervals")
    for key in run_stats[0]:
        col = np.array([r[key] for r in run_stats])
        mean = col.mean()
        half = t_crit * col.std(ddof=1) / np.sqrt(n)
        print(f"{key:<16}[{mean - half:.4f}, {mean + half:.4f}]")

     
#written by Ian Green
#nhpp rate
def lam(t):
    x = (t - WARMUP) / RUN
    if x < 0 or x > 1:
        return BASE_LAM
    else: return BASE_LAM + (PEAK_LAM - BASE_LAM) * np.sin(np.pi * x) ** 2

#run 8 replications, print report and CI
def main():

    try:
        #num_reps = int(sys.argv[1])
        num_reps = 8
    except (IndexError, ValueError):
        print("needs an single integer input, try: \"python main.py 5\" to get 5 replications")
        sys.exit(1)
    
    seeds = []
    run_stats = []
    for x in range(1,num_reps + 1):
        seeds.append(x)

    for seed in seeds:
        net = run(seed, lam, PEAK_LAM, END_TIME, WARMUP)
        run_stats.append(print_report(net, seed))

    print_CI(run_stats)


if __name__ == "__main__":
    main()

