#runs scenarios with random number seeds and prints the tables

import random
from engine import Engine
from math import erf, log, sin, pi, sqrt

seed = 42
random.seed(seed)

#Generater for a tuple trio of CRN correlated vals

def generator_trio_CRN():
    '''creation of corelated random numbers using NORTA for the arrivals of Node 1'''
    lam, rho_z = 10, 0.8 #we can chose lambda and rho_z
    rand1, rand2, rand3 = 0,0,0
    l12 = (1 - rho_z**2)**0.5
    l32 = (rho_z - rho_z**2) / sqrt(1 - rho_z**2)
    l33 = sqrt(1 - rho_z**2 - l32**2)
    while 1: # makes norm sample then another correlated to it then inverse cdf it to uniform and exponential
        rand1 = random.gauss(0, 1)
        rand2 = random.gauss(0, 1)
        rand3 = random.gauss(0, 1)
        #hard coded the cholesky decomps to make the code way smaller
        z1 = rand1
        z2 = rho_z*z1 + l12 * rand2 #transform to correlated normals
        z3 = rho_z*rand1 + l32*rand2 + l33*rand3
        u1 = 0.5*(1 + erf(z1/2**0.5)) # erf does the integral for the standard normal to uniform cdf
        u2 = 0.5*(1 + erf(z2/2**0.5))
        u3 = 0.5*(1 + erf(z3/2**0.5))
        if (1 - u1) and (1 - u2) and (1 - u3): #incase we get a 0 in a log, we just run again
            yield (-log(1 - u1)/lam,-log(1 - u2)/lam,-log(1 - u3)/lam) # uniform to Exponential(lam)
        continue

def non_homogen_coefficient(time):
    '''making the sine wave function to make the arrival non homogeneous based on the discrete time in 1ms, bouncing from 0 to 1 [0,1] and returns'''
    #TODO: make this actually fit the project xd, prolly
    wavelength_coeff = 10 #controls how often we want the peaks, defaulted currently to 10 ms
    return (sin(2 * pi * time / wavelength_coeff) + 1)/2


def main():
    #TODO: call the stuffs
    start_time, cur_time, end_time = 0,0,84000000
    mean,
    Engine s1_ingress, s2_ingress, s3_ingress = Engine(), Engine(), Engine()
    generate_CRNs = generator_trio_CRN()

    while (cur_time < end_time):
        #main loop? or diff while condition if we do same as assignments where time is controlled by hte generators and theres a next event thingy
        arrivals = next(generate_CRNs)
        future_event_list.append(arrivals[0],arrivals[1],arrivals[2])
