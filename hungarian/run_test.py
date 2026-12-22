"""Fresh-data tests of temperature correction on the Hungarian mosquiTUNER recordings.

Design, rules and outputs are fixed in hungarian/PLAN.md, written before any audio was
decoded. Input: one row per clip with the columns SegmentID, Individual_ID, Species, Sex,
T (air temperature, deg C), Date (recording date) and f0 (wingbeat frequency from
hungarian/f0.py).

Use:
    python hungarian/run_test.py --clips clips.csv --out hungarian/results
    python hungarian/run_test.py --selftest        # made-up individuals, checks that the code runs
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import f as f_dist
from scipy.stats import gaussian_kde, norm

SEED = 20261221
T_SPLIT = 25.0        # test A: training side below, test side at or above; also the reference temperature
MIN_TRAIN = 10        # test A: individuals a group needs on the training side
MIN_TEST = 5          # test A: and on the test side
MIN_GROUP = 20        # test B and F3: individuals a group needs in all
N_BOOT = 2000         # resamples of recording dates for every interval
N_WILD = 1999         # sign flips of the wild cluster bootstrap in F3
MIN_EFFECT = 0.05
OCTAVE = 1.6          # a training frequency further than this factor from its group's median is a wrong-harmonic estimate
MAX_SPREAD = 0.05     # an individual whose clips disagree by more than this (relative) counts as unstable
MAX_UNSTABLE = 0.20   # share of unstable individuals above which the frequency estimate is declared unreliable
VARIANTS = ["none", "general", "common", "species"]
CONTRASTS = [("species minus common", "species", "common"), ("species minus none", "species", "none"),
             ("common minus none", "common", "none"), ("general minus none", "general", "none"),
             ("species minus general", "species", "general")]


# ----------------------------------------------------------------------------- model
def general_shift(f, t):
    """Saha et al. 2024: frequency moved to the reference temperature; nothing fitted."""
    return f + (-3.605e-5 * f**2 + 0.0372 * f) * (T_SPLIT - t)


def plausible(f, g, k):
    """True for a frequency within a factor OCTAVE of its group's median. Uses the group label,
    so it is applied to training data and to the regression test, never to individuals being classified."""
    keep = np.ones(len(f), bool)
    for j in range(k):
        m = g == j
        if m.any():
            med = np.median(f[m])
            keep[m] = (f[m] >= med / OCTAVE) & (f[m] <= med * OCTAVE)
    return keep


def fit(f, t, g, k):
    """Slopes and the corrected training frequencies of every group, from training individuals only."""
    ok = plausible(f, g, k)
    f, t, g = f[ok], t[ok], g[ok]
    slopes = np.zeros(k)
    num = den = 0.0
    for j in range(k):
        fj, tj = f[g == j], t[g == j]
        if len(fj) < 2:
            continue
        td = tj - tj.mean()
        sxx = float((td**2).sum())
        sxy = float((td * (fj - fj.mean())).sum())
        if sxx > 0:
            slopes[j] = sxy / sxx
        num += sxy
        den += sxx
    common = num / den if den > 0 else 0.0
    corrected = {"none": [f[g == j] for j in range(k)],
                 "general": [general_shift(f[g == j], t[g == j]) for j in range(k)],
                 "common": [f[g == j] - common * (t[g == j] - T_SPLIT) for j in range(k)],
                 "species": [f[g == j] - slopes[j] * (t[g == j] - T_SPLIT) for j in range(k)]}
    return {"slopes": slopes, "common": common, "train": corrected, "dropped": int((~ok).sum())}


def density(train_values, x):
    """Smooth density of one group's corrected frequency, evaluated at x."""
    v = np.asarray(train_values, float)
    if len(v) == 0:
        return np.zeros(len(x))
    sd = float(v.std())
    if len(v) >= 3 and sd > 1e-6 * max(1.0, abs(float(v.mean()))):
        return gaussian_kde(v)(x)
    return norm.pdf(x, v.mean(), sd if sd > 1.0 else 30.0)   # too few distinct values for a smooth density: a normal curve


