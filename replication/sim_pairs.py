"""Braatz-protocol paired runs: fault switched on at 8 h, 3-min sampling, 52 variables
(XMEAS 1-41, XMV 1-11). Each faulty run is paired with a nominal run of the same seed.

Usage: python sim_pairs.py <fault|0> <first_seed> <last_seed+1> <out.npz>
Seeds used: normal 30001-30012, IDV 13 31001-31040, IDV 10 32001-32040.
Simulator: github.com/jkitchin/tennessee-eastman-profbraatz, commit 9a6c8e5, Python backend."""
import os, sys, time, numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.environ.get('TEP_SRC', 'tennessee-eastman-profbraatz/src'))
from tep.simulator import TEPSimulator

HOURS = 14.0
def run(args):
    seed, fault = args
    sim = TEPSimulator(random_seed=seed, backend='python')
    sim.initialize()
    dist = {fault: (8.0, 1)} if fault else None
    r = sim.simulate(duration_hours=HOURS, disturbances=dist, record_interval=180)
    x = np.hstack([r.measurements, r.manipulated_vars[:, :11]])
    return seed, fault, x, r.shutdown

if __name__ == '__main__':
    fault = int(sys.argv[1]); seeds = range(int(sys.argv[2]), int(sys.argv[3]))
    jobs = [(s, f) for s in seeds for f in ((0, fault) if fault else (0,))]
    t = time.time(); out = {}
    with Pool(2) as p:
        for seed, f, x, sd in p.imap_unordered(run, jobs):
            out[f'{seed}_{f}'] = x
            if sd: print('shutdown', seed, f, flush=True)
            print(f'{seed} {f} {x.shape} {time.time()-t:.0f}s', flush=True)
    np.savez_compressed(sys.argv[4], **out)
