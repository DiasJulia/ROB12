"""
 Simple 2D ICP implementation
 author: David Filliat
"""

import numpy as np
from scipy.spatial import KDTree
import math


# A few helper function

def angle_wrap(a):
    """
    Keep angle between -pi and pi
    """
    return np.fmod(a + np.pi, 2*np.pi ) - np.pi


def mean_angle(angleList):
    """
    Compute the mean of a list of angles
    """

    mcos = np.mean(np.cos(angleList))
    msin = np.mean(np.sin(angleList))

    return math.atan2(msin, mcos)

def remove_close_points(dat, minDist):
    """
    Remove points that are too close to each other
    - input
    dat : 2xN array of points
    minDist : minimum distance between points
    - output
    dat_filt : 2xM array of filtered points
    """

    # Create a KDTree for the points
    tree = KDTree(dat.T)
    index_track = np.zeros(dat.shape[1], dtype=bool)  # Track which points have been removed

    # Choose the reference point and find all points that are closer than minDist
    for i in range(dat.shape[1]):
        x = dat[:, i]
        if index_track[i]:
            continue

        index = tree.query_ball_point(x, minDist)

        index.remove(i)  # remove the reference point from the list of points to remove

        index_track[index] = True  # mark the points to remove

    # Create the filtered array of points
    dat_filt = dat[:, ~index_track]

    return dat_filt

def remove_bad_matchings(dat, index, dist, r):
    """
    Remove points that are too far from their matching point
    - input
    dat : 2xN array of points
    index : array of indices of the matching points in ref
    dist : array of distances to the matching points
    r : proportion of points to keep (0.0 to 1.0)
    - output
    dat_filt : 2xK array of filtered points
    index_filt : array of indices of the matching points in ref for the filtered points
    """
    # Compute the distance threshold to keep the closest r proportion of points
    limit = np.percentile(dist, r*100)
    keep_indices = np.where(dist <= limit)[0]

    # Create the filtered arrays
    dat_filt = dat[:, keep_indices]
    index_filt = index[keep_indices]

    return dat_filt, index_filt

def remove_inconsistent_matchings(dat, index, ref, threshold):
    """
    Remove points that have discrepant distances to their neighbors in 
    the data scan in comparison to the distances between the 
    corresponding points in the reference scan.
    - input
    dat : 2xN array of points
    index : array of indices of the matching points in ref
    ref : 2xM array of reference points
    threshold : maximum allowed difference in distance between neighboring points
    - output
    dat_filt : 2xK array of filtered points
    index_filt : array of indices of the matching points in ref for the filtered points
    keep : boolean mask of the kept points (to filter other arrays, e.g. distance)
    """
    # Compute the distances between neighboring points in the data scan
    dat_distances = np.linalg.norm(np.diff(dat, axis=1), axis=0)

    # Compute the distances between the corresponding points in the reference scan
    ref_distances = np.linalg.norm(np.diff(ref[:, index], axis=1), axis=0)

    # Compute the absolute difference in distances
    distance_diff = np.abs(dat_distances - ref_distances)

    # ok_pair[k] is True if the pair of neighbors (k, k+1) is consistent (size N-1)
    ok_pair = distance_diff < threshold

    # A point is kept if it is consistent with at least one of its neighbors:
    left = np.concatenate(([False], ok_pair))
    right = np.concatenate((ok_pair, [False]))
    keep = left | right  # boolean mask of size N

    # Create the filtered arrays
    dat_filt = dat[:, keep]
    index_filt = index[keep]

    return dat_filt, index_filt, keep

def remove_duplicate_matchings(dat, index, dist):
    """
    Remove points that are matched to the same reference point
    - input
    dat : 2xN array of points
    index : array of indices of the matching points in ref
    dist : array of distances between the points and their matches
    - output
    dat_filt : 2xK array of filtered points
    index_filt : array of indices of the matching points in ref for the filtered points
    """

    # Create a boolean mask to keep track of which reference points have been matched
    seen = np.zeros(np.max(index) + 1, dtype=bool)
    keep = np.zeros(len(index), dtype=bool)

    for i in np.argsort(dist):
        idx = index[i]
        if not seen[idx]:
            keep[i] = True
            seen[idx] = True

    # Create the filtered arrays
    dat_filt = dat[:, keep]
    index_filt = index[keep]

    return dat_filt, index_filt, keep