def classify(model, variant, f, t, k):
    """A reading goes to the group whose density is highest at its corrected frequency (equal priors)."""
    like = np.zeros((len(f), k))
    for j in range(k):
        if variant == "none":
            x = f
        elif variant == "general":
            x = general_shift(f, t)
        elif variant == "common":
            x = f - model["common"] * (t - T_SPLIT)
        else:
            x = f - model["slopes"][j] * (t - T_SPLIT)
        like[:, j] = density(model["train"][variant][j], x)
    return like.argmax(axis=1)


def balanced_accuracy(g, pred, k):
    return float(np.mean([(pred[g == j] == j).mean() for j in range(k) if (g == j).any()]))


def date_members(d):
    """Positions of the individuals of each recording date."""
    codes, uniq = pd.factorize(np.asarray(d))
    return [np.flatnonzero(codes == c) for c in range(len(uniq))]


def resample_dates(members, rng):
    """Recording dates drawn with replacement; every individual of a drawn date comes along."""
    pick = rng.integers(0, len(members), len(members))
    return np.concatenate([members[c] for c in pick])


def interval(x):
    lo, hi = np.percentile(x, [2.5, 97.5])
    return float(lo), float(hi)


def verdict(con):
    """F2: species-specific slopes against a common slope. Three outcomes, fixed in the plan."""
    sc = con[con.contrast == "species minus common"].iloc[0]
    sn = con[con.contrast == "species minus none"].iloc[0]
    if sc.ci_low > 0 and sn.difference >= MIN_EFFECT and sn.ci_low > 0:
        return "supported"
    if sc.ci_high < 0:
        return "contradicted"
    return "inconclusive"


def verdict_correction_helps(con):
    """F1: does one common slope beat no correction? Same three outcomes."""
    cn = con[con.contrast == "common minus none"].iloc[0]
    if cn.difference >= MIN_EFFECT and cn.ci_low > 0:
        return "supported"
    if cn.ci_high < 0:
        return "contradicted"
    return "inconclusive"


def slope_heterogeneity(y, t, g, k, cluster, n_wild=N_WILD, seed=SEED):
    """F3: do the groups have different slopes against temperature? One row per individual, an
    intercept per group. Three p-values for 'all slopes equal':
      p_plain   the ordinary F test, individuals taken as independent
      p_robust  Wald test with a covariance clustered by recording date, F(q, dates - 1) reference
      p_wild    the same Wald statistic referred to a wild cluster bootstrap with the null imposed
                (signs of the common-slope residuals flipped per recording date); used for the rule
    y is the frequency in Hz or its logarithm."""
    y = np.asarray(y, float)
    onehot = np.column_stack([(g == j).astype(float) for j in range(k)])
    tc = (t - T_SPLIT)[:, None]
    Xr = np.column_stack([onehot, tc])
    Xf = np.column_stack([onehot, tc * onehot])
    n, p = Xf.shape
    q = k - 1
    R = np.zeros((q, p))
    R[np.arange(q), k + 1 + np.arange(q)] = 1.0
    R[:, k] = -1.0
    XtXi = np.linalg.pinv(Xf.T @ Xf)
    members = date_members(cluster)
    G = len(members)
    codes = pd.factorize(np.asarray(cluster))[0]
    adj = G / (G - 1) * (n - 1) / (n - p)

    def wald(Y):
        beta = Y @ Xf @ XtXi
        U = Y - beta @ Xf.T
        meat = np.zeros((Y.shape[0], p, p))
        for ix in members:
            s = U[:, ix] @ Xf[ix]
            meat += s[:, :, None] * s[:, None, :]
        V = adj * (XtXi @ meat @ XtXi)
        rb = beta @ R.T
        RVR = R @ V @ R.T
        return np.einsum("bi,bi->b", rb, (np.linalg.pinv(RVR) @ rb[:, :, None])[:, :, 0]) / q

    w_obs = float(wald(y[None, :])[0])
    br, *_ = np.linalg.lstsq(Xr, y, rcond=None)
    fitted = Xr @ br
    ur = y - fitted
    bf, *_ = np.linalg.lstsq(Xf, y, rcond=None)
    rss_r, rss_f = float(ur @ ur), float(((y - Xf @ bf) ** 2).sum())
    F = ((rss_r - rss_f) / q) / (rss_f / (n - p))
    rng = np.random.default_rng(seed)
    w_boot = np.empty(n_wild)
    for start in range(0, n_wild, 500):
        m = min(500, n_wild - start)
        signs = rng.choice([-1.0, 1.0], size=(m, G))[:, codes]
        w_boot[start:start + m] = wald(fitted[None, :] + signs * ur[None, :])
    return {"F_plain": float(F), "df1": int(q), "df2": int(n - p), "p_plain": float(f_dist.sf(F, q, n - p)),
            "wald_clustered": w_obs, "dates": int(G), "p_robust": float(f_dist.sf(w_obs, q, G - 1)),
            "p_wild": float((1 + (w_boot >= w_obs).sum()) / (n_wild + 1))}


