# Temperature shift in insect wingbeat classification

**Does a temperature correction keep an insect wingbeat classifier accurate when the temperature changes?**

Optical insect sensors identify species from wingbeat frequency, and wingbeat frequency rises with air temperature. This study measures, on public data, how much accuracy a classifier loses when the temperature moves away from its training conditions, and how much of that loss a physical frequency correction recovers. Each test was fixed in writing before it was run, run once, and then audited.

## Findings

1. **A temperature change costs accuracy.** A classifier lost 7 to 25 points of balanced accuracy on four benchmark streams, and 25 points when it was moved across 25 °C.
2. **With a thermometer, a simple correction recovers most of the loss.** One fitted slope recovers 20 of the 25 points. A published equation with nothing fitted recovers 15. The loss is measured against held-out readings from the training side. A later exploratory check found that a classifier trained at the test temperatures scores higher than that control (0.66 against 0.52), and against it the fitted slope closes about half of the gap.
3. **Without a thermometer, the correction built here recovers only part of the loss.** It estimates the temperature shift from unlabelled readings. It beat no correction on three of four streams and won back 23% to 74% of the loss, depending on the stream and the version. It met none of the three targets set for it in advance.
4. **Whether each class of insect (a species and a sex) needs its own slope is open.** The planned test said no, but an audit found its rule defective. A re-analysis after the fact says yes, by 20 points. A test on fresh recordings could not decide.

![Balanced accuracy with and without a temperature correction](figures/fig1_cost_and_recovery.png)

Balanced accuracy with 95% intervals. **a**, with a thermometer: a classifier trained below 25 °C and scored at 25 °C and above, with each correction. The control is held-out readings from below 25 °C, and the open diamond is the exploratory re-analysis. It lies above the control because the classes are easier to tell apart at 25 °C and above ([follow-up checks](followup/FOLLOWUP.md)). **b**, without a thermometer: four benchmark streams with no correction, with the two label-free corrections, and with a learner that is told every label. Dotted lines mark guessing.

### Verdicts

Every question and its pass mark were fixed before the data were analysed.

| | Question | Data | Verdict | Number behind it |
| --- | --- | --- | --- | --- |
| H1 | Does a temperature change cost accuracy? | Four benchmark streams, no thermometer | **Supported**, 4 of 4 streams | Loss of 0.069 to 0.250 |
| H2 | Does a label-free correction with one factor per class recover it? | Same | Not supported, 2 of 4 streams | −0.015 to +0.036 over a single common factor |
| H3 | Does the estimated shift find the documented temperature changes, and little else? | One stream | Not supported | Both changes found, plus three other flags; two were allowed |
| H4 | Does it come close to a learner that is told every label? | Four streams | Not supported, 0 of 4 streams | Behind by 0.108 to 0.411 |
| H5 | Does a temperature change cost accuracy when the temperature is known? | 101,400 readings with temperature | **Supported** | Loss of 0.251 (0.233 to 0.270) |
| H6 | Do class-specific slopes beat one common slope? | Same | Not supported; the rule was later found defective | −0.026 (−0.035 to −0.017) |
| F1 | Does a correction help on fresh recordings? | 435 mosquitoes recorded in Hungary | Inconclusive | +0.038 (−0.123 to +0.124) |
| F2 | Do group-specific slopes beat a common slope there? | Same | Inconclusive | +0.067 (−0.190 to +0.122) |
| F3 | Do the groups' slopes differ there? | Same | Not supported | p = 0.86 |

Scores are balanced accuracy: the share identified correctly, averaged over classes, from 0 to 1. A point is 0.01. Brackets are 95% intervals. For F1 and F2 the number is from the design that trains below 25 °C and tests above; the second design was inconclusive as well. A class is a species and a sex, and so is a group in the fresh recordings.

## What was tested

| | Arm 1: no thermometer | Arm 2: with a thermometer | Fresh recordings |
| --- | --- | --- | --- |
| Data | INSECTS stream benchmark (Souza et al. 2020): optical-sensor readings of three mosquito species, both sexes. The temperature changes along each stream and is withheld. | WBFInsects (dos Reis et al. 2018): 101,400 laboratory readings of five classes (three mosquito species, two of them split by sex), each with a wingbeat frequency and an air temperature from 17.8 to 33.1 °C. | mosquiTUNER, Hungarian recordings: 4,405 microphone clips. 435 mosquitoes have a known sex and air temperature, from 20.5 to 31.5 °C. |
| Setup | Train on the first tenth of a stream. Test on the rest. | Train below 25 °C. Test at 25 °C and above. | Train below 25 °C and test above. A second design uses all temperatures and holds out whole recording days. |
| Correction | Estimate the frequency shift from unlabelled readings and undo it, with one factor for all classes or one per class. | Move each frequency to 25 °C with a published equation, with one fitted slope, or with one slope per class. | The same three corrections. |
| Questions | H1 to H4 | H5 and H6 | F1 to F3 |

