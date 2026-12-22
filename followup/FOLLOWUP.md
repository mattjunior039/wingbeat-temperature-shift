# Follow-up checks (22 December 2026)

Made after every result was known, in answer to a review of the draft preprint. All of them are exploratory. No planned analysis was run again and no verdict changes. Code and output are in `estimate_against_labels.ipynb` and `checks_after_review.ipynb`; tables are in `tables/`.

Three things change in how the earlier write-ups should be read.

- The large moves of the label-free state in `incremental_abrupt_balanced` were real shifts in frequency. `exploratory/EXPLORATORY.md` had read them as an effect of the class in those windows.
- The control of arm 2 is not the highest score that its test readings allow. A classifier trained at 25 °C and above scores 0.66 on held-out readings from there, against 0.52 below 25 °C.
- One sentence of `AUDIT_2.md` has the wrong sign (section 3).

## 1. The estimated shift against a shift measured with labels

The labels of the streams, which the method never saw, give a direct measure of the shift. For each class with at least 30 readings in a window and at least 20 in the first tenth, it is the class's median log wingbeat frequency in the window minus its median in the first tenth. A window's value is the mean over those classes, weighted by their number of readings. The state model of the frozen script was also fitted again with class weights taken from the true labels. `arm1/run_arm1.py` is imported unchanged.

### The estimate follows the measured shift

Over the test windows that have a measured shift for at least half of their readings:

| Stream | Role | Test windows | Used | Correlation, estimate and measured shift | Mean difference |
| --- | --- | --- | --- | --- | --- |
| incremental_abrupt_balanced | evaluation | 72 | 72 | 0.943 | −0.025 |
| incremental_reoccurring_balanced | evaluation | 72 | 72 | 0.837 | −0.046 |
| gradual_balanced | evaluation | 22 | 20 | 0.884 | −0.054 |
| gradual_imbalanced | evaluation | 129 | 129 | 0.710 | +0.030 |
| abrupt_balanced | development | 47 | 47 | 0.898 | −0.001 |
| incremental_balanced | development | 52 | 52 | 0.706 | −0.076 |

The estimate is the common state of the planned run, on a natural log scale. The correlation is Pearson's.

### The large moves in incremental_abrupt_balanced are real

Eight windows of that stream hold only male *Aedes albopictus* (readings 23,000 to 25,999, 50,000 to 52,999 and 77,000 to 78,999). Each block ends a temperature cycle.

- In those windows the class has a median wingbeat frequency of 889 to 945 Hz. In the first tenth it has 654 Hz (76 readings), and in the test windows of known public level 1 it has 732 Hz.
- That is a measured shift of 0.306 to 0.368. The label-free estimate there is 0.328 to 0.388, and the state fitted with true labels 0.256 to 0.312.

The five flags of the planned run (H3), beside the move of the measured shift across the same two windows:

| Flag at reading | Estimated move | Measured move | Move of the state fitted with true labels | At a documented change |
| --- | --- | --- | --- | --- |
| 21,500 | +0.192 | +0.068 | +0.080 | no |
| 26,500 | −0.396 | −0.399 | −0.280 | yes |
| 49,500 | +0.220 | +0.131 | +0.108 | no |
| 53,500 | −0.384 | −0.400 | −0.320 | yes |
| 75,500 | +0.240 | +0.120 | +0.076 | no |

- The three flags outside the documented changes sit where each cycle warms fastest. The measured shift rises there too, by 0.07 to 0.13.
- The estimate overstates those rises because it runs low just before them. In the three windows before the first block it reads 0.056 to 0.068, against a measured 0.134 to 0.154.
- The flag rule of the plan, applied to the measured shift itself, also raises five flags: both documented changes and three others. H3 allowed two others.

This replaces the reading in section 1 of `exploratory/EXPLORATORY.md`, which said that the two matched flags could not be credited to temperature and that the temperature of the single-class windows was unknown. That file is left as committed.

### Where the estimate fails

In `incremental_reoccurring_balanced`, the readings shared with the 2018 files put twelve windows (33,000 to 44,999) at or just under the hottest public level.