def contrasts(point, boot):
    rows = []
    for name, a, b in CONTRASTS:
        lo, hi = interval(boot[a] - boot[b])
        rows.append({"contrast": name, "difference": point[a] - point[b], "ci_low": lo, "ci_high": hi})
    return pd.DataFrame(rows)


def leave_one_date_out(f, t, g, d, k):
    """Every individual classified by a model fitted on the individuals of all other recording dates."""
    pred = {v: np.empty(len(f), int) for v in VARIANTS}
    for hold in date_members(d):
        rest = np.setdiff1d(np.arange(len(f)), hold)
        mi = fit(f[rest], t[rest], g[rest], k)
        for v in VARIANTS:
            pred[v][hold] = classify(mi, v, f[hold], t[hold], k)
    return pred


# ----------------------------------------------------------------------------- the two tests
def transfer_test(f, t, g, d, tr, te, k, n_boot=N_BOOT, seed=SEED):
    """Test A: fitted on the training side (below T_SPLIT, on dates with nobody at or above it),
    scored on the test side (at or above T_SPLIT). Intervals resample the recording dates of each
    side and refit everything."""
    model = fit(f[tr], t[tr], g[tr], k)
    pred = {v: classify(model, v, f[te], t[te], k) for v in VARIANTS}
    point = {v: balanced_accuracy(g[te], pred[v], k) for v in VARIANTS}
    rng = np.random.default_rng(seed)
    mtr, mte = date_members(d[tr]), date_members(d[te])
    boot = {v: np.empty(n_boot) for v in VARIANTS}
    for b in range(n_boot):
        a = tr[resample_dates(mtr, rng)]
        e = te[resample_dates(mte, rng)]
        mb = fit(f[a], t[a], g[a], k)
        for v in VARIANTS:
            boot[v][b] = balanced_accuracy(g[e], classify(mb, v, f[e], t[e], k), k)
    # reference without a temperature change: the training side, leave one recording date out
    loo = leave_one_date_out(f[tr], t[tr], g[tr], d[tr], k)
    control = {v: balanced_accuracy(g[tr], loo[v], k) for v in VARIANTS}
    cboot = np.empty(n_boot)
    for b in range(n_boot):
        s = resample_dates(mtr, rng)
        cboot[b] = balanced_accuracy(g[tr][s], loo["none"][s], k)
    lo, hi = interval(cboot - boot["none"])
    cost = {"difference": control["none"] - point["none"], "ci_low": lo, "ci_high": hi}
    acc = pd.DataFrame([{"correction": v, "control_training_side": control[v], "balanced_accuracy": point[v],
                         "ci_low": interval(boot[v])[0], "ci_high": interval(boot[v])[1]} for v in VARIANTS])
    con = contrasts(point, boot)
    return {"acc": acc, "con": con, "verdict": verdict(con), "model": model, "pred": pred, "cost": cost}


def leave_one_out_test(f, t, g, d, k, n_boot=N_BOOT, seed=SEED):
    """Test B: all temperatures, leave one recording date out. Intervals resample recording dates,
    keeping each individual's outcome."""
    pred = leave_one_date_out(f, t, g, d, k)
    point = {v: balanced_accuracy(g, pred[v], k) for v in VARIANTS}
    rng = np.random.default_rng(seed + 7)
    members = date_members(d)
    boot = {v: np.empty(n_boot) for v in VARIANTS}
    for b in range(n_boot):
        s = resample_dates(members, rng)
        for v in VARIANTS:
            boot[v][b] = balanced_accuracy(g[s], pred[v][s], k)
    acc = pd.DataFrame([{"correction": v, "balanced_accuracy": point[v], "ci_low": interval(boot[v])[0], "ci_high": interval(boot[v])[1]} for v in VARIANTS])
    con = contrasts(point, boot)
    return {"acc": acc, "con": con, "verdict": verdict(con), "pred": pred}


