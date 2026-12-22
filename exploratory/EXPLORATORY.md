# Exploratory analyses (21 December 2026)

These are the exploratory analyses listed in `ANALYSIS_PLAN.md`, run after the verdicts on H1 to H6 were recorded. None carries a hypothesis test. Code and output are in `exploratory.ipynb`; tables are in `tables/`; the two figures are in `../figures/`.

## 1. The estimated temperature state against public temperature levels

Some readings of every stream also occur in two files released in 2018 that give a temperature range in six levels. The level of those readings is compared with the state that the frozen pipeline estimated, without labels, for their window. Only test windows with at least 20 such readings are used.

| Stream | Role | Shared readings | Test windows used | Spearman correlation, state and level | Mean state at level 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| abrupt_balanced | development | 4,598 | 45 | 0.77 | -0.127 | -0.084 |  | -0.015 | -0.004 | 0.014 |
| incremental_balanced | development | 4,802 | 52 | 0.62 | 0.015 | 0.058 | 0.097 | 0.096 | 0.133 | 0.159 |
| incremental_abrupt_balanced | confirmatory | 8,073 | 50 | 0.84 | 0.035 | 0.062 |  |  |  |  |
| incremental_reoccurring_balanced | confirmatory | 6,528 | 47 | 0.62 | 0.037 | 0.064 |  |  | 0.203 | 0.118 |
| gradual_balanced | confirmatory | 1,184 | 10 | -0.52 | -0.297 | -0.340 |  |  |  | 0.032 |
| gradual_imbalanced | confirmatory | 13,258 | 127 | 0.89 | -0.118 | -0.066 | -0.061 |  |  | -0.035 |

- **The state follows the public level.** The correlation is 0.62 to 0.89 in five of the six streams. The shared readings carry the same label in both sources in every case.
- **gradual_balanced cannot show it.** It has ten usable windows and nearly all its shared readings are at level 1.
- **The state is shrunken.** From level 1 to level 6 it moves by about 0.14 on the two development streams. In the public files the median log wingbeat frequency moves by 0.220 for female *Aedes aegypti* over the same levels.
- **Every flag in incremental_abrupt_balanced sits at the start or end of a block of one class.** The share of male *Ae. albopictus* in the two windows before and after each flag:

| Flag at reading | Move of the state | Share before | Share after | At a documented change |
| --- | --- | --- | --- | --- |
| 21500 | +0.19 | 0.06 | 0.60 | no |
| 26500 | -0.40 | 1.00 | 0.01 | yes |
| 49500 | +0.22 | 0.12 | 1.00 | no |
| 53500 | -0.38 | 1.00 | 0.02 | yes |
| 75500 | +0.24 | 0.09 | 0.84 | no |

- **Where a level is known the state stays between 0.00 and 0.07.** In the windows where male *Ae. albopictus* is more than half of the readings it is between 0.31 and 0.39. None of those windows has a shared reading, so their temperature is unknown.
- **Reading.** The two flags that matched documented changes mark the end of a single-class block. H3 was not supported, and these matches cannot be credited to temperature alone either.

![The label-free state along one stream](../figures/fig2_state_along_stream.png)

Figure 2. The stream incremental_abrupt_balanced in windows of 1,000 readings. Top: the state estimated without labels, the windows it flagged, and the two documented change points (dashed). Middle: mean public temperature level of the shared readings in each window with at least 20 of them. Bottom: share of readings labelled male *Ae. albopictus*. The shaded part is the training window.

## 2. Class sensitivities from the public levels

Shift of the median log wingbeat frequency from level 1, per class, in the public files. The last two columns compare how far each class moves relative to female *Ae. aegypti* with the sensitivities that were calibrated on abrupt_balanced and frozen.

| Class | Level 2 | 3 | 4 | 5 | 6 | Moves, relative to female *Ae. aegypti* | Calibrated ratio |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Ae. aegypti F | 0.080 | 0.129 | 0.167 | 0.193 | 0.220 | 1.00 | 1.00 |
| Ae. aegypti M | 0.098 | 0.189 | 0.247 | 0.309 | 0.352 | 1.54 | 1.43 |
| Cx. quinquefasciatus F | 0.082 | 0.136 | 0.171 | 0.182 | 0.148 | 0.88 | 0.49 |

- **Male *Ae. aegypti* agrees.** 1.54 from the public levels against a calibrated 1.43.
- **Female *Culex quinquefasciatus* does not.** 0.88 against a calibrated 0.49. Its frequency also stops rising after level 5.
- **Reading.** The frozen sensitivity for *Culex* was too low, and one proportional factor does not describe that class. This is a likely reason why class-specific factors did not beat a common factor (H2).
- **Limit.** The public files come from the same recording campaign as the streams, so this is not independent data.

