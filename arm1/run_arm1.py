"""
Arm 1 of the analysis plan: label-free temperature correction of a frozen classifier
on one INSECTS stream.

Every setting below was chosen on the two development streams (abrupt_balanced and
incremental_balanced) and nothing else. See ANALYSIS_PLAN.md, CHANGES.md and arm1/NOTES.md.

Run from a shell:
    python arm1/run_arm1.py --stream incremental_abrupt_balanced --data DIR --out DIR --frozen-commit HASH
or from Python:
    main(stream="incremental_abrupt_balanced", data_dir=DIR, out_dir=DIR, frozen_commit=HASH)

Files are read as DIR/insects_<stream>.csv: 33 feature columns and a class code, no header
(the copies the River library downloads). The two development streams must be in DIR too,
because readings that also occur in them are left out of the primary scores.
"""
import argparse
import hashlib
import json
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import gaussian_kde, norm
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler

# ---------------------------------------------------------------- settings (frozen)
SEED = 20261221
CODES = np.array([2, 3, 4, 5, 11, 12])
NAMES = ["Ae. aegypti F", "Ae. aegypti M", "Ae. albopictus F", "Ae. albopictus M",
         "Cx. quinquefasciatus F", "Cx. quinquefasciatus M"]
DEV_STREAMS = ["abrupt_balanced", "incremental_balanced"]
CHANGE_POINTS = {
    "abrupt_balanced": [14352, 19500, 33240, 38682, 39510],
    "incremental_abrupt_balanced": [26568, 53364],
    "incremental_reoccurring_balanced": [26568, 53364],
    "gradual_balanced": [14028],
    "gradual_imbalanced": [58159],
}
H3_STREAM = "incremental_abrupt_balanced"

TRAIN_SHARE = 0.10       # first 10% of a stream is the training window
CONTROL_SHARE = 0.30     # of the training window, held out as the matched control
WIN = 1000               # readings per window: one temperature state each, and one bootstrap block
N_TREES = 500            # frozen random forest, scikit-learn defaults otherwise
CLASS_WEIGHT = None      # plan: scikit-learn defaults
N_TREES_ANCHOR = 300     # forest on temperature-independent features, used only to weight classes
K_NN = 8                 # secondary classifier
MIX = 0.9                # class weights = MIX * classifier probability + (1 - MIX) / 6
LAMBDA = 400.0           # penalty on the total change of the state path between windows
FLAG_SPAN = 2            # a move is measured across this many window steps
FLAG_THRESHOLD = 0.10    # a move larger than this (log-frequency units) flags a change
MATCH_WITHIN = 1000      # readings: a flag this close to a documented change point matches it
N_BOOT = 2000
N_SHUFFLE = 1000
MIN_EFFECT = 0.05
MIN_CLASS_N = 30         # a class enters the control comparison with at least this many readings on both sides
SAME = ", classes scored in the control"

DELTA = 44100 / 1024               # spacing of the frequency grid behind the features, Hz
BINS = np.arange(2, 28)            # grid positions of the 26 energy columns
GRID = np.linspace(np.log(120), np.log(1600), 1200)   # log wingbeat frequency
TAUS = np.linspace(-0.40, 0.40, 201)                   # candidate temperature states
ZERO = int(np.argmin(np.abs(TAUS)))
STEP = np.abs(TAUS[:, None] - TAUS[None, :])

# Sensitivity of each class: how far its log wingbeat frequency moves per unit of temperature
# state. Estimated once, with labels, on the development stream abrupt_balanced
# (dev/dev_stage1.ipynb, calibration step). Order as CODES.
BETA = np.array([1.0224349686869203, 1.4667596958010929, 1.1584055165082885,
                 1.0547585809092266, 0.5036655193777477, 0.7939757187167245])


# ---------------------------------------------------------------- data
def read_stream(path):
    d = pd.read_csv(path, header=None)
    if d.shape[1] != 34:
        raise ValueError(f"{path}: expected 34 columns, found {d.shape[1]}")
    X = d.iloc[:, :33].to_numpy(float)
    y = d.iloc[:, 33].to_numpy()
    fp = pd.util.hash_pandas_object(d.iloc[:, :33].astype(float), index=False).to_numpy()
    return X, y, fp


