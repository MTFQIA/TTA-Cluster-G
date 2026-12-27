"""Cluster-cap pseudo-loss selection.

Each month:
  1. cluster the unlabeled pool in an SVD space (k chosen by seed stability),
  2. rank candidate samples by the local pseudo-loss,
  3. fill the monthly budget while capping each cluster at
     max(cap_min, mult * fair share), so a single family/cluster cannot
     dominate the selected labels.
"""
import logging

import numpy as np
from sklearn.cluster import KMeans
from sklearn.decomposition import TruncatedSVD
from sklearn.metrics import adjusted_rand_score


def plan_with_structure(X, k_candidates=(10, 15, 20, 25), dim=50, seed=0,
                        log_prefix="[CLUSTER-CAP]"):
    """Fit SVD + stability-selected KMeans and return (Z, labels, svd, kmeans)."""
    n = len(X)
    d = int(min(dim, X.shape[1] - 1, n - 1))
    svd = TruncatedSVD(n_components=d, random_state=seed).fit(X)
    Z = svd.transform(X)

    best = (-1.0, None, None, None)
    for k in k_candidates:
        if k >= n:
            continue
        km0 = KMeans(n_clusters=k, n_init=10, random_state=0).fit(Z)
        lab0 = km0.labels_
        lab1 = KMeans(n_clusters=k, n_init=10, random_state=1).fit_predict(Z)
        ari = adjusted_rand_score(lab0, lab1)
        sizes = np.bincount(lab0, minlength=k)
        if sizes.min() >= 20 and ari > best[0]:
            best = (ari, k, lab0, km0)
    if best[1] is None:
        k = int(min(20, max(2, n // 200)))
        km = KMeans(n_clusters=k, n_init=10, random_state=0).fit(Z)
        lab, km = km.labels_, km
    else:
        k, lab, km = best[1], best[2], best[3]

    logging.info(f'{log_prefix} k={k}')
    return Z, lab, svd, km


def capped_fill(base_idx, lab, chosen, budget, mult=2.0, cap_min=5,
                log_prefix="[CLUSTER-CAP]"):
    """Fill the remaining budget from `base_idx`, capping each cluster at
    max(cap_min, mult * its proportional fair share)."""
    lab = np.asarray(lab)
    k = int(lab.max()) + 1
    sizes = np.bincount(lab, minlength=k)
    n = len(lab)
    caps = np.maximum(int(cap_min), np.round(mult * budget * sizes / max(n, 1))).astype(int)
    chosen = [int(i) for i in chosen]
    counts = np.bincount(lab[np.array(chosen, dtype=int)], minlength=k) if chosen else np.zeros(k, dtype=int)
    cs = set(chosen)
    out = []
    for i in base_idx:
        i = int(i)
        if i in cs:
            continue
        c = int(lab[i])
        if counts[c] >= caps[c]:
            continue
        out.append(i)
        cs.add(i)
        counts[c] += 1
        if len(chosen) + len(out) >= budget:
            break
    topup = 0
    if len(chosen) + len(out) < budget:
        for i in base_idx:
            i = int(i)
            if i in cs:
                continue
            out.append(i)
            cs.add(i)
            topup += 1
            if len(chosen) + len(out) >= budget:
                break
        logging.info(f'{log_prefix} WARNING capped fill short by {topup}; '
                     f'top-up ignored caps for these picks')
        print(f'[CLUSTER-CAP] WARNING capped fill short; top-up={topup}', flush=True)
    logging.info(f'{log_prefix} fill={len(out)} capped_clusters={int((counts >= caps).sum())} topup={topup}')
    return out, caps, counts