| Readings | Mean public level | Estimated without labels | Measured with labels | Fitted with true labels | Share of male *Ae. aegypti* | Share of male *Ae. albopictus* |
| --- | --- | --- | --- | --- | --- | --- |
| 27,000 to 32,999 | not known | 0.340 to 0.396 | 0.328 to 0.350 | 0.284 to 0.320 | 0.45 to 0.58 | 0.01 to 0.11 |
| 33,000 to 33,999 | 6.0 | 0.296 | 0.308 | 0.264 | 0.30 | 0.09 |
| 34,000 to 39,999 | 6.0 | 0.112 to 0.184 | 0.280 to 0.289 | 0.236 to 0.252 | 0.12 to 0.17 | 0.08 to 0.11 |
| 40,000 to 44,999 | 5.9 to 6.0 | 0.024 to 0.028 | 0.235 to 0.248 | 0.208 to 0.224 | 0.00 | 0.04 to 0.10 |
| 45,000 to 47,999 | 5.4 to 5.5 | 0.212 | 0.267 to 0.270 | 0.240 | 0.00 | 0.24 to 0.25 |
| 48,000 to 48,999 | not known | 0.008 | 0.292 | 0.272 | 0.00 | 0.04 |
| 49,000 to 52,999 | not known | 0.268 to 0.304 | 0.244 to 0.288 | 0.212 to 0.256 | 0.00 | 0.18 to 0.79 |

Across the twelve windows the estimate falls from 0.296 to 0.024, while the measured shift stays between 0.235 and 0.308. What changes is the class mix. Median wingbeat frequency by class, in Hz (blank under 30 readings):

| Readings | *Ae. aegypti* F | *Ae. aegypti* M | *Ae. albopictus* F | *Ae. albopictus* M | *Cx. quinquefasciatus* F | *Cx. quinquefasciatus* M |
| --- | --- | --- | --- | --- | --- | --- |
| First tenth | 444 | 654 | 468 | 649 | 410 | 621 |
| Test windows of known level 1 | 489 | 678 | 500 | 733 | 431 | 650 |
| 27,000 to 32,999 | 603 | 1007 | | 991 | 503 | 734 |
| 34,000 to 39,999 | 611 | 991 | 674 | 946 | 506 | 733 |
| 40,000 to 43,999 | 605 | | 644 | 944 | 490 | 707 |

- At the hottest level, the females of the two *Aedes* species beat at 605 to 674 Hz. That is where the males of all three species were in the first tenth (621 to 654 Hz).
- The males of the two *Aedes* species, at 944 to 991 Hz, beat far faster than any class did in the first tenth. While they are more than half of a window, the estimate is accurate. Where few of them are left, it falls.
- At 40,000 to 43,999 the classifier called 31% to 35% of the readings male *Ae. aegypti*, although the windows hold none. It named 9% to 11% of the readings correctly, against 51% to 53% with the state fitted with true labels.

So the method can take warm females for cool males. A change in the class mix then looks like a fall in temperature.

### What the errors cost

The frozen correction was scored again on the same readings and with the same bootstrap, with the shift taken from the labels. Balanced accuracy on the later readings that occur in neither development stream, with 95% intervals:

| Shift used | incremental_abrupt_balanced | incremental_reoccurring_balanced | gradual_balanced | gradual_imbalanced |
| --- | --- | --- | --- | --- |
| None | 0.429 (0.409 to 0.451) | 0.315 (0.273 to 0.356) | 0.296 (0.235 to 0.354) | 0.452 (0.426 to 0.478) |
| Label-free, common factor (the run) | 0.465 (0.451 to 0.478) | 0.411 (0.382 to 0.437) | 0.323 (0.312 to 0.333) | 0.535 (0.519 to 0.551) |
| Label-free, class-specific factors (the run) | 0.472 (0.454 to 0.486) | 0.447 (0.418 to 0.473) | 0.325 (0.303 to 0.344) | 0.520 (0.506 to 0.534) |
| Fitted with true labels, common factor | 0.503 (0.492 to 0.513) | 0.502 (0.494 to 0.509) | 0.392 (0.373 to 0.409) | 0.569 (0.562 to 0.576) |
| Fitted with true labels, class-specific factors | 0.498 (0.486 to 0.508) | 0.517 (0.506 to 0.527) | 0.391 (0.370 to 0.409) | 0.550 (0.543 to 0.558) |
| Measured shift, one value per window | 0.490 (0.480 to 0.500) | 0.481 (0.467 to 0.492) | 0.378 (0.354 to 0.400) | 0.565 (0.558 to 0.572) |
| Measured shift of each class | 0.503 (0.496 to 0.511) | 0.523 (0.510 to 0.533) | 0.409 (0.399 to 0.418) | 0.551 (0.543 to 0.559) |
| Adaptive reference, given every label (the run) | 0.790 (0.759 to 0.812) | 0.767 (0.674 to 0.800) | 0.736 (0.695 to 0.775) | 0.628 (0.615 to 0.640) |