def fingerprints(path):
    d = pd.read_csv(path, header=None, usecols=range(33))
    return pd.util.hash_pandas_object(d.astype(float), index=False).to_numpy()


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------- features
def wingbeat(X):
    """Wingbeat frequency per reading: the largest energy column gives a coarse value, and
    the peak columns that sit within one grid step of a whole multiple of it refine it."""
    P, E = X[:, :6], X[:, 7:33]
    coarse = (E.argmax(axis=1) + 2) * DELTA
    cand = P / np.clip(np.round(P / coarse[:, None]), 1, 8)
    cand = np.where(np.abs(cand - coarse[:, None]) <= DELTA, cand, np.nan)
    has = np.isfinite(cand).any(axis=1)
    fine = np.full(len(X), np.nan)
    fine[has] = np.nanmedian(cand[has], axis=1)
    return np.where(has, fine, coarse)


def sample_profile(E, pos):
    """Energy profile read at fractional column positions, linear between columns, ends held."""
    pos = np.clip(pos, 0, 25)
    lo = np.minimum(np.floor(pos).astype(int), 24)
    fr = pos - lo
    return np.take_along_axis(E, lo, 1) * (1 - fr) + np.take_along_axis(E, lo + 1, 1) * fr


def correct(X, s):
    """Undo a frequency factor s (one per reading): columns 1 to 7 are divided by it and the
    energy profile in columns 8 to 33 is resampled along its frequency axis."""
    Xc = X.copy()
    Xc[:, :7] = X[:, :7] / s[:, None]
    Xc[:, 7:33] = sample_profile(X[:, 7:33], BINS[None, :] * s[:, None] - 2)
    return Xc


def invariant(X, f0):
    """Features that do not move with a frequency factor: each peak and the peak spread as a
    multiple of the wingbeat frequency, and the energy at half and three quarters of it
    relative to the energy at it. Used only to weight classes when the state is estimated."""
    P, E = X[:, :6], X[:, 7:33]
    b0 = f0 / DELTA
    e = sample_profile(E, np.column_stack([0.5 * b0, 0.75 * b0, b0]) - 2)
    den = np.maximum(e[:, 2], 1e-12)
    Z = np.column_stack([P / f0[:, None], X[:, 6] / f0, e[:, 0] / den, e[:, 1] / den])
    return np.clip(Z, -1e6, 1e6)


def ratios(X):
    """Frequency-free control of the plan: ratios between the peak positions only."""
    P = X[:, :6]
    return P[:, 1:] / np.maximum(P[:, [0]], 1e-9)


# ---------------------------------------------------------------- models
def proba(clf, X):
    """Class probabilities in the order of CODES; a class the classifier never saw gets 0."""
    p = clf.predict_proba(X)
    out = np.zeros((len(X), 6))
    for k, c in enumerate(clf.classes_):
        out[:, int(np.flatnonzero(CODES == c)[0])] = p[:, k]
    return out


def class_shapes(x_tr, y_tr):
    """Density of log wingbeat frequency for each class, from the training part alone."""
    sds = [x_tr[y_tr == c].std() for c in CODES if (y_tr == c).sum() >= 20]
    pooled = float(np.median(sds)) if sds else 0.1
    shapes = []
    for c in CODES:
        v = x_tr[y_tr == c]
        if len(v) >= 20 and v.std() > 0:
            s = gaussian_kde(v)(GRID)
        elif len(v) >= 5:
            s = norm.pdf(GRID, v.mean(), pooled)
        else:
            s = np.zeros_like(GRID)
        shapes.append(s + 1e-6)
    return np.vstack(shapes)


# ---------------------------------------------------------------- temperature state
def curves(x, q, shapes, beta, win, nw):
    """Log-likelihood of every candidate state for every window, class weights q held fixed:
    sum over readings of log sum_c q_c * shape_c(x - beta_c * tau)."""
    order = np.argsort(win, kind="stable")
    bounds = np.searchsorted(win[order], np.arange(nw + 1))
    L = np.zeros((nw, len(TAUS)))
    for w in range(nw):
        idx = order[bounds[w]:bounds[w + 1]]
        xw, qw = x[idx], q[idx]
        for k, t in enumerate(TAUS):
            dens = sum(qw[:, j] * np.interp(xw - beta[j] * t, GRID, shapes[j], left=1e-6, right=1e-6)
                       for j in range(6))
            L[w, k] = np.log(dens).sum()
    return L


