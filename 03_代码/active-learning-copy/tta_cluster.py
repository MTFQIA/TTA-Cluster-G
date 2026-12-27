"""Test-time self-supervised adaptation via monthly cluster assignment.

Adds a temporary cluster head on the encoder, trains it jointly with an anchor
classification loss from labeled data on the current month's unlabeled pool,
then discards the auxiliary head.
"""
import logging

import numpy as np
import torch
import torch.nn as nn


def cluster_tta_step(net, X_unlabeled, X_labeled, y_labeled, lab, k,
                     epochs=3, lr=1e-5, batch=256, anchor_batch=128,
                     anchor_w=10.0, shuffle_lab=False, anchor_only=False,
                     seed=0, log_prefix='[TTA]'):
    if X_unlabeled is None or len(X_unlabeled) == 0:
        return
    dev = next(net.parameters()).device
    # encoder output dimension (SimpleEncClassifier has encoder_model)
    z_dim = 128
    try:
        for m in reversed(list(net.encoder_model.modules())):
            if isinstance(m, nn.Linear):
                z_dim = int(m.out_features)
                break
    except Exception:
        pass
    aux = nn.Linear(z_dim, int(k)).to(dev)
    opt = torch.optim.Adam(list(net.parameters()) + list(aux.parameters()), lr=lr)
    ce = nn.CrossEntropyLoss()
    Xu = torch.from_numpy(np.asarray(X_unlabeled, dtype=np.float32))
    lab_use = np.asarray(lab)
    if shuffle_lab:
        lab_use = np.random.RandomState(seed).permutation(lab_use)
        print(f'{log_prefix} shuffle_lab=True seed={seed}', flush=True)
        logging.info(f'{log_prefix} shuffle_lab=True seed={seed}')
    lab_t = torch.from_numpy(np.asarray(lab_use, dtype=np.int64))
    Xl = torch.from_numpy(np.asarray(X_labeled, dtype=np.float32))
    yl = torch.from_numpy(np.asarray(y_labeled, dtype=np.int64))
    if len(Xl) == 0:
        return
    was_training = net.training
    torch.manual_seed(seed)
    net.train()
    used = 0
    u_weight = 0.0 if anchor_only else 1.0
    if anchor_only:
        print(f'{log_prefix} anchor_only=True', flush=True)
        logging.info(f'{log_prefix} anchor_only=True')
    for ep in range(epochs):
        perm = torch.randperm(len(Xu))
        for i in range(0, len(Xu), batch):
            idx = perm[i:i + batch]
            if len(idx) == 0:
                continue
            xb = Xu[idx].to(dev)
            z = net.encode(xb)
            loss_u = ce(aux(z), lab_t[idx].to(dev))
            li = torch.randint(0, len(Xl), (min(anchor_batch, len(Xl)),))
            zl = net.encode(Xl[li].to(dev))
            out = net.mlp_model(zl)
            loss_a = ce(out, yl[li].to(dev))
            loss = u_weight * loss_u + anchor_w * loss_a
            opt.zero_grad()
            loss.backward()
            opt.step()
            used += int(len(idx))
        msg = f'{log_prefix} epoch {ep + 1}/{epochs} used={used} loss_u={float(loss_u):.3f} loss_a={float(loss_a):.3f}'
        logging.info(msg)
        print(msg, flush=True)
    net.train(was_training)
    msg = f'{log_prefix} done clusters={int(k)} epochs={epochs} lr={lr} anchor_w={anchor_w}'
    logging.info(msg)
    print(msg, flush=True)
