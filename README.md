# wingbeat-temperature-shift

Does a temperature correction keep insect wingbeat classifiers accurate when the temperature changes?

Optical insect sensors identify species from wingbeat frequency, and wingbeat frequency rises with air temperature. This project measures how much accuracy a classifier loses when the temperature moves away from its training conditions, and how much of that loss a physical frequency correction recovers.

## Status

- **21 December 2026:** analysis plan fixed and committed here before any classifier was trained. See [ANALYSIS_PLAN.md](ANALYSIS_PLAN.md).
- The plan is not filed with a registry. This repository's history is the record of what was decided and when.
- **21 December 2026:** arm 2 run once, with its script committed before the run. A classifier moved across 25 °C loses 25 points of balanced accuracy; one common temperature slope recovers 20 of them; by the rule fixed in the plan, species-specific slopes do not beat the common slope. See [arm2/RESULTS.md](arm2/RESULTS.md).
- **21 December 2026:** arm 1 code frozen after development on two development streams. See [arm1/NOTES.md](arm1/NOTES.md), [dev/STAGE2.md](dev/STAGE2.md) and [CHANGES.md](CHANGES.md). The frozen commit is recorded in [arm1/FROZEN.md](arm1/FROZEN.md).
- **21 December 2026:** arm 1 confirmatory run, once, at the frozen commit. The cost of a temperature change is confirmed on all four streams (H1). The label-free class-specific correction is not confirmed (H2: two of four streams), nor change tracking (H3: both documented changes flagged, plus three others where two were allowed), nor parity with a learner that sees every label (H4: none of four). See [arm1/RESULTS.md](arm1/RESULTS.md).
- **21 December 2026:** exploratory analyses from the plan, and two figures. The label-free temperature state does follow the public temperature levels (correlation 0.62 to 0.89 in five of six streams), but its largest moves mark blocks of a single class. See [exploratory/EXPLORATORY.md](exploratory/EXPLORATORY.md).
- **21 December 2026:** audit of both arms. No test label or test reading leaks into any score. One procedure was defective: the species-specific rule of arm 2. With a likelihood-based classifier, species-specific slopes beat the common slope by 0.20 on the same data; this is exploratory. See [AUDIT.md](AUDIT.md).
- **21 December 2026:** the Hungarian recordings, a test on data no analysis had touched, with plan and scripts committed before any audio was decoded. Every reading of "does a correction help" and of "do species-specific slopes beat a common slope" is inconclusive, and "the species' slopes differ" is not supported. The recordings are too few and too scattered to test species-specific correction, so the audit's finding stays exploratory. Pooled, frequency rises by about 2% per °C, in line with the published general equation. See [hungarian/RESULTS.md](hungarian/RESULTS.md).
- **21 December 2026:** second audit, of the Hungarian test and of the matched control of arm 1. No leakage and no change to any verdict. It found two flaws in the design of the Hungarian test (intervals biased low in one design, a bias against correction in the other) and confirmed its frequency estimate against a second estimator. See [AUDIT_2.md](AUDIT_2.md).
- **21 December 2026:** this repository was assembled from an earlier private one. Commit author fields and tool-specific text in the notebooks changed; plans, scripts, results, commit messages and dates did not. Commit hashes therefore differ from those cited in the documents. [CHANGES.md](CHANGES.md) lists each with its present hash and says what the dates mean.

## Two arms

1. **Without a thermometer.** On the INSECTS stream benchmark (Souza et al. 2020), where temperature is withheld, estimate the frequency shift from unlabelled readings and undo it.
2. **With a thermometer.** On the WBFInsects file (dos Reis et al. 2018), which has a temperature for every reading, correct each reading with a species-specific slope.

## Data

No raw data are stored in this repository. The one derived table is in `hungarian/results/`: the wingbeat frequencies estimated here from mosquiTUNER clips, beside the metadata columns of those clips (mosquiTUNER, CC BY 4.0). The plan lists every source, how it was obtained, and exactly what had been looked at before the plan was fixed.

## Changes to the plan

Any change made after the first commit of `ANALYSIS_PLAN.md` is logged in `CHANGES.md` with its date and reason.

## Running it again

Versions used: Python 3.13.18, numpy 2.5.3, pandas 3.0.5, scikit-learn 1.9.1, scipy 1.18.1, river 0.26.1 (`requirements.txt`).

```
pip install -r requirements.txt
python arm2/run_arm2.py --data WBFInsects.csv --out out
python arm1/run_arm1.py --stream gradual_balanced --data DATA --out out --frozen-commit 8e9b01691c7fe309eb821c5108915bcd14a60cd9
```

`DATA` is a folder that holds the six INSECTS files below, named as shown: 33 feature columns and a class code, no header. They are the copies that the River library downloads for its `Insects` dataset. `WBFInsects.csv` is in the data folder of the repository named in the plan; its sha256 is `24dc3f12c69e9e3a8e206e2a361ae5937da7c3e4700579e4727a6b1ec3ef69ae`.

| File | Readings | sha256 |
| --- | --- | --- |
| insects_abrupt_balanced.csv | 52,848 | `f368a6f4b7f28ce2e9aa0a9e542e1f6924999cae3e8607f0637549798cb7b94a` |
| insects_incremental_balanced.csv | 57,018 | `0f2a87e7f1bf9a2ede162deff83dec21fa39a3bdd1d3311c93301fea5c088a34` |
| insects_incremental_abrupt_balanced.csv | 79,986 | `c1cd19d429844349009311fa372ee700d5bf0e21545fb61d0d3fba724123188b` |
| insects_incremental_reoccurring_balanced.csv | 79,986 | `f267c0fb1f4e1d68967e2a694305146425181c19a7d3c282b67b252b98407c7a` |
| insects_gradual_balanced.csv | 24,150 | `69128fe3743645e6ac04727603d22a71e6a5d4611b2b4c6b342959d642f48c0b` |
| insects_gradual_imbalanced.csv | 143,323 | `e380c13dbd927b2687e27031cc657b04fb1428a6d1ba77a2e1d84b75ace8c8dc` |

The arm 1 script gives the same output files on a second run; the audit checked this on gradual_balanced.

The Hungarian test (`hungarian/`) needs the mosquiTUNER archive `Dataset.zip` (7,690,222,527 bytes, MD5 `ce1ee9517978aafe39b7228f57406f4f`) and its metadata table from the Zenodo record named in the plan:

```
python hungarian/extract_f0.py --zip Dataset.zip --metadata metadata_mosquito_sound_dataset.csv --set hungarian --out clips.csv
python hungarian/run_test.py --clips clips.csv --out out
```

The frequencies this gave are stored in `hungarian/results/hungarian_clips.csv`, so the second command can be run without the archive.