def icp(model, data, maxIter, thres, minDist=0.0, r=1.0, threshold_pairwise=0.0, unique_matchings=False):
    """
    ICP (iterative closest point) algorithm
    Simple ICP implementation for teaching purpose
    - input
    model : scan taken as the reference position
    data : scan to align on the model
    maxIter : maximum number of ICP iterations
    thres : threshold to stop ICP when correction is smaller
    minDist : minimum distance between points to filter, 0.0 means no filtering
    threshold_pairwise : threshold for pairwise distance comparison
    unique_matchings : if True, remove duplicate matchings
    r : proportion of points to keep (0.0 to 1.0)
    - output
    R : rotation matrix
    t : translation vector
    meandist : mean point distance after convergence
    """

    print('Running ICP, ', end='')

    # Various inits
    olddist = float("inf")  # residual error
    maxRange = 10  # limit on the distance of points used for ICP

    # Create array of x and y coordinates of valid readings for reference scan
    valid = model["ranges"] < maxRange
    ref = np.array([model["x"], model["y"]])
    ref = ref[:, valid]

    # Create array of x and y coordinates of valid readings for processed scan
    valid = data["ranges"] < maxRange
    dat = np.array([data["x"], data["y"]])
    dat = dat[:, valid]

    # ----------------------- TODO ------------------------
    # Filter data points too close to each other
    # Put the result in dat_filt
    if minDist > 0.0:
        # print(dat.shape[1], "points before filtering, ", end='')
        dat_filt = remove_close_points(dat, minDist)
        # print(dat_filt.shape[1], "points after filtering")
    else:
        dat_filt = dat

    # Initialize transformation to identity
    R = np.eye(2)
    t = np.zeros((2, 1))

    # Main ICP loop
    for iter in range(maxIter):

        # ----- Find nearest Neighbors for each point, using kd-trees for speed
        tree = KDTree(ref.T)
        distance, index = tree.query(dat_filt.T)
        meandist = np.mean(distance)

        # ----- Remove duplicate matchings
        if unique_matchings:
            dat_unique, index, keep = remove_duplicate_matchings(dat_filt, index, distance)
            distance = distance[keep]  # filter distance array to keep only the valid points
        else:
            dat_unique = dat_filt

        # ----- Remove inconsistent matchings based on pairwise distances
        if threshold_pairwise > 0.0:
            dat_cons, index, keep = remove_inconsistent_matchings(dat_unique, index, ref, threshold_pairwise)
            distance = distance[keep]  # filter distance array to keep only the valid points
        else:
            dat_cons = dat_unique

        # ----------------------- TODO ------------------------
        # filter points matchings, keeping only the closest ones
        # you have to modify :
        # - 'dat_matched' with the points
        # - 'index' with the corresponding point index in ref
        if r < 1.0:
            dat_matched, index = remove_bad_matchings(dat_cons, index, distance, r)
        else:
            dat_matched = dat_cons

        # ----- Compute transform

        # Compute point mean
        mdat = np.mean(dat_matched, 1)
        mref = np.mean(ref[:, index], 1)

        # Use SVD for transform computation
        C = np.transpose(dat_matched.T-mdat) @ (ref[:, index].T - mref)
        u, s, vh = np.linalg.svd(C)
        Ri = vh.T @ u.T
        Ti = mref - Ri @ mdat

        # Apply transformation to points
        dat_filt = Ri @ dat_filt
        dat_filt = np.transpose(dat_filt.T + Ti)

        # Update global transformation
        R = Ri @ R
        t = Ri @ t + Ti.reshape(2, 1)

        # Stop when no more progress
        if abs(olddist-meandist) < thres:
            break

        # store mean residual error to check progress
        olddist = meandist

    print("finished with mean point corresp. error {:f}".format(meandist))

    return R, t, meandist
