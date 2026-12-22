"""Wingbeat frequency of every clip of a chosen set, read straight from the mosquiTUNER archive.

Two sets, both fixed in hungarian/PLAN.md before any audio was decoded:
  hungarian   every clip of the AUGUSTIN source (the Hungarian recordings)
  cross       a fixed random sample of clips of Aedes aegypti, Aedes albopictus and Culex
              quinquefasciatus from the other sources that record a temperature

The frequency comes from hungarian/f0.py and nothing else. No clip is dropped: a clip that is
missing from the archive, cannot be read or gets no estimate keeps its row, with the reason.

Use:
    python hungarian/extract_f0.py --zip Dataset.zip --metadata metadata.csv --set hungarian --out clips.csv
"""
import argparse
import io
import sys
import warnings
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import wavfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from f0 import wingbeat  # noqa: E402

SEED = 20261221
PER_CELL = 500
BENCHMARK_SPECIES = ["Aedes aegypti", "Aedes albopictus", "Culex quinquefasciatus"]


def read_metadata(path):
    m = pd.read_csv(path, sep=None, engine="python", encoding="latin-1", on_bad_lines="skip")
    m["T"] = pd.to_numeric(m["Temperature"], errors="coerce")
    return m


def chosen(m, which):
    if which == "hungarian":
        return m[m.Original_dataset == "AUGUSTIN"]
    o = m[(m.Original_dataset != "AUGUSTIN") & m.Species.isin(BENCHMARK_SPECIES) & m["T"].notna()].copy()
    o["Sex"] = o.Sex.where(o.Sex.isin(["F", "M"]), "not recorded")
    rng = np.random.default_rng(SEED)
    parts = []
    for _, cell in o.groupby(["Original_dataset", "Species", "Sex"], sort=True):
        ids = np.sort(cell.SegmentID.astype(str).to_numpy())
        take = ids if len(ids) <= PER_CELL else rng.choice(ids, PER_CELL, replace=False)
        parts.append(cell[cell.SegmentID.astype(str).isin(set(take))])
    return pd.concat(parts)


def member_names(z):
    """SegmentID -> archive member: the file name without its folders and ending."""
    names, repeated = {}, 0
    for n in z.namelist():
        if n.lower().endswith(".wav"):
            stem = Path(n).stem
            repeated += stem in names
            names.setdefault(stem, n)
    return names, repeated


def decode(raw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        sr, x = wavfile.read(io.BytesIO(raw))
    return int(sr), np.asarray(x, float)


def run(zip_path, metadata, which, out):
    sel = chosen(read_metadata(metadata), which)
    rows = []
    with zipfile.ZipFile(zip_path) as z:
        names, repeated = member_names(z)
        for r in sel.itertuples(index=False):
            row = {"SegmentID": r.SegmentID, "Original_dataset": r.Original_dataset, "Individual_ID": r.Individual_ID, "Species": r.Species,
                   "Sex": r.Sex, "T": r.T, "Date": r.Date_recording, "Time": r.Time_recording, "Model": r.Model, "Lab_field": r.Lab_field,
                   "Number_of_mosquitoes": r.Number_of_mosquitoes, "sample_rate": np.nan, "seconds": np.nan, "f0": np.nan, "salience": np.nan}
            name = names.get(str(r.SegmentID))
            if name is None:
                row["status"] = "not in the archive"
            else:
                try:
                    sr, x = decode(z.read(name))          # zipfile checks the member's CRC-32 here
                    f, s = wingbeat(x, sr)
                    row.update(sample_rate=sr, seconds=len(x) / sr, f0=f, salience=s, status="ok" if np.isfinite(f) else "no estimate")
                except Exception as e:                     # noqa: BLE001  (the reason is kept in the row)
                    row["status"] = f"unreadable: {type(e).__name__}"
            rows.append(row)
    clips = pd.DataFrame(rows)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    clips.to_csv(out, index=False)
    print(f"set '{which}': {len(clips)} clips | file names repeated in the archive: {repeated}")
    print("status:", clips.status.value_counts().to_dict())
    print("sample rates:", clips.sample_rate.value_counts(dropna=False).to_dict())
    print("seconds:", clips.seconds.describe(percentiles=[.05, .5, .95]).round(3).to_dict())
    return clips


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", required=True)
    ap.add_argument("--metadata", required=True)
    ap.add_argument("--set", choices=["hungarian", "cross"], required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    run(a.zip, a.metadata, a.set, a.out)