# ----------------------------------------------------------------------------- data
def individuals(clips):
    """One row per individual: median frequency over its clips, mean temperature, recording date."""
    c = clips[clips["f0"].notna() & clips["T"].notna() & clips["Sex"].isin(["F", "M"]) & clips["Individual_ID"].notna() & clips["Date"].notna()]
    ind = c.groupby("Individual_ID").agg(species=("Species", "first"), sex=("Sex", "first"), T=("T", "mean"), date=("Date", "first"),
                                         f0=("f0", "median"), clips=("f0", "size"),
                                         spread=("f0", lambda v: float(np.median(np.abs(v - np.median(v))) / np.median(v)))).reset_index()
    ind["group"] = ind.species + " " + ind.sex
    return ind


def warm_dates(clips):
    """Recording dates on which any individual, of any species, was recorded at T_SPLIT or above."""
    c = clips[clips["T"].notna() & clips["Individual_ID"].notna() & clips["Date"].notna()]
    per = c.groupby("Individual_ID").agg(T=("T", "mean"), date=("Date", "first"))
    return set(per.date[per["T"] >= T_SPLIT])


def transfer_sides(ind, warm):
    """test: at or above T_SPLIT. train: below it, on a date without anybody at or above it. Else left out."""
    return np.where(ind["T"] >= T_SPLIT, "test", np.where(ind["date"].isin(warm), "left out", "train"))


def groups_for_transfer(ind, warm):
    counts = pd.crosstab(ind.group, transfer_sides(ind, warm)).reindex(columns=["train", "test"], fill_value=0)
    return sorted(counts.index[(counts.train >= MIN_TRAIN) & (counts.test >= MIN_TEST)])


def groups_for_leave_one_out(ind):
    n = ind.group.value_counts()
    return sorted(n.index[n >= MIN_GROUP])


def arrays(ind, groups):
    d = ind[ind.group.isin(groups)].reset_index(drop=True)
    g = d.group.map({name: j for j, name in enumerate(groups)}).to_numpy()
    return d, d.f0.to_numpy(float), d["T"].to_numpy(float), g, d.date.to_numpy()