## 3. The wingbeat estimator against the authors' own values

The public files give a wingbeat frequency for each reading. On the shared readings it is compared with the value the pipeline derives from the 33 features.

| Stream | Shared readings | Within 2% | Within 5% | Median difference | Off by a factor of two |
| --- | --- | --- | --- | --- | --- |
| abrupt_balanced | 4,598 | 67% | 91% | 1.4% | 3% |
| incremental_balanced | 4,802 | 68% | 91% | 1.4% | 4% |
| incremental_abrupt_balanced | 8,073 | 74% | 92% | 1.2% | 5% |
| incremental_reoccurring_balanced | 6,528 | 75% | 92% | 1.2% | 4% |
| gradual_balanced | 1,184 | 75% | 92% | 1.2% | 5% |
| gradual_imbalanced | 13,258 | 71% | 92% | 1.3% | 4% |

The estimator is within 5% of the authors' value for 91% to 92% of readings. Between the coolest and the warmest level the median frequency moves by 16% to 42%, depending on the class, so the estimator is fine enough for the task, but 3% to 5% of readings land on the wrong harmonic.

## 4. Simulated temperature swings

WBFInsects readings recorded between 22 and 25 °C serve as a single-temperature dataset (20,673 readings, mean 23.39 °C). A frequency-only classifier is trained on 70% of them. The other 30% are shifted as a temperature change would shift them, either with the species slopes fitted in arm 2 or with the general equation of Saha 2024, and scored with and without the common-slope correction. Guessing gives 0.200.

| Temperature change, °C | Species slopes, no correction | Species slopes, common correction | General equation, no correction | General equation, common correction |
| --- | --- | --- | --- | --- |
| -10 | 0.131 | 0.241 | 0.165 | 0.435 |
| -7.5 | 0.177 | 0.261 | 0.285 | 0.445 |
| -5 | 0.213 | 0.346 | 0.379 | 0.458 |
| -2.5 | 0.380 | 0.429 | 0.483 | 0.521 |
| 0 | 0.539 | 0.539 | 0.539 | 0.539 |
| +2.5 | 0.437 | 0.491 | 0.453 | 0.529 |
| +5 | 0.345 | 0.449 | 0.417 | 0.504 |
| +7.5 | 0.348 | 0.428 | 0.360 | 0.451 |
| +10 | 0.340 | 0.474 | 0.313 | 0.410 |
| +15 | 0.262 | 0.443 | 0.232 | 0.384 |
| +20 | 0.238 | 0.373 | 0.190 | 0.256 |

- **The simulation matches what was observed.** The real readings at 25 °C and above are 5.09 °C warmer than the band on average. The same classifier scores 0.379 on them as recorded and 0.512 with the common slope. The simulation gives 0.345 and 0.448 at that change. A shift in frequency is enough to explain the loss.
- **Larger swings cost more.** Under species-specific shifts, a change of 15 to 20 °C leaves 0.26 to 0.24 without correction and 0.44 to 0.37 with the common slope.
- **Discarded first version.** It moved every reading to 25 °C with its own species' slope before training. That writes the label into the feature and gave 0.906 at no change. It is kept in the notebook, marked as discarded.

## 5. General correction

Done within arm 2: the general equation of Saha 2024 raised balanced accuracy on WBFInsects from 0.270 to 0.417, against 0.469 for the fitted common slope. The other files with temperature give levels, not degrees, so the equation cannot be applied to them.

## 6. The species-specific rule of arm 2

Re-examined in the audit, which found the planned rule defective. With a smooth density per species, species slopes score 0.666 on the test side against 0.466 for the common slope. The account, its checks and its limits are in `../AUDIT.md`.

## Hungarian recordings and other sources

Done later the same day, not as an exploratory look but as a test with its own plan, fixed before any audio was decoded. It decided nothing about temperature correction: the recordings are too few and too scattered. See `../hungarian/PLAN.md` and `../hungarian/RESULTS.md`.

## Figure 1

![Balanced accuracy with and without a thermometer](../figures/fig1_cost_and_recovery.png)

Figure 1. Balanced accuracy with 95% bootstrap intervals. a, WBFInsects: a frequency-only classifier trained below 25 °C and tested on 50,700 readings at 25 °C and above, with each correction; the control is held-out readings from below 25 °C. Filled marks are the planned run. The open diamond is exploratory: species slopes with a smooth density per species in place of the forest and the plan's rule, made after the audit found that rule defective (`../AUDIT.md`). b, the four confirmatory INSECTS streams: a frozen classifier trained on the first 10%, scored on later readings that occur in neither development stream, with no correction and with the two label-free corrections; the adaptive learner is tested and then trained on every label. Dotted lines mark guessing.