## How the study was run

1. **Plan first.** Hypotheses, data splits and pass marks were committed before any classifier was trained.
2. **Development on separate data.** The method of arm 1 was built on two of the six benchmark streams. The other four were held back: only a fingerprint of each reading had been computed, to find readings shared between streams. The scripts of arm 2 and of the Hungarian test were checked only on made-up readings and frequencies.
3. **Frozen code.** Each script was committed before it was run on its test data, and has not changed since.
4. **One run.** Each test was run a single time and reported whichever way it came out.
5. **Every change logged.** Each departure from the plan is listed in [CHANGES.md](CHANGES.md) with its date and reason.
6. **Two audits.** They looked for leaked information and for unsound methods. They found no leakage, and they found faults in the study's own procedures, which are reported.

## Where to find what

All steps but the last three were made on 21 December 2026, in this order. The last three were committed on 22 December 2026.

| Step | Result | Write-up |
| --- | --- | --- |
| Analysis plan fixed, before any classifier was trained | | [ANALYSIS_PLAN.md](ANALYSIS_PLAN.md) |
| Arm 2 run once, with its script committed before the run | A classifier moved across 25 °C loses 25 points. One common slope recovers 20 of them. By the plan's rule, class-specific slopes do not beat the common slope. | [arm2/RESULTS.md](arm2/RESULTS.md) |
| Arm 1 code frozen, after development on two streams | | [arm1/NOTES.md](arm1/NOTES.md), [dev/STAGE2.md](dev/STAGE2.md), [arm1/FROZEN.md](arm1/FROZEN.md) |
| Arm 1 confirmatory run, once, at the frozen commit | The cost of a temperature change is confirmed on all four streams (H1). H2, H3 and H4 are not confirmed. | [arm1/RESULTS.md](arm1/RESULTS.md) |
| Exploratory analyses from the plan, and two figures | The label-free state follows the public temperature levels (correlation 0.62 to 0.89 in five of six streams), but its largest moves mark blocks of a single class. A later check with labels found those moves to be real shifts in frequency (last row). | [exploratory/EXPLORATORY.md](exploratory/EXPLORATORY.md) |
| First audit, of both arms | No test label or test reading leaks into any score. The class-specific rule of arm 2 was defective. With a likelihood-based classifier, class-specific slopes beat the common slope by 0.20 on the same data; this is exploratory. | [AUDIT.md](AUDIT.md) |
| Hungarian recordings, with plan and scripts committed before any audio was decoded | F1 and F2 are inconclusive in both designs, and F3 is not supported. The recordings are too few and too scattered to test group-specific correction. Pooled, frequency rises by about 2% per °C, in line with the published general equation. | [hungarian/PLAN.md](hungarian/PLAN.md), [hungarian/RESULTS.md](hungarian/RESULTS.md) |
| Second audit, of the Hungarian test and of the matched control of arm 1 | No leakage and no change to any verdict. Two flaws in the design of the Hungarian test: intervals biased low in one design, a bias against correction in the other. The frequency estimate was confirmed against a second estimator. | [AUDIT_2.md](AUDIT_2.md) |
| Correction, after the paper that describes WBFInsects was read in full | The five labels of that file are classes: three mosquito species, two of them split by sex. The plan and the write-ups above call them species. No analysis, number or verdict changes. Figure 1 was relabelled. | [CHANGES.md](CHANGES.md), [corrections/wbfinsects_classes.ipynb](corrections/wbfinsects_classes.ipynb) |
| Checks against four source papers, after they were read in full | The stream files and the recordings match what the papers describe, with the few differences listed in the log. The general equation is used as printed. For two of the five classes of arm 2 it is applied well above the frequencies it was fitted on. One of the paper's tables implies other coefficients; an exploratory run with those moves the general correction by 0.01 in arm 2. No planned analysis, number or verdict changes. | [CHANGES.md](CHANGES.md), [corrections/checks_against_papers.ipynb](corrections/checks_against_papers.ipynb), [corrections/sensitivity_general_equation.ipynb](corrections/sensitivity_general_equation.ipynb) |
| Follow-up checks, after a review of the draft preprint; all exploratory | Measured with the streams' labels, the shift in frequency follows the label-free state (correlation 0.71 to 0.94 on the four confirmatory streams), and the large moves of the state in one stream are real. The state fails at the hottest level of another stream, where the class mix changes. With the shift taken from the labels the corrected classifier gains 0.03 to 0.08 and stays 0.08 to 0.33 behind the learner that is told every label. In arm 2, a classifier trained at 25 °C and above scores 0.66 on held-out readings from there, against 0.52 for the planned control. No planned analysis, number or verdict changes. One sentence of the second audit has its sign reversed, and the log corrects it. | [followup/FOLLOWUP.md](followup/FOLLOWUP.md), [CHANGES.md](CHANGES.md) |