def best_path(L, lam, n_fixed):
    """State path that maximises total likelihood minus lam times the total absolute change
    between adjacent windows. Windows inside the training window are held at state 0."""
    nw = L.shape[0]
    cost = np.full((nw, len(TAUS)), np.inf)
    back = np.zeros((nw, len(TAUS)), int)
    cost[0, ZERO] = -L[0, ZERO]
    for w in range(1, nw):
        tot = cost[w - 1][:, None] + lam * STEP
        back[w] = tot.argmin(axis=0)
        cost[w] = tot.min(axis=0) - L[w]
        if w < n_fixed:
            keep = cost[w, ZERO]
            cost[w] = np.inf
            cost[w, ZERO] = keep
    k = int(cost[-1].argmin())
    path = [k]
    for w in range(nw - 1, 0, -1):
        k = back[w, k]
        path.append(k)
    return TAUS[np.array(path[::-1])]


def at_edge(tau):
    return np.abs(tau) >= TAUS[-1] - 1e-9


def estimate_states(X, x, win, nw, n_fixed, rf, rfz, shapes, lam=LAMBDA):
    """Two passes, no labels from the stream. Pass 1 weights classes with the forest on
    temperature-independent features. Pass 2 corrects every reading with the pass-1 state and
    takes the weights from the frozen classifier. Returns the pass-1 path, the path for a
    common factor, the path for class-specific factors, and the pass-2 likelihood curves."""
    q0 = MIX * proba(rfz, invariant(X, np.exp(x))) + (1 - MIX) / 6
    tau_a = best_path(curves(x, q0, shapes, np.ones(6), win, nw), lam, n_fixed)
    q = MIX * proba(rf, correct(X, np.exp(tau_a[win]))) + (1 - MIX) / 6
    Lc = curves(x, q, shapes, np.ones(6), win, nw)
    Ls = curves(x, q, shapes, BETA, win, nw)
    return tau_a, best_path(Lc, lam, n_fixed), best_path(Ls, lam, n_fixed), Lc


# ---------------------------------------------------------------- change detection
def detect(tau, n_fixed, thr=FLAG_THRESHOLD, span=FLAG_SPAN):
    """Flag a change where the state moves by more than thr. With span 1 the move is between
    adjacent windows and sits at their boundary. With span 2 it is measured across one window
    (the next window minus the one before) and sits at that window's centre, so a change that
    falls inside a window is not split in two. Neighbouring flags in the same direction count
    as one change, placed where the move is largest. Returns [(reading index, move), ...]."""
    nw = len(tau)
    first = max(n_fixed, 1)
    if span == 1:
        cand = [(w, w * WIN, tau[w] - tau[w - 1]) for w in range(first, nw)]
    else:
        cand = [(w, (w + 0.5) * WIN, tau[w + 1] - tau[w - 1]) for w in range(first, nw - 1)]
    thr = thr + 1e-9   # states sit on a grid of 0.004, so a move equal to thr is never flagged
    events, run = [], []
    for w, loc, move in cand:
        if abs(move) > thr and run and run[-1][0] == w - 1 and np.sign(run[-1][2]) == np.sign(move):
            run.append((w, loc, move))
            continue
        if run:
            events.append(max(run, key=lambda r: abs(r[2])))
        run = [(w, loc, move)] if abs(move) > thr else []
    if run:
        events.append(max(run, key=lambda r: abs(r[2])))
    return [(float(loc), float(move)) for _, loc, move in events]


def judge_flags(events, change_points):
    """How many documented change points have a flag within MATCH_WITHIN readings, and how
    many flags match none."""
    matched = [any(abs(loc - cp) <= MATCH_WITHIN for loc, _ in events) for cp in change_points]
    other = sum(1 for loc, _ in events if not any(abs(loc - cp) <= MATCH_WITHIN for cp in change_points))
    return int(sum(matched)), int(other)


# ---------------------------------------------------------------- scoring
def class_counts(y, pred, groups, ng):
    """Per group and class: readings predicted correctly, and readings. Shape (ng, 6, 2)."""
    out = np.zeros((ng, 6, 2))
    for j, c in enumerate(CODES):
        m = y == c
        out[:, j, 1] = np.bincount(groups[m], minlength=ng)
        out[:, j, 0] = np.bincount(groups[m & (pred == c)], minlength=ng)
    return out


