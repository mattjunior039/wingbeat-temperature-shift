"""Arm 2: temperature correction with a thermometer, on the WBFInsects file.

Every setting here is fixed in ANALYSIS_PLAN.md (commit d7d63b5). The few choices the
plan leaves open are listed in arm2/NOTES.md and were made before the real file was run.

Use:
    python arm2/run_arm2.py --data path/to/WBFInsects.csv --out arm2/results
    python arm2/run_arm2.py --selftest          # made-up data, checks that the code runs
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

SEED = 20261221
T_REF = 25.0          # reference temperature, deg C; also the split between training and test side
N_TREES = 500
N_BOOT = 2000
CONTROL_SHARE = 0.30
MIN_EFFECT = 0.05     # smallest effect of interest, balanced accuracy
VARIANTS = ["none", "general", "common", "species"]


# ----------------------------------------------------------------------------- corrections
def general_equation(f, t):
    """Saha et al. 2024: frequency moved to the reference temperature; nothing fitted."""
    return f + (-3.605e-5 * f**2 + 0.0372 * f) * (T_REF - t)


def linear(f, t, slope):
    """Frequency reduced by the slope times the temperature above the reference."""
    return f - slope * (t - T_REF)


def fit_common_slope(f, t, s):
    """One least-squares slope for all species, with a separate intercept per species."""
    d = pd.DataFrame({"f": f, "t": t, "s": s})
    fd = d.f - d.groupby("s").f.transform("mean")
    td = d.t - d.groupby("s").t.transform("mean")
    return float((fd * td).sum() / (td**2).sum())


def fit_species_slopes(f, t, s, classes):
    """One least-squares slope per species."""
    return np.array([np.polyfit(t[s == c], f[s == c], 1)[0] for c in classes])


# ----------------------------------------------------------------------------- classifier
def fit_forest(x, y, n_trees):
    clf = RandomForestClassifier(n_estimators=n_trees, class_weight="balanced", random_state=SEED, n_jobs=-1)
    return clf.fit(np.asarray(x).reshape(-1, 1), y)


def predict_species_hypotheses(clf, f, t, slopes, classes):
    """Correct each reading once under every species' slope; keep the species whose own
    corrected value gets the highest probability."""
    cols = [list(clf.classes_).index(c) for c in classes]
    p = np.column_stack([
        clf.predict_proba(linear(f, t, slopes[j]).reshape(-1, 1))[:, cols[j]] for j in range(len(classes))
    ])
    return np.asarray(classes)[p.argmax(axis=1)]


# ----------------------------------------------------------------------------- scoring
def class_index(y, classes):
    return np.searchsorted(classes, y)


def balanced_accuracy(yi, correct, k, w=None):
    """Mean recall over classes; w are per-reading resampling counts."""
    w = np.ones(len(yi)) if w is None else w
    den = np.bincount(yi, weights=w, minlength=k)
    num = np.bincount(yi, weights=w * correct, minlength=k)
    ok = den > 0
    return float(np.mean(num[ok] / den[ok]))


def bootstrap(yi, correct_by_variant, k, n_boot, seed):
    """Balanced accuracy of every variant on the same resamples of the readings."""
    rng = np.random.default_rng(seed)
    n = len(yi)
    out = {v: np.empty(n_boot) for v in correct_by_variant}
    for b in range(n_boot):
        w = np.bincount(rng.integers(0, n, n), minlength=n).astype(float)
        for v, c in correct_by_variant.items():
            out[v][b] = balanced_accuracy(yi, c, k, w)
    return out


def interval(x):
    lo, hi = np.percentile(x, [2.5, 97.5])
    return float(lo), float(hi)


# ----------------------------------------------------------------------------- data
def synthetic(n=20000, seed=1):
    """Made-up readings with the real file's columns, for checking the code only."""
    rng = np.random.default_rng(seed)
    base = np.array([510.0, 760.0, 540.0, 815.0, 580.0])
    slope = np.array([6.0, 14.0, 8.0, 16.0, 10.0])
    s = rng.choice(np.arange(1, 6), size=n, p=[0.07, 0.10, 0.22, 0.02, 0.59])
    t = np.round(rng.uniform(18, 33, n), 1)
    f = base[s - 1] + slope[s - 1] * (t - T_REF) + rng.normal(0, 35, n)
    return pd.DataFrame({"wbf": f, "species": s, "temperature": t, "context": np.where(t < T_REF, 1, 2)})


