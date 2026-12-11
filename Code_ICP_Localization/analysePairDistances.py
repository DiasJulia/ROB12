"""
 Analysis for Q4: how much do the distances between neighbor points change
 between a scan and its matched points, when the matchings are (mostly) correct?

 For each test (same random draws as icpTest.py, seed 0):
   1. align the scan on the reference with the ICP (r = 0.9, no other filter)
   2. match each point of the aligned scan to its nearest neighbor in ref
   3. for each pair of consecutive points (i, i+1) of the scan:
        d_dat = |dat_i - dat_i+1|
        d_ref = |ref[index_i] - ref[index_i+1]|
        diff  = |d_dat - d_ref|
 A rigid transformation preserves distances, so with perfect matchings
 diff = 0. The histogram of diff after alignment shows how big diff is for
 (mostly) correct matchings, which gives the range for the Q4 threshold.
"""

import io
import contextlib
import math
import numpy as np
import matplotlib.pyplot as plt
from scipy.spatial import KDTree

import readDatasets as datasets
import icp

np.random.seed(0)
nb_test = 20
maxRange = 10

scanList = datasets.read_u2is(56)
scanOriginal = scanList[55]

all_diff = []
for a in range(nb_test):
    # Same random draws as icpTest.py
    idref = np.random.randint(50)
    refscan = scanList[idref]
    randT = np.random.rand(2, 1) - 0.5
    randR = 0.6*np.random.rand() - 0.3
    R = np.array([[math.cos(randR), -math.sin(randR)], [math.sin(randR), math.cos(randR)]])
    scan = datasets.transform_scan(scanOriginal, R, randT)

    # 1. Align with ICP (r = 0.9, pairwise filter off), hiding the ICP prints
    with contextlib.redirect_stdout(io.StringIO()):
        R, t, error = icp.icp(refscan, scan, 200, 1e-7, 0.0, 0.9, 0.0)
    scan = datasets.transform_scan(scan, R, t)

    # Valid points, as in icp()
    ref = np.array([refscan["x"], refscan["y"]])[:, refscan["ranges"] < maxRange]
    dat = np.array([scan["x"], scan["y"]])[:, scan["ranges"] < maxRange]

    # 2. Nearest neighbor matching on the aligned scans
    _, index = KDTree(ref.T).query(dat.T)

    # 3. Distance between consecutive points, in dat and in the matched ref points
    d_dat = np.linalg.norm(np.diff(dat, axis=1), axis=0)
    d_ref = np.linalg.norm(np.diff(ref[:, index], axis=1), axis=0)
    all_diff.append(np.abs(d_dat - d_ref))

diff = np.concatenate(all_diff)

# Statistics
print("{} pairs of neighbors in {} tests".format(diff.size, nb_test))
percentiles = [25, 50, 75, 90, 95, 99]
for p in percentiles:
    print("p{}: {:.4f} m".format(p, np.percentile(diff, p)))
thresholds = [0.01, 0.02, 0.05, 0.1, 0.2]
for th in thresholds:
    print("threshold {:.2f} m: {:.1f}% of pairs accepted".format(th, 100*np.mean(diff < th)))

# Histogram (log x axis: values go from ~0 to several meters)
bins = np.logspace(-4, 1, 60)
plt.figure(figsize=(9, 5))
plt.hist(np.clip(diff, 1e-4, None), bins=bins, color="tab:blue", alpha=0.8)
plt.xscale("log")
colors = ["tab:green", "tab:orange", "tab:red", "tab:purple"]
for p, c in zip([50, 75, 90, 95], colors):
    v = np.percentile(diff, p)
    plt.axvline(v, color=c, linestyle="--", label="p{} = {:.3f} m".format(p, v))
plt.xlabel(r"$|d_{dat} - d_{ref}|$ (m)   [log scale]")
plt.ylabel("number of neighbor pairs")
plt.title("Q4: difference of neighbor distances after alignment\n"
          r"$d_{dat} = |p_i - p_{i+1}|$ in the scan, $d_{ref} = |q_i - q_{i+1}|$ for their matched ref points"
          + "\n({} tests of icpTest, seed 0, ICP with r = 0.9)".format(nb_test), fontsize=10)
plt.legend()
plt.tight_layout()
plt.savefig("../Figures/pair_distance_diff.png", dpi=120)
plt.show()