def bal_acc(c):
    """Balanced accuracy from counts shaped (..., 6, 2): mean recall over the classes present."""
    with np.errstate(invalid="ignore", divide="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        return np.nanmean(c[..., 0] / c[..., 1], axis=-1)


def interval(v):
    lo, hi = np.nanpercentile(v, [2.5, 97.5])
    return float(lo), float(hi)


def adaptive_reference(X, y):
    """Adaptive Random Forest, River defaults, tested and then trained on every reading."""
    from river import forest
    model = forest.ARFClassifier(seed=SEED)
    pred = np.full(len(y), -1)
    for i in range(len(y)):
        xi = dict(enumerate(X[i].tolist()))
        p = model.predict_one(xi)
        if p is not None:
            pred[i] = p
        model.learn_one(xi, int(y[i]))
    return pred


# ---------------------------------------------------------------- one stream
def main(stream, data_dir, out_dir, frozen_commit=None, cache_dir=None, n_boot=N_BOOT,
         run_reference=True, run_knn=True):
    t0 = time.time()
    data_dir, out_dir = Path(data_dir), Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    if stream not in DEV_STREAMS and not frozen_commit:
        raise SystemExit("A confirmatory stream is analysed only with the commit hash of the frozen code "
                         "(frozen_commit=...). See ANALYSIS_PLAN.md, Design, step 3.")
    path = data_dir / f"insects_{stream}.csv"
    X, y, fp = read_stream(path)
    n_file = len(y)
    if not set(np.unique(y).tolist()) <= set(CODES.tolist()):
        raise ValueError(f"unexpected class codes in {path.name}: {sorted(set(np.unique(y).tolist()))[:10]}")
    pos = np.arange(n_file)
    ok = np.isfinite(X).all(axis=1)
    n_dropped = int((~ok).sum())
    X, y, fp, pos = X[ok], y[ok], fp[ok], pos[ok]
    n = len(y)

    # ---- split: first 10% is the training window; 70% of it trains, 30% is the matched control
    cut = int(n_file * TRAIN_SHARE)
    in_train = np.flatnonzero(pos < cut)
    idx_tr, idx_ct = train_test_split(in_train, test_size=CONTROL_SHARE, stratify=y[in_train], random_state=SEED)
    test = pos >= cut
    control = np.zeros(n, bool)
    control[idx_ct] = True
    win = np.minimum(pos // WIN, n_file // WIN - 1)
    nw = int(win.max()) + 1
    n_fixed = max(cut // WIN, 1)

    # ---- readings that also occur in a development stream are not scored (primary)
    dev_fp = np.concatenate([fingerprints(data_dir / f"insects_{s}.csv") for s in DEV_STREAMS if s != stream])
    shared = np.isin(fp, dev_fp)
    unseen = ~shared
    print(f"[{stream}] readings {n_file} (dropped {n_dropped}), {int(shared.sum())} also in a development stream | "
          f"training window {cut}: train {len(idx_tr)}, control {len(idx_ct)} | "
          f"test {int(test.sum())}, of which unshared {int((test & unseen).sum())} | "
          f"windows {nw}, first {n_fixed} held at state 0", flush=True)

    # ---- everything fitted here uses the training part only
    f0 = wingbeat(X)
    x = np.log(f0)
    rf = RandomForestClassifier(n_estimators=N_TREES, class_weight=CLASS_WEIGHT, random_state=SEED, n_jobs=-1)
    rf.fit(X[idx_tr], y[idx_tr])
    rfz = RandomForestClassifier(n_estimators=N_TREES_ANCHOR, class_weight=CLASS_WEIGHT, random_state=SEED, n_jobs=-1)
    rfz.fit(invariant(X[idx_tr], f0[idx_tr]), y[idx_tr])
    rff = RandomForestClassifier(n_estimators=N_TREES, class_weight=CLASS_WEIGHT, random_state=SEED, n_jobs=-1)
    rff.fit(ratios(X[idx_tr]), y[idx_tr])
    shapes = class_shapes(x[idx_tr], y[idx_tr])

    # ---- temperature state per window, without labels
    tau_a, tau_c, tau_s, Lc = estimate_states(X, x, win, nw, n_fixed, rf, rfz, shapes)
    failed_c, failed_s = at_edge(tau_c), at_edge(tau_s)
    tau_c = np.where(failed_c, 0.0, tau_c)
    tau_s = np.where(failed_s, 0.0, tau_s)
    print(f"[{stream}] states estimated, {time.time() - t0:.0f} s | windows at the edge of the search range "
          f"(scored uncorrected): common {int(failed_c.sum())}, class-specific {int(failed_s.sum())}", flush=True)

    # ---- predictions
    def run(pfun):
        p_none = pfun(X)
        p_common = pfun(correct(X, np.exp(tau_c[win])))
        own = np.column_stack([pfun(correct(X, np.exp(BETA[j] * tau_s[win])))[:, j] for j in range(6)])
        p_wrong = pfun(correct(X, np.exp(-tau_c[win])))
        return {"none": CODES[p_none.argmax(1)], "common": CODES[p_common.argmax(1)],
                "specific": CODES[(own + 1e-3 * p_common).argmax(1)], "wrong_direction": CODES[p_wrong.argmax(1)]}

    preds = run(lambda A: proba(rf, A))
    preds["frequency_free"] = rff.predict(ratios(X))
    print(f"[{stream}] forest predictions done, {time.time() - t0:.0f} s", flush=True)
    if run_knn:
        scaler = StandardScaler().fit(X[idx_tr])
        knn = KNeighborsClassifier(n_neighbors=K_NN).fit(scaler.transform(X[idx_tr]), y[idx_tr])
        for k, v in run(lambda A: proba(knn, scaler.transform(A))).items():
            preds["knn_" + k] = v
        print(f"[{stream}] nearest-neighbour predictions done, {time.time() - t0:.0f} s", flush=True)
    if run_reference:
        preds["adaptive_reference"] = adaptive_reference(X, y)
        print(f"[{stream}] adaptive reference done, {time.time() - t0:.0f} s", flush=True)
    if cache_dir is not None:
        try:
            Path(cache_dir).mkdir(parents=True, exist_ok=True)
            np.savez_compressed(Path(cache_dir) / f"arm1_{stream}_predictions.npz", pos=pos, shared=shared,
                                tau_anchor=tau_a, tau_common=tau_c, tau_specific=tau_s, Lc=Lc, **preds)
        except OSError as e:
            print("could not save the per-reading predictions:", e)

    # ---- scores: block bootstrap over windows of 1,000 for test readings, by reading for the control
    rng = np.random.default_rng(SEED)
    first_block = int(win[test].min())
    nb = nw - first_block
    W_test = rng.multinomial(nb, np.full(nb, 1 / nb), size=n_boot)
    control_methods = [k for k in ["none", "knn_none", "frequency_free"] if k in preds]
    acc_rows, boots, window_counts, control_classes = [], {}, {}, {}
    for scope, keep in [("unshared", unseen), ("all", np.ones(n, bool))]:
        m, mc = test & keep, control & keep
        # The control and the test set are compared on the same classes: those with at least
        # MIN_CLASS_N readings in both. Leaving out shared readings can empty a class in the control.
        kc = [j for j, c in enumerate(CODES)
              if (y[mc] == c).sum() >= MIN_CLASS_N and (y[m] == c).sum() >= MIN_CLASS_N]
        control_classes[scope] = [NAMES[j] for j in kc]
        for name, p in preds.items():
            c = class_counts(y[m], p[m], win[m] - first_block, nb)
            cb = np.tensordot(W_test, c, axes=1)
            boots[(scope, name)] = bal_acc(cb)
            if scope == "unshared":
                window_counts[name] = c
            lo, hi = interval(boots[(scope, name)])
            acc_rows.append({"readings": scope, "set": "test", "method": name, "n": int(m.sum()),
                             "classes": int((c.sum(0)[:, 1] > 0).sum()),
                             "balanced_accuracy": float(bal_acc(c.sum(0))), "ci_low": lo, "ci_high": hi})
            if name in control_methods:
                boots[(scope, name + SAME)] = bal_acc(cb[:, kc])
                lo, hi = interval(boots[(scope, name + SAME)])
                acc_rows.append({"readings": scope, "set": "test" + SAME, "method": name,
                                 "n": int(np.isin(y[m], CODES[kc]).sum()), "classes": len(kc),
                                 "balanced_accuracy": float(bal_acc(c.sum(0)[kc])), "ci_low": lo, "ci_high": hi})
        n_ct = int(mc.sum())
        W_ct = rng.multinomial(n_ct, np.full(n_ct, 1 / n_ct), size=n_boot)
        for name in control_methods:
            c = class_counts(y[mc], preds[name][mc], np.arange(n_ct), n_ct)
            boots[(scope, "control_" + name)] = bal_acc(np.tensordot(W_ct, c, axes=1)[:, kc])
            lo, hi = interval(boots[(scope, "control_" + name)])
            acc_rows.append({"readings": scope, "set": "control", "method": name,
                             "n": int(np.isin(y[mc], CODES[kc]).sum()), "classes": len(kc),
                             "balanced_accuracy": float(bal_acc(c.sum(0)[kc])), "ci_low": lo, "ci_high": hi})
    acc = pd.DataFrame(acc_rows)
    acc.to_csv(out_dir / f"arm1_{stream}_accuracy.csv", index=False)

    def point(scope, which, name):
        r = acc[(acc["readings"] == scope) & (acc["set"] == which) & (acc["method"] == name)]
        return float(r.balanced_accuracy.iloc[0])

    pairs = [("H1 cost: control minus none", "control_none", "none"),
             ("H2a: class-specific minus none", "specific", "none"),
             ("H2b: class-specific minus common", "specific", "common"),
             ("common minus none", "common", "none"),
             ("negative control: wrong direction minus none", "wrong_direction", "none"),
             ("frequency-free minus none", "frequency_free", "none")]
    if run_reference:
        pairs += [("H4: adaptive reference minus class-specific", "adaptive_reference", "specific"),
                  ("adaptive reference minus none", "adaptive_reference", "none")]
    if run_knn:
        pairs += [("8-NN, cost: control minus none", "control_knn_none", "knn_none"),
                  ("8-NN: class-specific minus none", "knn_specific", "knn_none"),
                  ("8-NN: class-specific minus common", "knn_specific", "knn_common")]
    con_rows = []
    for scope in ["unshared", "all"]:
        for label, a, b in pairs:
            if a.startswith("control_"):   # control against test, on the same classes
                diff = point(scope, "control", a[8:]) - point(scope, "test" + SAME, b)
                d = boots[(scope, a)] - boots[(scope, b + SAME)]
            else:
                diff = point(scope, "test", a) - point(scope, "test", b)
                d = boots[(scope, a)] - boots[(scope, b)]
            lo, hi = interval(d)
            con_rows.append({"readings": scope, "contrast": label, "difference": diff, "ci_low": lo, "ci_high": hi})
    con = pd.DataFrame(con_rows)
    con.to_csv(out_dir / f"arm1_{stream}_contrasts.csv", index=False)

    # ---- recall per class on unshared test readings
    m = test & unseen
    rec = pd.DataFrame({"class": NAMES, "n_unshared_test": [int((y[m] == c).sum()) for c in CODES]})
    for name, p in preds.items():
        rec[name] = [float(((p[m] == c) & (y[m] == c)).sum() / max((y[m] == c).sum(), 1)) for c in CODES]
    rec.to_csv(out_dir / f"arm1_{stream}_recall.csv", index=False)

    # ---- change detection on the common-factor path, and its shuffled-window control
    events = detect(tau_c, n_fixed)
    flagged_windows = {int(loc // WIN) for loc, _ in events}
    wt = pd.DataFrame({"window": np.arange(nw), "first_reading": np.arange(nw) * WIN,
                       "state_pass1": tau_a, "state_common": tau_c, "state_class_specific": tau_s,
                       "flag_here": [w in flagged_windows for w in range(nw)]})
    for name in ["none", "common", "specific"] + (["adaptive_reference"] if run_reference else []):
        full = np.full(nw, np.nan)
        full[first_block:] = bal_acc(window_counts[name])
        wt["balanced_accuracy_" + name] = full
    wt.to_csv(out_dir / f"arm1_{stream}_windows.csv", index=False)

    cps = CHANGE_POINTS.get(stream, [])
    h3 = {"flags": events}
    if cps:
        matched, other = judge_flags(events, cps)
        prng = np.random.default_rng(SEED + 1)
        met, n_matched, n_flags = 0, [], []
        free = np.arange(n_fixed, nw)
        for _ in range(N_SHUFFLE):
            order = np.concatenate([np.arange(n_fixed), prng.permutation(free)])
            t_sh = best_path(Lc[order], LAMBDA, n_fixed)
            t_sh = np.where(at_edge(t_sh), 0.0, t_sh)
            ev_sh = detect(t_sh, n_fixed)
            mm, oo = judge_flags(ev_sh, cps)
            n_matched.append(mm)
            n_flags.append(len(ev_sh))
            met += int(mm == len(cps) and oo <= 2)
        h3.update({"documented_change_points": cps, "matched": matched, "other_flags": other,
                   "rule_met": bool(matched == len(cps) and other <= 2),
                   "shuffled_windows_share_meeting_rule": met / N_SHUFFLE,
                   "shuffled_windows_mean_matched": float(np.mean(n_matched)),
                   "shuffled_windows_mean_flags": float(np.mean(n_flags))})

    # ---- decisions by the plan's rules (primary: unshared readings)
    def row(label, scope="unshared"):
        r = con[(con.readings == scope) & (con.contrast == label)].iloc[0]
        return float(r.difference), float(r.ci_low), float(r.ci_high)

    d1 = row("H1 cost: control minus none")
    d2a, d2b = row("H2a: class-specific minus none"), row("H2b: class-specific minus common")
    decisions = {"H1": bool(d1[0] >= MIN_EFFECT and d1[1] > 0), "H2": bool(d2a[1] > 0 and d2b[1] > 0)}
    if stream == H3_STREAM or stream in DEV_STREAMS:
        decisions["H3"] = h3.get("rule_met")
    if run_reference:
        decisions["H4"] = bool(row("H4: adaptive reference minus class-specific")[2] < MIN_EFFECT)

    summary = {
        "stream": stream, "file_sha256": sha256(path), "frozen_commit": frozen_commit,
        "role": "development" if stream in DEV_STREAMS else "confirmatory",
        "readings": n_file, "dropped_non_finite": n_dropped, "training_window": cut,
        "train": int(len(idx_tr)), "control": int(len(idx_ct)), "control_unshared": int((control & unseen).sum()),
        "test": int(test.sum()), "test_unshared": int((test & unseen).sum()),
        "train_class_counts": {NAMES[j]: int((y[idx_tr] == c).sum()) for j, c in enumerate(CODES)},
        "classes_scored_in_control": control_classes,
        "windows": nw, "windows_held_at_zero": int(n_fixed), "bootstrap_blocks": int(nb),
        "windows_not_converged": {"common": int(failed_c.sum()), "class_specific": int(failed_s.sum())},
        "settings": {"seed": SEED, "window": WIN, "trees": N_TREES, "class_weight": CLASS_WEIGHT,
                     "anchor_trees": N_TREES_ANCHOR, "k_nn": K_NN, "mix": MIX, "lambda": LAMBDA,
                     "flag_span": FLAG_SPAN, "flag_threshold": FLAG_THRESHOLD, "match_within": MATCH_WITHIN,
                     "n_boot": n_boot, "n_shuffle": N_SHUFFLE, "min_effect": MIN_EFFECT,
                     "min_class_n": MIN_CLASS_N, "beta": BETA.tolist()},
        "change_detection": h3, "decisions": decisions, "seconds": round(time.time() - t0, 1),
    }
    (out_dir / f"arm1_{stream}_summary.json").write_text(json.dumps(summary, indent=2))

    show = acc[acc.readings == "unshared"].drop(columns="readings")
    print(f"\n[{stream}] balanced accuracy, readings not shared with a development stream")
    print(show.round(4).to_string(index=False))
    print(f"\n[{stream}] contrasts (unshared readings), 95% intervals")
    print(con[con.readings == "unshared"].drop(columns="readings").round(4).to_string(index=False))
    print(f"\n[{stream}] flags (reading index, move):", [(int(a), round(b, 3)) for a, b in events])
    if cps:
        print(f"[{stream}] documented change points {cps}: matched {h3['matched']} of {len(cps)}, other flags "
              f"{h3['other_flags']} | windows shuffled: rule met in {h3['shuffled_windows_share_meeting_rule']:.3f} "
              f"of {N_SHUFFLE} orders, mean matched {h3['shuffled_windows_mean_matched']:.2f}, "
              f"mean flags {h3['shuffled_windows_mean_flags']:.1f}")
    print(f"[{stream}] decisions: {decisions} | {time.time() - t0:.0f} s", flush=True)
    return summary


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stream", required=True)
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--frozen-commit", default=None)
    a = ap.parse_args()
    main(a.stream, a.data, a.out, frozen_commit=a.frozen_commit)
