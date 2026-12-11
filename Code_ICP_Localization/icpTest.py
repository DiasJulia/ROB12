"""
 Test ICP localisation
 Apply a random displacement to a scan and check the error of the recovered position through ICP
 author: David Filliat
"""

import numpy as np
import matplotlib.pyplot as plt
import math
import time

import readDatasets as datasets
import icp

# Define random seed for reproducibility
np.random.seed(0)

# Reading some data
scanList = datasets.read_u2is(56)
scanOriginal = scanList[55]
scanTruePose = np.array([0.3620, 0.0143, 0.0483])  # Manual estimation for scan 55 of u2is dataset

# Initialise error log
nb_test = 100
poseError = np.zeros((3, nb_test))

time_start = time.process_time()
icp_total_time = 0.0
for a in range(nb_test):

    idref = np.random.randint(50)
    refscan = scanList[idref]
    # Generate random displacement and applies it to the second scan
    randT = np.random.rand(2, 1) - 0.5
    randR = 0.6*np.random.rand() - 0.3
    R = np.array([[math.cos(randR), -math.sin(randR)], [math.sin(randR), math.cos(randR)]])
    scan = datasets.transform_scan(scanOriginal, R, randT)

    # Displays initial positions
    plt.cla()
    # for stopping simulation with the esc key.
    plt.gcf().canvas.mpl_connect('key_release_event', lambda event: [exit(0) if event.key == 'escape' else None])
    plt.plot(refscan["x"], refscan["y"], "ob", label='Ref Scan')
    plt.plot(scan["x"], scan["y"], ".r", label='Scan before ICP')
    plt.axis("equal")

    # perform ICP
    minDist = 0.045  # minimum distance between points to filter, 0.0 means no filtering
    r = 0.9  # proportion of points to keep (0.0 to 1.0)
    threshold_pairwise = 0.105  # threshold for pairwise distance comparison
    icp_time_start = time.perf_counter()
    R, t, error = icp.icp(refscan, scan, 200, 1e-7, minDist, r, threshold_pairwise)
    icp_time_elapsed = time.perf_counter() - icp_time_start
    icp_total_time += icp_time_elapsed

    # Apply motion to scan
    scan = datasets.transform_scan(scan, R, t)
    poseError[:, a] = np.transpose(scan["pose"] - scanTruePose)

    # Display
    plt.axis("equal")
    plt.plot(scan["x"], scan["y"], ".g", label='Scan after ICP')
    plt.legend()
    # plt.pause(0.1)

    # Save figure
    if a % 10 == 0:
        plt.savefig("../Figures/icpTest_{:.0f}_{:.0f}_{:.0f}_{:02d}.png".format(threshold_pairwise*100, r*100, minDist*1000, a))


time_elapsed = time.process_time() - time_start
tErrors = np.sqrt(np.square(poseError[0, :]) + np.square(poseError[1, :]))
oErrors = np.sqrt(np.square(poseError[2, :]))
print("Mean (var) translation error : {:e} ({:e})".format(np.mean(tErrors), np.var(tErrors)))
print("Mean (var) rotation error : {:e} ({:e})".format(np.mean(oErrors), np.var(oErrors)))
print("Mean ICP time : {:f}".format(icp_total_time/nb_test))
print("Mean computation time : {:f}".format(time_elapsed/nb_test))
print("Press Q in figure to finish...")
plt.show()
