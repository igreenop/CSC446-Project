# Welch's method: prints time and smoothed avg number in system per window over all reps
import numpy as np

from main import run, lam, BASE_LAM

#welch method for finding warm-up period
def welch(series_list, w):
    """Average across replications, then smooth with a centred moving average of radius w."""
    # Gets a list of lists, each list inside the list holds the average num in system in a certain window
    # We then 
    minimum = 100000000 #no shot theres more than 100000000 windows else itd take days for 1 run
    for s in series_list:
        if minimum > len(s):
            minimum = len(s)

    ybar = np.mean([s[:minimum] for s in series_list], axis=0) #gets list of mean for each window across all replications

    out = [] # Smoothed window vals
    for i in range(minimum - w):
        if i < w:
            out.append(np.mean(ybar[:2 * i + 1]))
        else:
            out.append(np.mean(ybar[i - w:i + w + 1]))
    return np.array(out)


#run reps at constant lambda, print smoothed window
def main():
    welch_lam = lambda t: BASE_LAM
    welch_lam_max = BASE_LAM
    end_time = 20000
    reps = 10
    window_len = 50.0  # must match Network.window_len under Welch tab in init
    w = 10
    seeds = range(100, 100 + reps)   # diff seeds instead of reusing 1-10 in main

    series = []
    for seed in seeds:
        series.append(run(seed, welch_lam, welch_lam_max, end_time, 0).window_series)
    y = welch(series, w)

    print("  time   smoothed avg in system")
    for i, val in enumerate(y):
        print(f"{i * window_len:>6.0f}   {val:.3f}")


if __name__ == "__main__":
    main()