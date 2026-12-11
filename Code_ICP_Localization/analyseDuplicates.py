"""
 Analysis for the extension (one-to-one matching): how many duplicate
 matchings are there after alignment, and where are they?

 Hypothesis (from Q4): points of dat without a real correspondence in ref
 (parts seen only by one scan) all fall on the same ref point (e.g. the end
 of a wall), so several dat points share one ref point.

 For each test (same random draws as icpTest.py, seed 0):
   1. align the scan on the reference with the ICP (r = 0.9)
   2. match each point of the aligned scan to its nearest neighbor in ref
   3. a "duplicate" is a dat point whose ref point is also used by a closer
      dat point (it is the point the one-to-one filter would remove)
 Then compare the matching distance of duplicates and of the other points.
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
far = 0.1  # a matching longer than this is considered "without correspondence"

scanList = datasets.read_u2is(56)
scanOriginal = scanList[55]

dist_dup, dist_uni = [], []
n_points, n_dup, n_far, n_far_dup = 0, 0, 0, 0
for a in range(nb_test):
    # Same random draws as icpTest.py
    idref = np.random.randint(50)
    refscan = scanList[idref]
    randT = np.random.rand(2, 1) - 0.5
    randR = 0.6*np.random.rand() - 0.3
    R = np.array([[math.cos(randR), -math.sin(randR)], [math.sin(randR), math.cos(randR)]])
    scan = datasets.transform_scan(scanOriginal, R, randT)

    # 1. Align with ICP (r = 0.9), hiding the ICP prints
    with contextlib.redirect_stdout(io.StringIO()):
        R, t, error = icp.icp(refscan, scan, 200, 1e-7, 0.0, 0.9)
    scan = datasets.transform_scan(scan, R, t)

    ref = np.array([refscan["x"], refscan["y"]])[:, refscan["ranges"] < maxRange]
    dat = np.array([scan["x"], scan["y"]])[:, scan["ranges"] < maxRange]

    # 2. Nearest neighbor matching on the aligned scans
    distance, index = KDTree(ref.T).query(dat.T)

    # 3. Duplicates = points removed by the one-to-one filter
    _, _, keep = icp.remove_duplicate_matchings(dat, index, distance)
    dup = ~keep

    dist_dup.append(distance[dup])
    dist_uni.append(distance[keep])
    n_points += dat.shape[1]
    n_dup += dup.sum()
    n_far += (distance > far).sum()
    n_far_dup += (dup & (distance > far)).sum()


dist_dup = np.concatenate(dist_dup)
dist_uni = np.concatenate(dist_uni)

print("{} points in {} tests".format(n_points, nb_test))
print("duplicates: {} ({:.1f}% of the points)".format(n_dup, 100*n_dup/n_points))
print("median matching distance: duplicates {:.3f} m, others {:.3f} m".format(
    np.median(dist_dup), np.median(dist_uni)))
print("matchings longer than {} m: {} ({:.1f}% of the points)".format(far, n_far, 100*n_far/n_points))
print("  of which duplicates: {} ({:.1f}%)".format(n_far_dup, 100*n_far_dup/max(n_far, 1)))
print("short matchings (<= {} m) that are duplicates: {:.1f}%".format(
    far, 100*(n_dup - n_far_dup)/max(n_points - n_far, 1)))

# Figure: histogram of the matching distances
fig, ax2 = plt.subplots(figsize=(9, 5))

bins = np.logspace(-4, 1, 50)
ax2.hist(np.clip(dist_uni, 1e-4, None), bins=bins, alpha=0.6, color="0.5", label="unique matchings")
ax2.hist(np.clip(dist_dup, 1e-4, None), bins=bins, alpha=0.7, color="tab:red", label="duplicates")
ax2.axvline(far, color="k", linestyle="--", label="{} m".format(far))
ax2.set_xscale("log")
ax2.set_xlabel("matching distance (m)   [log scale]")
ax2.set_ylabel("number of points")
ax2.set_title("Matching distance after alignment ({} tests, ICP r = 0.9)".format(nb_test), fontsize=10)
ax2.legend(fontsize=8)

plt.tight_layout()
plt.savefig("../Figures/duplicate_matchings.png", dpi=120)
plt.show()