- The cell reproduces the twelve committed scores of the planned run before it reports anything new.
- With each class's measured shift, class-specific factors score 0.032, 0.076, 0.083 and 0.031 higher than with the label-free estimate. The intervals are +0.019 to +0.049, +0.051 to +0.101, +0.062 to +0.110 and +0.020 to +0.042.
- The adaptive reference stays 0.286, 0.245, 0.328 and 0.077 ahead. So most of the distance behind H4 does not come from the estimate of the shift.

Part of that distance comes from classes that were nearly absent from the training data. The numbers below are from the committed tables of the planned run.

- In the two incremental streams the first tenth holds 76 and 79 male *Ae. albopictus*, of which 53 and 55 fell in the training part. The classifier named none of the 2,640 scored readings of that class in either stream, with or without correction. The adaptive reference named all of them in one stream and 71% in the other.
- In `gradual_balanced` the first tenth holds no female *Ae. albopictus*, 30 males of that species and 14 male *Cx. quinquefasciatus*. Recall of the first two is 0.000, and of the third 0.016 without correction and 0.000 with either correction.

![The estimated shift and the shift measured with labels along two streams](../figures/label_based_shift_along_streams.png)

The estimated shift and the shift measured with labels along two evaluation streams, in windows of 1,000 readings. **a**, `incremental_abrupt_balanced`, with the windows that the planned run flagged as changes (triangles). **b**, `incremental_reoccurring_balanced`; the bar marks the windows whose shared readings have a mean public level above 5.75. Blue: the common state estimated without labels. Black: the shift measured with labels. The strips give the share of readings labelled male *Ae. albopictus* (dark) and male *Ae. aegypti* (grey). Dashed lines mark the documented change points, and the shaded part is the first tenth.

### Limits

- The labels belong to the streams under test. These scores cannot be reached by a sensor in use. They explain the planned results.
- The measured shift is relative to each class's median in the first tenth and rests on the wingbeat frequency that the script derives, which lands on a wrong harmonic for 3% to 5% of readings (`exploratory/EXPLORATORY.md`, section 3).
- A class with fewer than 30 readings in a window, or fewer than 20 in the first tenth, takes the window's value. In `gradual_balanced` that holds for female *Ae. albopictus* and male *Cx. quinquefasciatus* in every window, and one window (12,000 to 12,999) has no measured shift at all and takes the state fitted with true labels.
- The public levels cover only the readings shared with the 2018 files.

## 2. A control from the warm side of WBFInsects

The first audit's exploratory score for class-specific slopes, 0.666, lies above the planned control, 0.521. To see why, the readings at 25 °C and above were split at random into 70% for training and 30% for scoring, stratified by class, as the readings below 25 °C had been. `arm2/run_arm2.py` is imported unchanged.

The planned forest, with the frequency as its only input and no correction:

| Trained on | Scored on | Balanced accuracy |
| --- | --- | --- |
| Below 25 °C | Held-out readings below 25 °C (the planned control) | 0.521 (0.504 to 0.538) |
| 25 °C and above | Held-out readings at 25 °C and above | 0.661 (0.651 to 0.671) |
| Below 25 °C | All readings at 25 °C and above (the planned test) | 0.270 (0.265 to 0.275) |

In five other random splits, and in five splits that held out 30% of the blocks of 500 consecutive readings of a side, the forest scored 0.655 to 0.668 at 25 °C and above and 0.508 to 0.540 below. Those forests had 200 trees.

The density classifier of the first audit, with each correction:

| Trained on | Scored on | No correction | Common slope | Class-specific slopes |
| --- | --- | --- | --- | --- |
| Below 25 °C | Held-out readings below 25 °C | 0.517 (0.500 to 0.532) | 0.553 (0.536 to 0.571) | 0.556 (0.539 to 0.574) |
| 25 °C and above | Held-out readings at 25 °C and above | 0.661 (0.651 to 0.671) | 0.703 (0.692 to 0.713) | 0.718 (0.707 to 0.729) |
| Below 25 °C | The same held-out readings at 25 °C and above | 0.275 (0.267 to 0.283) | 0.471 (0.462 to 0.479) | 0.664 (0.655 to 0.673) |
| Below 25 °C | All readings at 25 °C and above | 0.280 (0.276 to 0.285) | 0.466 (0.462 to 0.471) | 0.666 (0.661 to 0.671) |
| Below 25 °C | All readings at 25 °C and above, each corrected at the mean test temperature | 0.280 (0.276 to 0.285) | 0.471 (0.466 to 0.476) | 0.648 (0.642 to 0.653) |

