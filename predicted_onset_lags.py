"""Predicted activation-to-onset lags for Tennessee Eastman random-variation faults (IDV 8-13).

The disturbance flag enters the generator only when a new piecewise-cubic segment is drawn
(teprob.cpp, tesub5/random-walk block). Segment durations h = hzero + hspan*u, u ~ U(-1, 1),
in hours; first knot at t = 0.1 h; durations do not depend on the flag.
Constants from the pinned C++ source (rcandell/tesim, commit 81a7ac9).
"""
import numpy as np

HSPAN_HZERO = {1: (0.2, 0.5), 2: (0.7, 1.0), 3: (0.25, 0.5), 4: (0.7, 1.0),
               5: (0.15, 0.25), 6: (0.15, 0.25), 7: (1.0, 2.0), 8: (1.0, 2.0)}
FAULT_PROCESSES = {8: [1, 2], 9: [3], 10: [4], 11: [5], 12: [6], 13: [7, 8]}
ACTIVATION_MIN = 18.0
N = 200_000


def predicted_lags(fault, n=N, seed=1):
    rng = np.random.default_rng(seed)
    lag = np.full(n, np.inf)
    for p in FAULT_PROCESSES[fault]:
        hspan, hzero = HSPAN_HZERO[p]
        knot = np.full(n, 6.0)  # first knot at 0.1 h
        while (m := knot < ACTIVATION_MIN).any():
            knot[m] += (hzero + hspan * rng.uniform(-1, 1, m.sum())) * 60.0
        lag = np.minimum(lag, knot - ACTIVATION_MIN)
    return np.ceil(lag)  # first sampled minute after the knot


if __name__ == "__main__":
    print("IDV  min  q25  median  q75  max  P(lag>43)  expected/64")
    for f in FAULT_PROCESSES:
        L = predicted_lags(f)
        q = np.percentile(L, [25, 50, 75])
        p = np.mean(L > 43)
        print(f"{f:>3} {L.min():4.0f} {q[0]:4.0f} {q[1]:7.0f} {q[2]:4.0f} {L.max():4.0f} {p:10.3f} {64 * p:11.1f}")
