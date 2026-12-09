import numpy as np

def nhpp_next_arrival(t, lam, lam_max):
    while True:
        t += np.random.exponential(1 / lam_max)
        if np.random.uniform() <= lam(t) / lam_max:
            return t