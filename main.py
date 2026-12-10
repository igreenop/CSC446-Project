#runs scenarios with random number seeds and prints the tables

from network import Network
import distributions


def main():
    start_time, cur_time, end_time = 0,0,84000000

    #service time dists: {log-norm:(mean,sd), exponential:(lam), triangular:(min,mode,max), 
    #                    weibull:(a,b), Erlang-k:(shape, service-rate), gamma:(a, b), uniform:(a,b)}
    config_dict = {"n1":{"routes": [("n2",1)],              "num_servers": 3, "dist": "log-norm",    "dist_vals": (4,1.2)},
                   "n2":{"routes": [("n3",0.9),("n6",0.1)], "num_servers": 2, "dist": "exponential", "dist_vals": (0.5)  },
                   "n3":{"routes": [("n4",0.6),("n5",0.4)], "num_servers": 4, "dist": "triangular",  "dist_vals": (1,2,4), "max_capacity": 15},
                   "n4":{"routes": [("n7",1),],             "num_servers": 5, "dist": "weibull",     "dist_vals": (1.5,6)},
                   "n5":{"routes": [("n7",1),],             "num_servers": 3, "dist": "erlang-k",    "dist_vals": (3,8)  },
                   "n6":{"routes": [("n7",1),],             "num_servers": 1, "dist": "gamma",       "dist_vals": (2,5)  },
                   "n7":{"routes": [("n8",1),],             "num_servers": 4, "dist": "uniform",     "dist_vals": (2,5)  },
                   "n8":{"routes": None,                    "num_servers": 1, "dist": None,          "dist_vals": None   }}
    lam = 1
    lam_max = 2
    Network thing = Network(config_dict["n1"], lam, lam_max, num_custs_required, end_time)

    generate_CRN_arrivals = distributions.generator_trio_CRN(lam) #returns a tuple of 3 CRNs

    while (cur_time < end_time):
        #main loop? or diff while condition if we do same as assignments where time is controlled by hte generators and theres a next event thingy
        arrivals = next(generate_CRN_arrivals)
        future_event_list.append(arrivals[0],arrivals[1],arrivals[2])
        service_time = 0



        match c["dist"]: #have all in same file as to have one place to change seed
            case "log-norm":
                service_time = distributions.log_norm(c["dist_vals"])
            case "exponential":
                service_time = distributions.exponential(c["dist_vals"])
            case "triangular":
                service_time = distributions.triangular(c["dist_vals"])
            case "weibull":
                service_time = distributions.weibull(c["dist_vals"])
            case "erlang-k":
                service_time = distributions.erlang_k(c["dist_vals"])
            case "gamma":
                service_time = distributions.gamma(c["dist_vals"])
            case "uniform":
                service_time = distributions.uniform(c["dist_vals"])
            case None:
                xyz
 where time is controlled by hte generators and theres a next event thingy
        arrivals = next(generate_CRNs)
        future_event_list.append(arrivals[0],arrivals[1],arrivals[2])