def synthetic(seed=3):
    """Made-up individuals with known slopes on made-up recording dates, for checking the code only."""
    rng = np.random.default_rng(seed)
    base = {"A F": (420, 6), "B F": (540, 14), "A M": (650, 10), "C F": (470, 9), "B M": (860, 22), "D F": (600, 12)}
    day_T = rng.uniform(21, 29.5, 45)
    rows = []
    i = 0
    for name, (f25, slope) in base.items():
        for _ in range(60):
            day = int(rng.integers(0, 45))
            T = day_T[day] + rng.uniform(-0.8, 0.8)
            fi = f25 + slope * (T - 25) + rng.normal(0, 25)
            if rng.random() < 0.03:
                fi *= 2                       # a wrong-harmonic estimate now and then
            for _ in range(rng.integers(3, 12)):
                rows.append({"SegmentID": f"s{i}", "Individual_ID": f"i{i}", "Species": name[0], "Sex": name[2], "T": T,
                             "Date": f"day{day:02d}", "f0": fi + rng.normal(0, 6)})
            i += 1
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------- main
def main(clips=None, out=".", selftest=False, n_boot=N_BOOT, n_wild=N_WILD):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    c = synthetic() if selftest else pd.read_csv(clips)
    tag = "selftest_" if selftest else ""
    ind = individuals(c)
    warm = warm_dates(c)
    pd.set_option("display.width", 250)
    print(f"clips with a frequency: {int(c['f0'].notna().sum())} of {len(c)} | individuals with a frequency, a temperature, a date and a sex: {len(ind)} "
          f"| recording dates: {ind.date.nunique()}")

    # ---- is the frequency estimate usable? decided without species or temperature
    unstable = float((ind.spread > MAX_SPREAD).mean())
    usable = unstable <= MAX_UNSTABLE
    print(f"individuals whose clips disagree by more than {MAX_SPREAD:.0%}: {unstable:.3f} | frequency estimate usable (at most {MAX_UNSTABLE:.0%}): {usable}")

    # ---- test A
    ga = groups_for_transfer(ind, warm)
    da, f, t, g, d = arrays(ind, ga)
    side = transfer_sides(da, warm)
    tr, te = np.flatnonzero(side == "train"), np.flatnonzero(side == "test")
    A = transfer_test(f, t, g, d, tr, te, len(ga), n_boot)
    print(f"\nTEST A, transfer across {T_SPLIT:g} degC: {len(ga)} groups | training individuals {len(tr)} on {len(set(d[tr]))} dates, mean {t[tr].mean():.2f} degC "
          f"| test individuals {len(te)} on {len(set(d[te]))} dates, mean {t[te].mean():.2f} degC | left out (below {T_SPLIT:g} on a date with a test individual) {int((side == 'left out').sum())} "
          f"| training frequencies set aside as wrong-harmonic {A['model']['dropped']}")
    print(A["acc"].round(4).to_string(index=False))
    print(A["con"].round(4).to_string(index=False))
    f1 = verdict_correction_helps(A["con"])
    print("F1, a common slope against no correction (test A):", f1, "| F2, species slopes against a common slope (test A):", A["verdict"],
          f"| common slope on the training side {A['model']['common']:.2f} Hz per degC")
    print("cost of the temperature change, control minus test with no correction (reported, no rule):", {a: round(b, 4) for a, b in A["cost"].items()})

    # ---- test B
    gb = groups_for_leave_one_out(ind)
    db, fb, tb, gbi, dbd = arrays(ind, gb)
    B = leave_one_out_test(fb, tb, gbi, dbd, len(gb), n_boot)
    print(f"\nTEST B, all temperatures, leave one recording date out: {len(gb)} groups | individuals {len(fb)} on {len(set(dbd))} dates, {tb.min():.1f} to {tb.max():.1f} degC")
    print(B["acc"].round(4).to_string(index=False))
    print(B["con"].round(4).to_string(index=False))
    f1b = verdict_correction_helps(B["con"])
    print("F1, a common slope against no correction (test B):", f1b, "| F2, species slopes against a common slope (test B):", B["verdict"])

    # ---- F3: do the groups differ in temperature sensitivity? (groups of test B, one row per individual)
    ok = plausible(fb, gbi, len(gb))
    het = {"hz": slope_heterogeneity(fb[ok], tb[ok], gbi[ok], len(gb), dbd[ok], n_wild),
           "log": slope_heterogeneity(np.log(fb[ok]), tb[ok], gbi[ok], len(gb), dbd[ok], n_wild),
           "hz_all_individuals": slope_heterogeneity(fb, tb, gbi, len(gb), dbd, n_wild),
           "log_all_individuals": slope_heterogeneity(np.log(fb), tb, gbi, len(gb), dbd, n_wild)}
    f3 = "supported" if het["hz"]["p_wild"] < 0.05 and het["log"]["p_wild"] < 0.05 else "not supported"
    print(f"\nF3, slopes differ between groups ({int(ok.sum())} individuals, {int((~ok).sum())} set aside as wrong-harmonic):")
    print(pd.DataFrame(het).T.round(4).to_string())
    print("F3:", f3, "(rule: p_wild below 0.05 in Hz and in log frequency, wrong-harmonic estimates set aside)")

    # ---- descriptive: slopes per group, intervals by resampling the group's recording dates
    srng = np.random.default_rng(SEED + 1)
    rows = []
    for name in sorted(set(ga) | set(gb)):
        x = ind[ind.group == name]
        fj, tj, dj = x.f0.to_numpy(float), x["T"].to_numpy(float), x.date.to_numpy()
        keep = plausible(fj, np.zeros(len(fj), int), 1)
        fj, tj, dj = fj[keep], tj[keep], dj[keep]
        coef = np.polyfit(tj, fj, 1)
        members = date_members(dj)
        bs = []
        for _ in range(n_boot):
            s = resample_dates(members, srng)
            if np.ptp(tj[s]) > 0:
                bs.append(np.polyfit(tj[s], fj[s], 1)[0])
        lo, hi = interval(np.array(bs))
        f25 = float(np.polyval(coef, T_SPLIT))
        row = {"group": name, "individuals": int(len(x)), "wrong_harmonic_set_aside": int((~keep).sum()), "dates": int(len(members)),
               "T_min": float(tj.min()), "T_max": float(tj.max()), "frequency_at_25": f25,
               "slope": float(coef[0]), "slope_ci_low": lo, "slope_ci_high": hi, "slope_percent_per_degC": 100 * float(coef[0]) / f25,
               "general_equation_slope": float(-3.605e-5 * f25**2 + 0.0372 * f25), "in_test_A": name in ga, "in_test_B": name in gb}
        if name in ga:
            j = ga.index(name)
            row.update({"slope_train_side_A": float(A["model"]["slopes"][j]),
                        **{f"recall_A_{v}": float((A["pred"][v][g[te] == j] == j).mean()) for v in ["none", "common", "species"]}})
        rows.append(row)
    slopes = pd.DataFrame(rows)
    print("\nslopes per group (Hz per degC, 95% interval by resampling recording dates):")
    print(slopes.round(3).to_string(index=False))

    # ---- checks on the frequency estimate that use the labels; reported, no rule
    checks = {"median_relative_spread_within_individual": float(ind.spread.median()), "share_of_unstable_individuals": unstable}
    for sp in sorted(set(ind.species)):
        fm = ind[(ind.species == sp) & (ind.sex == "M")].f0
        ff = ind[(ind.species == sp) & (ind.sex == "F")].f0
        if len(fm) >= 5 and len(ff) >= 5:
            checks[f"male_to_female_ratio {sp}"] = float(fm.median() / ff.median())
    print("\nchecks:", {a: round(b, 4) for a, b in checks.items()})

    A["acc"].assign(test="A, transfer").to_csv(out / f"hungarian_{tag}A_accuracy.csv", index=False)
    A["con"].assign(test="A, transfer").to_csv(out / f"hungarian_{tag}A_contrasts.csv", index=False)
    B["acc"].assign(test="B, leave one date out").to_csv(out / f"hungarian_{tag}B_accuracy.csv", index=False)
    B["con"].assign(test="B, leave one date out").to_csv(out / f"hungarian_{tag}B_contrasts.csv", index=False)
    pd.DataFrame(het).T.rename_axis("frequency_scale").reset_index().to_csv(out / f"hungarian_{tag}F3_slopes_differ.csv", index=False)
    slopes.to_csv(out / f"hungarian_{tag}slopes.csv", index=False)
    ind.assign(side_test_A=np.where(ind.group.isin(ga), transfer_sides(ind, warm), "group not in test A")).to_csv(out / f"hungarian_{tag}individuals.csv", index=False)
    summary = {"frequency_estimate_usable": bool(usable), "F1_common_beats_none_test_A": f1, "F1_common_beats_none_test_B": f1b,
               "F2_species_beats_common_test_A": A["verdict"], "F2_species_beats_common_test_B": B["verdict"], "F3_slopes_differ_between_groups": f3, "F3_tests": het, "groups_A": ga, "groups_B": gb,
               "A_train_individuals": int(len(tr)), "A_test_individuals": int(len(te)), "A_left_out": int((side == "left out").sum()),
               "A_train_dates": int(len(set(d[tr]))), "A_test_dates": int(len(set(d[te]))), "A_training_wrong_harmonic": A["model"]["dropped"],
               "A_mean_temperature_train": float(t[tr].mean()), "A_mean_temperature_test": float(t[te].mean()),
               "A_common_slope": float(A["model"]["common"]), "A_cost_control_minus_test_none": A["cost"],
               "B_individuals": int(len(fb)), "B_dates": int(len(set(dbd))),
               "clips": int(len(c)), "clips_with_frequency": int(c["f0"].notna().sum()), "individuals": int(len(ind)), "checks": checks,
               "settings": {"seed": SEED, "t_split": T_SPLIT, "min_train": MIN_TRAIN, "min_test": MIN_TEST, "min_group": MIN_GROUP, "n_boot": n_boot,
                            "n_wild": n_wild, "min_effect": MIN_EFFECT, "octave": OCTAVE, "max_spread": MAX_SPREAD, "max_unstable": MAX_UNSTABLE}}
    (out / f"hungarian_{tag}summary.json").write_text(json.dumps(summary, indent=2))
    return A, B, slopes, summary


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--clips")
    ap.add_argument("--out", default="hungarian/results")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    main(out=a.out, selftest=True, n_boot=200, n_wild=499) if a.selftest else main(clips=a.clips, out=a.out)
