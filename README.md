# wingbeat-temperature-shift

Does a temperature correction keep insect wingbeat classifiers accurate when the temperature changes?

Optical insect sensors identify species from wingbeat frequency, and wingbeat frequency rises with air temperature. This project measures how much accuracy a classifier loses when the temperature moves away from its training conditions, and how much of that loss a physical frequency correction recovers.

## Status

- **21 December 2026:** analysis plan fixed and committed here before any classifier was trained. See [ANALYSIS_PLAN.md](ANALYSIS_PLAN.md).
- The plan is not filed with a registry. This repository's history is the record of what was decided and when.
- **21 December 2026:** arm 2 run once, with its script committed before the run. A classifier moved across 25 °C loses 25 points of balanced accuracy; one common temperature slope recovers 20 of them; species-specific slopes do not beat the common slope. See [arm2/RESULTS.md](arm2/RESULTS.md).
- **21 December 2026:** arm 1 code frozen after development on two development streams. See [arm1/NOTES.md](arm1/NOTES.md), [dev/STAGE2.md](dev/STAGE2.md) and [CHANGES.md](CHANGES.md). The frozen commit is recorded in [arm1/FROZEN.md](arm1/FROZEN.md).
- **21 December 2026:** arm 1 confirmatory run, once, at the frozen commit. The cost of a temperature change is confirmed on all four streams (H1). The label-free class-specific correction is not confirmed (H2: two of four streams), nor change tracking (H3: both documented changes flagged, plus three others where two were allowed), nor parity with a learner that sees every label (H4: none of four). See [arm1/RESULTS.md](arm1/RESULTS.md).
- **21 December 2026:** exploratory analyses from the plan, and two figures. The label-free temperature state does follow the public temperature levels (correlation 0.62 to 0.89 in five of six streams), but its largest moves mark blocks of a single class. See [exploratory/EXPLORATORY.md](exploratory/EXPLORATORY.md).

## Two arms

1. **Without a thermometer.** On the INSECTS stream benchmark (Souza et al. 2020), where temperature is withheld, estimate the frequency shift from unlabelled readings and undo it.
2. **With a thermometer.** On the WBFInsects file (dos Reis et al. 2018), which has a temperature for every reading, correct each reading with a species-specific slope.

## Data

No data are stored in this repository. The plan lists every source, how it was obtained, and exactly what had been looked at before the plan was fixed.

## Changes to the plan

Any change made after the first commit of `ANALYSIS_PLAN.md` is logged in `CHANGES.md` with its date and reason.
