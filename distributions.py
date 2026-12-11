#handles log-normal, triangular, gamma and uniform generators etc
import numpy as np
import math
import random


'''
Written by Antonio Vallarta
'''

#---------------------------------Need to create streams here for each type of distribution here, to make it so theyre CRN




#---------------------------------Below is all service time calculations for all 7 distributions
def nhpp_next_arrival(t, lam, lam_max):
    while True:
        t += np.random.exponential(1 / lam_max)
        if np.random.uniform() <= lam(t) / lam_max:
            return t

#logonormal varaite with rate
def log_norm(dist_vals):
    mean, sd = dist_vals
    sigma2 = math.log(1 + sd**2 / mean**2)
    mu = math.log(mean) - sigma2 / 2
    return random.lognormvariate(mu, math.sqrt(sigma2))


#exponential variate
def exponential(dist_vals):
    lam = dist_vals[0]
    return random.expovariate(lam)


#triangular variate
def triangular(dist_vals):
    lo, mode, hi = dist_vals
    return random.triangular(lo, hi, mode)


#weibull variate
def weibull(dist_vals):
    shape, scale = dist_vals
    return random.weibullvariate(scale, shape)


#erlang k varaite
def erlang_k(dist_vals):
    k, mean = dist_vals
    total = 0
    for _ in range(k):
        total += random.expovariate(k / mean)
    return total


#gamma variate
def gamma(dist_vals):
    shape, scale = dist_vals
    return random.gammavariate(shape, scale)


#uniform variate
def uniform(dist_vals):
    a, b = dist_vals
    return random.uniform(a, b)



#---------------------------------CRN val generator
def generator_trio_CRN(lam):
    '''creation of corelated random numbers using NORTA for the arrivals of Node 1'''
    rho_z = 0.8 #we can chose lambda and rho_z
    rand1, rand2, rand3 = 0,0,0
    l12 = (1 - rho_z**2)**0.5
    l32 = (rho_z - rho_z**2) / math.sqrt(1 - rho_z**2)
    l33 = math.sqrt(1 - rho_z**2 - l32**2)
    while 1: # makes norm sample then another correlated to it then inverse cdf it to uniform and exponential
        rand1 = random.gauss(0, 1)
        rand2 = random.gauss(0, 1)
        rand3 = random.gauss(0, 1)
        #hard coded the cholesky decomps to make the code way smaller
        z1 = rand1
        z2 = rho_z*z1 + l12 * rand2 #transform to correlated normals
        z3 = rho_z*rand1 + l32*rand2 + l33*rand3
        u1 = 0.5*(1 + math.erf(z1/2**0.5)) # erf does the integral for the standard normal to uniform cdf
        u2 = 0.5*(1 + math.erf(z2/2**0.5))
        u3 = 0.5*(1 + math.erf(z3/2**0.5))
        if (1 - u1) and (1 - u2) and (1 - u3): #incase we get a 0 in a log, we just run again
            yield (-math.log(1 - u1)/lam,-math.log(1 - u2)/lam,-math.log(1 - u3)/lam) # uniform to Exponential(lam)
        continue