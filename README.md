# wingbeat-temperature-shift

Does a temperature correction keep insect wingbeat classifiers accurate when the temperature changes?

Optical insect sensors identify species from wingbeat frequency, and wingbeat frequency rises with air temperature. This project measures how much accuracy a classifier loses when the temperature moves away from its training conditions, and how much of that loss a physical frequency correction recovers.

## Status

- **21 December 2026:** analysis plan fixed and committed here before any classifier was trained. See [ANALYSIS_PLAN.md](ANALYSIS_PLAN.md).
- The plan is not filed with a registry. This repository's history is the record of what was decided and when.

## Two arms

1. **Without a thermometer.** On the INSECTS stream benchmark (Souza et al. 2020), where temperature is withheld, estimate the frequency shift from unlabelled readings and undo it.
2. **With a thermometer.** On the WBFInsects file (dos Reis et al. 2018), which has a temperature for every reading, correct each reading with a species-specific slope.

## Data

No data are stored in this repository. The plan lists every source, how it was obtained, and exactly what had been looked at before the plan was fixed.

## Changes to the plan

Any change made after the first commit of `ANALYSIS_PLAN.md` is logged in `CHANGES.md` with its date and reason.