- The classes are easier to tell apart at 25 °C and above. The planned control therefore understates what a classifier trained at the test temperatures reaches.
- The 0.666 is below what the warm side allows. On the same held-out readings, class-specific slopes stay 0.054 (0.045 to 0.063) below a classifier trained and corrected the same way on the warm side.
- "One slope recovers 20 of the 25 points" is measured against the planned control. Against the warm control, the uncorrected forest (0.270) is 0.39 behind, and the common slope (0.469) closes about half of that distance.
- H5 is not affected. Its rule compares the planned control with the planned test, and against the warm control the cost would be larger.
- Most of the gain of class-specific slopes comes from each class's average shift between the two sides. With every test reading corrected at the mean test temperature (28.5 °C), class-specific slopes still score 0.648 and the common slope 0.471. With the temperatures shuffled among the test readings, five times, they score 0.590 to 0.594 and 0.441 to 0.448. The first audit's shuffle used smaller densities and gave 0.592 and 0.446.

Straight lines fitted on each side of 25 °C differ (`tables/reviewer_points_wbf_slopes_by_side.csv`). For labels 2 and 3 the slope is 31.8 and 22.8 Hz per °C below 25 °C, and 14.6 and 12.6 above. The median frequency of label 5 per whole degree jumps between about 390 to 420 Hz and 510 to 690 Hz, as a label that holds two groups of readings would. A line fitted below 25 °C is therefore a rough description of what happens above it. These numbers are descriptive.

Limits: the file gives no insect identities, so held-out readings on either side can come from insects that are also in the training part. Both controls share that limit.

## 3. Smaller numbers

### How much of the loss a correction won back

On the classes that the control and the test set share (H1), the gain of each label-free correction as a share of the loss:

| Stream | Classes compared | Loss | Common factor | Class-specific factors |
| --- | --- | --- | --- | --- |
| incremental_abrupt_balanced | 5 | 0.069 | 63% | 74% |
| incremental_reoccurring_balanced | 5 | 0.235 | 49% | 67% |
| gradual_balanced | 3 | 0.250 | 23% | 25% |
| gradual_imbalanced | 5 | 0.201 | 50% | 41% |

Summed over the four streams, the common factor won back 42% of the loss and class-specific factors 47%. In arm 2, against the planned control, the common slope won back 79% and the general equation 59%.

### The two sides of WBFInsects

The readings below 25 °C have a mean temperature of 21.7 °C, and those at 25 °C and above 28.5 °C. The two sides are 6.8 °C apart; the file spans 17.8 to 33.1 °C. In the Hungarian test the two sides are 3.4 °C apart.

### The range of the general equation

The equation of Saha et al. (2024) was fitted to five clusters whose mean frequencies run from 50.5 to 525.6 Hz. Of the readings at 25 °C and above, 69.3% lie above 525.6 Hz (35,137 of 50,700). They come from all five labels: 43%, 99%, 80%, 100% and 58% of the test readings of labels 1 to 5.

### The slope orders of the first audit

With the five slopes handed to the labels in all 120 orders, the true order scores 0.669. The other orders have a median of 0.402 and a worst of 0.128. The best of them, 0.664, swaps labels 1 and 5, whose slopes are 8.3 and 10.1 Hz per °C.

### The mosquitoes of the Hungarian test

- 435 have a known sex and temperature.
- 351 belong to the seven groups with at least 20 mosquitoes (the split by date). The other 84 belong to 18 smaller groups.
- 338 enter the test of slopes and figure 3, after 13 frequencies were set aside as wrong harmonics.
- 301 enter the split at 25 °C: 176 for training and 125 for testing. Of the other 50, 25 are female *Ochlerotatus geniculatus*, a group with no mosquito on the training side, and 25 were recorded below 25 °C on a date that also has a recording at 25 °C or above.

### A sign in the second audit

Finding 6 of `AUDIT_2.md` says that holding out whole blocks changes the control of arm 1 "by −0.005 to +0.024". The table behind it, `audit2/tables/audit2_arm1_control_split.csv`, holds the random split minus the blocks of 200. Holding out whole blocks therefore changes the control by −0.024 to +0.005. The conclusion stands: the change is within the spread between random splits (0.003 to 0.029). The audit is left as committed.
