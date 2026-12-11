"""
 Analyse of the spacing between consecutive laser points
 Used to choose the range of values of minDist (Question 1)
"""

import numpy as np
import matplotlib.pyplot as plt

import readDatasets as datasets

# Same scans and same range limit as in icpTest / icp
nbScans = 56
maxRange = 10

scanList = datasets.read_u2is(nbScans)

# ----- Angular step of the laser
angles = scanList[0]["angles"]
dTheta = np.median(np.abs(np.diff(angles)))
print("Number of beams per scan : {:d}".format(len(angles)))
print("Angular step dTheta : {:.5f} rad ({:.3f} deg)".format(dTheta, np.degrees(dTheta)))

# ----- Distance between consecutive valid points, for all scans
allSpacing = []   # distance between point k and point k+1
allRange = []     # mean range of the two points (to study spacing vs distance)

for scan in scanList:
    valid = scan["ranges"] < maxRange
    pts = np.array([scan["x"], scan["y"]])[:, valid]
    rng = scan["ranges"][valid]

    spacing = np.linalg.norm(np.diff(pts, axis=1), axis=0)
    allSpacing.append(spacing)
    allRange.append(0.5 * (rng[:-1] + rng[1:]))

allSpacing = np.concatenate(allSpacing)
allRange = np.concatenate(allRange)

# ----- Statistics
print("\nSpacing between consecutive points ({:d} pairs, {:d} scans)".format(len(allSpacing), nbScans))
print("  min    : {:.4f} m".format(np.min(allSpacing)))
for p in [5, 25, 50, 75, 90, 95]:
    print("  p{:<5d}: {:.4f} m".format(p, np.percentile(allSpacing, p)))
print("  max    : {:.4f} m".format(np.max(allSpacing)))
print("  mean   : {:.4f} m".format(np.mean(allSpacing)))

print("\nMedian spacing per range bin (expected ~ d * dTheta)")
bins = np.arange(0, maxRange + 1, 1.0)
for lo, hi in zip(bins[:-1], bins[1:]):
    sel = (allRange >= lo) & (allRange < hi)
    if np.any(sel):
        print("  range [{:4.1f}, {:4.1f}[ m : {:6d} pairs, median spacing {:.4f} m (d*dTheta = {:.4f} m)".format(
            lo, hi, np.count_nonzero(sel), np.median(allSpacing[sel]), 0.5 * (lo + hi) * dTheta))

# ----- Figure: histogram of spacing, with the percentiles used to choose minDist
f, ax = plt.subplots(figsize=(9, 5))

# Log bins, the distribution is very spread (from mm to meters)
logBins = np.logspace(np.log10(max(np.min(allSpacing), 1e-3)), np.log10(np.max(allSpacing)), 60)
ax.hist(allSpacing, bins=logBins, color="tab:blue")

colors = {5: "tab:green", 25: "tab:olive", 50: "tab:red", 75: "tab:orange", 90: "tab:purple"}
for p, c in colors.items():
    v = np.percentile(allSpacing, p)
    ax.axvline(v, color=c, linestyle="--", label="p{:d} = {:.3f} m".format(p, v))

ax.set_xscale("log")
ax.set_xlabel("spacing between consecutive points [m] (log scale)")
ax.set_ylabel("number of pairs")
ax.set_title("Spacing between consecutive laser points ({:d} pairs, {:d} scans)".format(len(allSpacing), nbScans))
ax.legend()

plt.tight_layout()
plt.savefig("../Figures/point_spacing.png")
print("\nFigure saved in ../Figures/point_spacing.png")
plt.show()
