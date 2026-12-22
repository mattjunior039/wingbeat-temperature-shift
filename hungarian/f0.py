"""Wingbeat frequency of one audio clip, by a harmonic sum.

Fixed on 21 December 2026, before any mosquiTUNER audio was decoded, and checked on
made-up signals only (run this file to repeat the check). The recipe follows the
features of the INSECTS benchmark: the spectrum summed at a candidate frequency and at
two, three and four times it.
"""
import numpy as np
from scipy.ndimage import median_filter
from scipy.signal import welch

F_MIN, F_MAX = 150.0, 1200.0    # candidate wingbeat frequencies, Hz
N_HARM = 4                      # harmonics summed per candidate
SEG_SECONDS = 0.085             # length of one analysis window
BASELINE_HZ = 200.0             # width of the running median that estimates the noise floor
MIN_SECONDS = 0.05              # shorter clips get no estimate


def spectrum(x, sr):
    """Averaged magnitude spectrum divided by its running median, so that a value of about 1
    is the noise floor and a harmonic stands out as a peak."""
    x = np.asarray(x, float)
    if x.ndim > 1:
        x = x.mean(axis=1)
    x = x - x.mean()
    nper = int(min(len(x), round(SEG_SECONDS * sr)))
    nfft = int(2 ** np.ceil(np.log2(4 * nper)))
    f, p = welch(x, fs=sr, window="hann", nperseg=nper, noverlap=int(0.75 * nper), nfft=nfft,
                 detrend="constant", scaling="spectrum")
    a = np.sqrt(p)
    k = max(3, int(round(BASELINE_HZ / (f[1] - f[0]))) | 1)
    base = median_filter(a, size=k, mode="nearest")
    return f, a / np.maximum(base, 1e-300)


def harmonic_score(c, f, a):
    """Mean of the whitened spectrum at c, 2c, 3c and 4c, over the harmonics below the top of the spectrum."""
    c = np.asarray(c, float)
    total = np.zeros_like(c)
    count = np.zeros_like(c)
    for h in range(1, N_HARM + 1):
        inside = h * c <= f[-1]
        total += np.where(inside, np.interp(h * c, f, a), 0.0)
        count += inside
    return total / np.maximum(count, 1)


def wingbeat(x, sr):
    """Returns (frequency in Hz, salience). Salience is the best score divided by the median
    score over all candidates. Both are nan for a clip that is too short or constant."""
    x = np.asarray(x, float)
    if x.ndim > 1:
        x = x.mean(axis=1)
    if len(x) < MIN_SECONDS * sr or np.ptp(x) == 0 or not np.isfinite(x).all():
        return float("nan"), float("nan")
    f, a = spectrum(x, sr)
    cand = np.arange(F_MIN, min(F_MAX, f[-1]) + 0.5, 1.0)
    s = harmonic_score(cand, f, a)
    c0 = cand[int(np.argmax(s))]
    fine = np.arange(c0 - 2.0, c0 + 2.05, 0.1)
    sf = harmonic_score(fine, f, a)
    return float(fine[int(np.argmax(sf))]), float(sf.max() / np.median(s))


def selftest(seed=1):
    """Made-up harmonic tones in noise. Prints the share estimated within 2% of the truth."""
    rng = np.random.default_rng(seed)
    rows = []
    for sr in [8000, 16000, 48000]:
        for dur in [0.2, 0.5, 1.0]:
            for f0 in [320.0, 410.0, 505.0, 640.0, 790.0, 955.0]:
                for amps in [(1, .5, .25, .12), (.3, 1, .4, .2), (.6, .6, .1, .3)]:
                    for snr in [10.0, 1.0]:
                        n = int(sr * dur)
                        t = np.arange(n) / sr
                        drift = 1 + 0.01 * np.sin(2 * np.pi * 1.5 * t + rng.uniform(0, 6.28))   # the tone wanders by 1%
                        phase = 2 * np.pi * np.cumsum(f0 * drift) / sr
                        tone = sum(a * np.sin(h * phase + rng.uniform(0, 6.28)) for h, a in enumerate(amps, 1) if h * f0 < sr / 2)
                        noise = rng.normal(0, 1, n) + 3 * np.cumsum(rng.normal(0, 1, n)) / np.sqrt(n)        # white plus low-frequency rumble
                        x = tone / tone.std() * np.sqrt(snr) + noise / noise.std()
                        est, sal = wingbeat(x, sr)
                        rows.append((sr, dur, f0, snr, est, sal, abs(est / f0 - 1) <= 0.02))
    ok = np.array([r[-1] for r in rows])
    print(f"made-up clips: {len(rows)}; within 2% of the true frequency: {ok.mean():.3f}")
    for snr in [10.0, 1.0]:
        m = np.array([r[3] == snr for r in rows])
        print(f"  signal-to-noise ratio {snr:g}: {ok[m].mean():.3f}")
    for dur in [0.2, 0.5, 1.0]:
        m = np.array([r[1] == dur for r in rows])
        print(f"  clips of {dur:g} s: {ok[m].mean():.3f}")
    bad = [r for r in rows if not r[-1]]
    print("  misses (sample rate, seconds, true, ratio estimated/true):", [(r[0], r[1], r[2], round(r[4] / r[2], 2)) for r in bad][:12])
    return ok.mean()


if __name__ == "__main__":
    selftest()