def sha256_of(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


# ----------------------------------------------------------------------------- main
def main(data=None, out=".", selftest=False, n_boot=N_BOOT, n_trees=N_TREES):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    if selftest:
        d, source = synthetic(), "synthetic self-test data"
    else:
        d, source = pd.read_csv(data), f"{Path(data).name} sha256 {sha256_of(data)}"
    f = d["wbf"].to_numpy(float)
    t = d["temperature"].to_numpy(float)
    s = d["species"].to_numpy()
    classes = np.unique(s)
    k = len(classes)

    side_train = np.flatnonzero(t < T_REF)
    te = np.flatnonzero(t >= T_REF)
    tr, ct = train_test_split(side_train, test_size=CONTROL_SHARE, stratify=s[side_train], random_state=SEED)
    print(f"data: {source}")
    print(f"readings: {len(d)}; training side {len(side_train)} (train {len(tr)}, control {len(ct)}); test side {len(te)}")

    # slopes come from the training readings only
    b_common = fit_common_slope(f[tr], t[tr], s[tr])
    b_species = fit_species_slopes(f[tr], t[tr], s[tr], classes)
    slopes = pd.DataFrame({"species": list(classes) + ["common"],
                           "slope_hz_per_degC": list(np.round(b_species, 3)) + [round(b_common, 3)],
                           "training_readings": [int((s[tr] == c).sum()) for c in classes] + [len(tr)]})
    print("\nslopes fitted below 25 degC (Hz per degC):")
    print(slopes.to_string(index=False))

    own_slope = b_species[class_index(s, classes)]
    train_x = {"none": f[tr], "general": general_equation(f[tr], t[tr]),
               "common": linear(f[tr], t[tr], b_common), "species": linear(f[tr], t[tr], own_slope[tr])}
    forests = {v: fit_forest(train_x[v], s[tr], n_trees) for v in VARIANTS}

    def predict(v, idx):
        if v == "none":
            return forests[v].predict(f[idx].reshape(-1, 1))
        if v == "general":
            return forests[v].predict(general_equation(f[idx], t[idx]).reshape(-1, 1))
        if v == "common":
            return forests[v].predict(linear(f[idx], t[idx], b_common).reshape(-1, 1))
        return predict_species_hypotheses(forests[v], f[idx], t[idx], b_species, classes)

    yi_te, yi_ct = class_index(s[te], classes), class_index(s[ct], classes)
    pred_te = {v: predict(v, te) for v in VARIANTS}
    pred_ct = {v: predict(v, ct) for v in VARIANTS}
    ok_te = {v: (pred_te[v] == s[te]).astype(float) for v in VARIANTS}
    ok_ct = {v: (pred_ct[v] == s[ct]).astype(float) for v in VARIANTS}
    boot_te = bootstrap(yi_te, ok_te, k, n_boot, SEED)
    boot_ct = bootstrap(yi_ct, ok_ct, k, n_boot, SEED + 1)

    rows = []
    for v in VARIANTS:
        for part, yi, okd, bt in [("control", yi_ct, ok_ct, boot_ct), ("test", yi_te, ok_te, boot_te)]:
            lo, hi = interval(bt[v])
            rows.append({"correction": v, "part": part, "readings": len(yi),
                         "balanced_accuracy": round(balanced_accuracy(yi, okd[v], k), 4),
                         "ci_low": round(lo, 4), "ci_high": round(hi, 4)})
    acc = pd.DataFrame(rows)
    print("\nbalanced accuracy (95% bootstrap interval):")
    print(acc.to_string(index=False))

    point = {(r.correction, r.part): r.balanced_accuracy for r in acc.itertuples()}

    def contrast(name, a, b, pa, pb):
        lo, hi = interval(a - b)
        return {"contrast": name, "difference": round(pa - pb, 4), "ci_low": round(lo, 4), "ci_high": round(hi, 4)}

    con = pd.DataFrame([
        contrast("H5 cost: control (none) minus test (none)", boot_ct["none"], boot_te["none"], point[("none", "control")], point[("none", "test")]),
        contrast("H6a: species-specific minus none (test)", boot_te["species"], boot_te["none"], point[("species", "test")], point[("none", "test")]),
        contrast("H6b: species-specific minus common (test)", boot_te["species"], boot_te["common"], point[("species", "test")], point[("common", "test")]),
        contrast("reported: common minus none (test)", boot_te["common"], boot_te["none"], point[("common", "test")], point[("none", "test")]),
        contrast("reported: general minus none (test)", boot_te["general"], boot_te["none"], point[("general", "test")], point[("none", "test")]),
        contrast("reported: species-specific minus general (test)", boot_te["species"], boot_te["general"], point[("species", "test")], point[("general", "test")]),
    ])
    print("\ncontrasts:")
    print(con.to_string(index=False))

    h5, h6a, h6b = con.iloc[0], con.iloc[1], con.iloc[2]
    verdict = {
        "H5 supported": bool(h5.difference >= MIN_EFFECT and h5.ci_low > 0),
        "H6 supported": bool(h6a.difference >= MIN_EFFECT and h6a.ci_low > 0 and h6b.ci_low > 0),
    }
    print("\ndecision rules:", verdict)

    recall = pd.DataFrame({v: [float(ok_te[v][yi_te == j].mean()) for j in range(k)] for v in VARIANTS}, index=classes).round(3)
    recall.index.name = "species"
    recall.insert(0, "test_readings", [int((yi_te == j).sum()) for j in range(k)])
    print("\nrecall per species on the test side:")
    print(recall.to_string())

    tag = "selftest_" if selftest else ""
    acc.to_csv(out / f"arm2_{tag}accuracy.csv", index=False)
    con.to_csv(out / f"arm2_{tag}contrasts.csv", index=False)
    slopes.to_csv(out / f"arm2_{tag}slopes.csv", index=False)
    recall.to_csv(out / f"arm2_{tag}recall.csv")
    summary = {"data": source, "seed": SEED, "t_ref": T_REF, "n_trees": n_trees, "n_boot": n_boot, "verdict": verdict,
               "python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__, "scikit_learn": sklearn.__version__}
    (out / f"arm2_{tag}summary.json").write_text(json.dumps(summary, indent=2))
    return acc, con, verdict


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data")
    ap.add_argument("--out", default="arm2/results")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        main(out=a.out, selftest=True, n_boot=200, n_trees=100)
    else:
        main(data=a.data, out=a.out)
