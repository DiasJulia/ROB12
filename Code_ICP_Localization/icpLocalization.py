"""
 Simple ICP localisation demo
 Compute position of each scan using ICP
 with respect to the previous one
 author: David Filliat
"""

import readDatasets as datasets
import matplotlib.pyplot as plt
import icp
import numpy as np
import copy
import time

# Reading data
#scanList = datasets.read_fr079(0)
scanList = datasets.read_u2is(0)

# Copy for reference display
odomScanList = copy.deepcopy(scanList)

# Parameters for scan processing
minScan = 1
step = 5
maxScan = len(scanList)-step

# Init displays
f, (ax1, ax2) = plt.subplots(1, 2, sharey=True,figsize=(14, 7))

# Define random seed for reproducibility
np.random.seed(0)

c = np.random.rand(3,)
ax1.scatter(odomScanList[minScan]["x"], odomScanList[minScan]["y"], color=c, s=1)
ax1.scatter(odomScanList[minScan]["pose"][0], odomScanList[minScan]["pose"][1], color=c, s=3)
ax1.axis([-5.5, 12.5, -12.5, 6.5])
ax1.set_title('Pose from raw odometry')
ax2.scatter(scanList[minScan]["x"], scanList[minScan]["y"], color=c, s=1)
ax2.scatter(scanList[minScan]["pose"][0], scanList[minScan]["pose"][1], color=c, s=3)
ax2.axis([-5.5, 12.5, -12.5, 6.5])
ax2.set_title('Pose after ICP correction')
plt.pause(0.1)

minDist = 0.0  # minimum distance between points to filter, 0.0 means no filtering
r = 1.0  # proportion of points to keep (0.0 to 1.0)
threshold_pairwise = 0.105  # threshold for pairwise distance comparison
unique_matchings = False  # if True, remove duplicate matchings

time_icp_total = 0.0

time_start = time.perf_counter()
for a in range(minScan, maxScan, step):
    s1 = scanList[a]
    s2 = scanList[a+step]
    # perform ICP
    time_icp_start = time.perf_counter()
    R, t, error = icp.icp(s1, s2, 200, 1e-7, minDist, r, threshold_pairwise, unique_matchings)
    time_icp_elapsed = time.perf_counter() - time_icp_start
    time_icp_total += time_icp_elapsed

    # correct future scans
    for b in range((a+step), maxScan, step):
        scanList[b] = datasets.transform_scan(scanList[b], R, t)

    # Display
    c = np.random.rand(3,)
    ax1.scatter(odomScanList[a+step]["x"], odomScanList[a+step]["y"], color=c, s=1)
    ax1.scatter(odomScanList[a+step]["pose"][0], odomScanList[a+step]["pose"][1], color=c, s=3)
    ax2.scatter(scanList[a+step]["x"], scanList[a+step]["y"], color=c, s=1)
    ax2.scatter(scanList[a+step]["pose"][0], scanList[a+step]["pose"][1], color=c, s=3)
    #plt.pause(0.1)
time_elapsed = time.perf_counter() - time_start
print("ICP localization done in {:.2f} ms".format(1000*time_elapsed))
steps = len(range(minScan, maxScan, step))
print("Mean ICP time per step: {:.2f} ms".format(1000*time_icp_total/steps))

plt.savefig("../Figures/icp_localization_minDist_{}_r_{}_step_{}_threshold_{}_{}.png".format(minDist, r, step, threshold_pairwise, unique_matchings))
print("Press Q in figure to finish...")
plt.show()