The folders hold the scripts, tables and notebooks behind each write-up. The figures are in `figures/`. The plan and the write-ups of 21 December keep the word species for the five labels of WBFInsects; read it there as class.

## About the commit history

The plan is not filed with a registry. The commit history is the record of what was decided and when, and any change made after the first commit of `ANALYSIS_PLAN.md` is logged in [CHANGES.md](CHANGES.md).

This repository was assembled on 21 December 2026 from an earlier private one. Commit author fields and tool-specific text in the notebooks changed on the way; plans, scripts, results, commit messages and dates did not. Commit hashes therefore differ from those cited in the documents, and the commits that hold the plans, scripts and results were pushed here together. Commits made after that push are corrections, checks against the source papers and follow-up checks. [CHANGES.md](CHANGES.md) describes each of them, lists each earlier commit's cited and present hash, and says what the dates mean.

## Data

No raw data are stored in this repository. The one derived table is in `hungarian/results/`: the wingbeat frequencies estimated here from mosquiTUNER clips, beside the metadata columns of those clips (mosquiTUNER, CC BY 4.0). The plan lists every source, how it was obtained, and exactly what had been looked at before the plan was fixed.

## Running it again

Versions used: Python 3.13.18, numpy 2.5.3, pandas 3.0.5, scikit-learn 1.9.1, scipy 1.18.1, river 0.26.1 (`requirements.txt`).

```bash
pip install -r requirements.txt
python arm2/run_arm2.py --data WBFInsects.csv --out out
python arm1/run_arm1.py --stream gradual_balanced --data DATA --out out --frozen-commit 8e9b01691c7fe309eb821c5108915bcd14a60cd9
```

`DATA` is a folder that holds the six INSECTS files below, named as shown: 33 feature columns and a class code, no header. They are the copies that the River library downloads for its `Insects` dataset. `WBFInsects.csv` is in the data folder of the repository named in the plan; its sha256 is `24dc3f12c69e9e3a8e206e2a361ae5937da7c3e4700579e4727a6b1ec3ef69ae`.

The script writes the `--frozen-commit` value into every summary file. The value shown is the hash that the frozen commit had when the run was made; [CHANGES.md](CHANGES.md) gives its present hash.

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

```bash
python hungarian/extract_f0.py --zip Dataset.zip --metadata metadata_mosquito_sound_dataset.csv --set hungarian --out clips.csv
python hungarian/run_test.py --clips clips.csv --out out
```

The frequencies this gave are stored in `hungarian/results/hungarian_clips.csv`, so the second command can be run without the archive.

## Sources

- Souza, dos Reis, Maletzke and Batista (2020), [Challenges in benchmarking stream learning algorithms with real-world data](https://arxiv.org/abs/2005.00113): the INSECTS streams.
- dos Reis, Maletzke and Batista (2018), [Unsupervised context switch for classification tasks on data streams with recurrent concepts](https://doi.org/10.1145/3167132.3167189), and its [data files](https://github.com/denismr/Unsupervised-Context-Switch-For-Classification-Tasks/tree/master/data): the WBFInsects readings and their description.
- [mosquiTUNER on Zenodo](https://doi.org/10.5281/zenodo.24118590) (CC BY 4.0): the Hungarian recordings.
- Saha, Genoud, Park and Thomas (2024), [Temperature dependency of insect's wingbeat frequencies](https://doi.org/10.3390/insects15050342): the general equation.

The full list is at the end of [ANALYSIS_PLAN.md](ANALYSIS_PLAN.md).
