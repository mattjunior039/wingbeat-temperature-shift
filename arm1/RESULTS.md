# Arm 1 result (21 December 2026)

One run of `arm1/run_arm1.py` at the frozen commit `8e9b016` on the four confirmatory streams. It started at 03:14 and ended at 03:25 UTC on 22 December 2026 (21 December, Pacific time). No stream failed, no reading was dropped, and no window failed to converge. Nothing was changed or run again. The full output is in `confirmatory_run.ipynb`, and the tables are in `results/`.

## Verdicts

| Hypothesis | Rule in the plan | Streams where the rule holds | Verdict |
| --- | --- | --- | --- |
| H1, cost | Control minus no correction is at least 0.05, interval above 0 | 4 of 4 | **Supported** |
| H2, recovery | Class-specific beats both no correction and a common correction, both intervals above 0 | 2 of 4 | **Not supported** |
| H3, tracking | In incremental_abrupt_balanced, both documented changes flagged and at most two other flags | Both flagged, three other flags | **Not supported** |
| H4, labels not needed | Adaptive reference minus class-specific, upper end of the interval below 0.05 | 0 of 4 | **Not supported** |

H1, H2 and H4 needed three of four streams.

## Balanced accuracy

Readings that also occur in a development stream are left out. Brackets are 95% intervals from 2,000 block-bootstrap resamples.

| Stream | Test readings scored | No correction | Common correction | Class-specific correction | Adaptive reference, every label |
| --- | --- | --- | --- | --- | --- |
| incremental_abrupt_balanced | 50,555 of 71,988 | 0.429 (0.409 to 0.451) | 0.465 (0.451 to 0.478) | 0.472 (0.454 to 0.486) | 0.790 (0.759 to 0.812) |
| incremental_reoccurring_balanced | 48,794 of 71,988 | 0.315 (0.273 to 0.356) | 0.411 (0.382 to 0.437) | 0.447 (0.418 to 0.473) | 0.767 (0.674 to 0.800) |
| gradual_balanced | 15,788 of 21,735 | 0.296 (0.235 to 0.354) | 0.323 (0.312 to 0.333) | 0.325 (0.303 to 0.344) | 0.736 (0.695 to 0.775) |
| gradual_imbalanced | 108,088 of 128,991 | 0.452 (0.426 to 0.478) | 0.535 (0.519 to 0.551) | 0.520 (0.506 to 0.534) | 0.628 (0.615 to 0.640) |

## The differences behind each rule

| Stream | H1: control minus no correction | H2: class-specific minus none | H2: class-specific minus common | H4: adaptive reference minus class-specific |
| --- | --- | --- | --- | --- |
| incremental_abrupt_balanced | +0.069 (+0.034 to +0.106), 5 classes, met | +0.043 (+0.023 to +0.060) | +0.007 (+0.0001 to +0.012), met | +0.318 (+0.286 to +0.344), not met |
| incremental_reoccurring_balanced | +0.235 (+0.182 to +0.291), 5 classes, met | +0.132 (+0.094 to +0.171) | +0.036 (+0.020 to +0.054), met | +0.321 (+0.229 to +0.367), not met |
| gradual_balanced | +0.250 (+0.128 to +0.379), 3 classes, met | +0.029 (-0.036 to +0.095) | +0.003 (-0.017 to +0.020), not met | +0.411 (+0.368 to +0.451), not met |
| gradual_imbalanced | +0.201 (+0.166 to +0.234), 5 classes, met | +0.068 (+0.054 to +0.082) | -0.015 (-0.023 to -0.007), not met | +0.108 (+0.088 to +0.125), not met |

H1 compares the control and the test set on the classes that have at least 30 scored readings in both (see `CHANGES.md`). The number of classes is given in the table.

## Other planned comparisons

| Stream | Common minus none | Wrong direction minus none | Frequency-free classifier minus none | 8-NN: class-specific minus none | 8-NN: class-specific minus common |
| --- | --- | --- | --- | --- | --- |
| incremental_abrupt_balanced | +0.036 (+0.020 to +0.050) | -0.074 (-0.085 to -0.064) | -0.133 (-0.150 to -0.116) | +0.049 (+0.038 to +0.061) | +0.014 (+0.010 to +0.017) |
| incremental_reoccurring_balanced | +0.096 (+0.068 to +0.123) | -0.036 (-0.055 to -0.018) | -0.054 (-0.085 to -0.023) | +0.123 (+0.093 to +0.154) | +0.027 (+0.020 to +0.035) |
| gradual_balanced | +0.027 (-0.025 to +0.080) | -0.040 (-0.056 to -0.025) | -0.047 (-0.089 to -0.003) | +0.059 (+0.0001 to +0.120) | +0.015 (+0.003 to +0.026) |
| gradual_imbalanced | +0.083 (+0.070 to +0.096) | -0.133 (-0.147 to -0.119) | -0.111 (-0.128 to -0.094) | +0.072 (+0.059 to +0.086) | -0.011 (-0.017 to -0.004) |

## Change flags

| Stream | Documented change points | Flags (reading, move) | Matched | Other flags | Shuffled windows meeting the rule |
| --- | --- | --- | --- | --- | --- |
| incremental_abrupt_balanced | 26568, 53364 | 21500 (+0.19), 26500 (-0.40), 49500 (+0.22), 53500 (-0.38), 75500 (+0.24) | 2 of 2 | 3 | 0.000 of 1,000 orders |
| incremental_reoccurring_balanced | 26568, 53364 | 21500 (+0.18), 34500 (-0.18), 39500 (-0.11), 44500 (+0.19), 47500 (-0.20), 49500 (+0.30), 53500 (-0.30), 75500 (+0.24) | 1 of 2 | 7 | 0.000 of 1,000 orders |
| gradual_balanced | 14028 | 3500 (-0.13), 11500 (+0.15), 14500 (-0.36) | 1 of 1 | 2 | 0.000 of 1,000 orders |
| gradual_imbalanced | 58159 | none | 0 of 1 | 0 | 0.016 of 1,000 orders |

Only incremental_abrupt_balanced carries a rule (H3). The other three rows are reported for completeness.

## Scores on all readings

The same comparisons with shared readings kept in. The verdicts do not change.

| Stream | H1: control minus none | H2: class-specific minus none | H2: class-specific minus common | H4: adaptive reference minus class-specific |
| --- | --- | --- | --- | --- |
| incremental_abrupt_balanced | +0.075 (+0.045 to +0.106) | +0.040 (+0.023 to +0.057) | +0.007 (+0.001 to +0.012) | +0.283 (+0.248 to +0.311) |
| incremental_reoccurring_balanced | +0.251 (+0.197 to +0.306) | +0.131 (+0.096 to +0.168) | +0.033 (+0.018 to +0.051) | +0.346 (+0.299 to +0.386) |
| gradual_balanced | +0.288 (+0.156 to +0.409) | +0.050 (-0.017 to +0.110) | +0.005 (-0.013 to +0.021) | +0.405 (+0.352 to +0.450) |
| gradual_imbalanced | +0.206 (+0.174 to +0.239) | +0.070 (+0.056 to +0.085) | -0.013 (-0.021 to -0.005) | +0.103 (+0.085 to +0.119) |

## Training windows and recall per class

Readings of each class in the training part (70% of the first 10% of the stream), and recall on unshared test readings with no correction, with the class-specific correction, and for the adaptive reference.

| Stream | Class | Training readings | No correction | Class-specific | Adaptive reference |
| --- | --- | --- | --- | --- | --- |
| incremental_abrupt_balanced | Ae. aegypti F | 880 | 0.460 | 0.730 | 0.650 |
| incremental_abrupt_balanced | Ae. aegypti M | 1,563 | 0.748 | 0.640 | 0.657 |
| incremental_abrupt_balanced | Ae. albopictus F | 501 | 0.280 | 0.194 | 0.622 |
| incremental_abrupt_balanced | Ae. albopictus M | 53 | 0.000 | 0.000 | 1.000 |
| incremental_abrupt_balanced | Cx. quinquefasciatus F | 563 | 0.416 | 0.464 | 0.892 |
| incremental_abrupt_balanced | Cx. quinquefasciatus M | 2,038 | 0.671 | 0.802 | 0.919 |
| incremental_reoccurring_balanced | Ae. aegypti F | 878 | 0.284 | 0.636 | 0.720 |
| incremental_reoccurring_balanced | Ae. aegypti M | 1,558 | 0.670 | 0.775 | 0.766 |
| incremental_reoccurring_balanced | Ae. albopictus F | 498 | 0.241 | 0.209 | 0.649 |
| incremental_reoccurring_balanced | Ae. albopictus M | 55 | 0.000 | 0.000 | 0.713 |
| incremental_reoccurring_balanced | Cx. quinquefasciatus F | 571 | 0.279 | 0.347 | 0.880 |
| incremental_reoccurring_balanced | Cx. quinquefasciatus M | 2,038 | 0.415 | 0.714 | 0.876 |
| gradual_balanced | Ae. aegypti F | 759 | 0.640 | 0.824 | 0.585 |
| gradual_balanced | Ae. aegypti M | 805 | 0.553 | 0.894 | 0.392 |
| gradual_balanced | Ae. albopictus F | 0 | 0.000 | 0.000 | 0.803 |
| gradual_balanced | Ae. albopictus M | 21 | 0.000 | 0.000 | 0.844 |
| gradual_balanced | Cx. quinquefasciatus F | 95 | 0.566 | 0.232 | 0.891 |
| gradual_balanced | Cx. quinquefasciatus M | 10 | 0.016 | 0.000 | 0.903 |
| gradual_imbalanced | Ae. aegypti F | 1,480 | 0.463 | 0.647 | 0.816 |
| gradual_imbalanced | Ae. aegypti M | 4,756 | 0.622 | 0.824 | 0.783 |
| gradual_imbalanced | Ae. albopictus F | 18 | 0.000 | 0.000 | 0.261 |
| gradual_imbalanced | Ae. albopictus M | 777 | 0.022 | 0.013 | 0.147 |
| gradual_imbalanced | Cx. quinquefasciatus F | 1,635 | 0.939 | 0.917 | 0.840 |
| gradual_imbalanced | Cx. quinquefasciatus M | 1,366 | 0.666 | 0.719 | 0.921 |

## What the run shows

1. **Temperature change costs accuracy on every stream.** The frozen classifier loses between 0.069 and 0.250 against its own matched control.
2. **A frequency correction recovers part of the loss, and class-specific sensitivities do not reliably add to it.** One common factor raises balanced accuracy on three streams (+0.036, +0.096 and +0.083, intervals above 0). On gradual_balanced its gain of +0.027 has an interval that includes 0. Class-specific sensitivities add to the common factor on the two incremental streams (+0.007 and +0.036), add nothing on gradual_balanced and do worse on gradual_imbalanced (-0.015).
3. **The estimated state finds both documented changes and also flags others.** In incremental_abrupt_balanced the two largest moves, -0.40 and -0.38, sit at the two documented change points. Three more moves of +0.19 to +0.24 were flagged, and the rule allowed two.
4. **A learner that is given every label stays far ahead.** By 0.108 to 0.411.
5. **The controls behaved as expected.** The correction applied in the wrong direction lowers accuracy on all four streams. The classifier built on frequency ratios alone scores below the uncorrected classifier on all four. The 8-nearest-neighbour run agrees with the forest in direction on every comparison.

## What limits it

- **Classes are missing from some training windows.** In gradual_balanced the training part has no female *Aedes albopictus*, 21 male *Ae. albopictus* and 10 male *Culex quinquefasciatus*. These three classes have a recall of 0.016 or less with or without correction. In the two incremental streams male *Ae. albopictus* has 53 and 55 training readings and a recall of 0.000. A frequency correction cannot supply a class the classifier never learned. H2 and H4 are scored on all six classes, so this loss is inside them. H1 is scored on like-for-like classes.
- **H2 is a verdict on one decision rule.** The class-specific correction corrects a reading once per class and keeps the class whose own probability is highest. The audit found that a rule of this form failed badly in arm 2 (`../AUDIT.md`). Here the forest is trained on uncorrected readings, so that failure does not occur, but the rule still compares probabilities across differently corrected inputs.
- **The four streams are not four independent tests.** Two thirds of each incremental stream occurs in the other, and all of gradual_balanced lies inside gradual_imbalanced.
- **The intervals are too narrow.** Readings from one insect cannot be grouped.
- **Same recording campaign.** The confirmatory streams test other temperature patterns, not new insects.

## Exploratory, after the run

This check is not in the plan. It was made after the verdicts, to understand why the adaptive reference is so far ahead. It carries no test.

| Stream | Role | Largest share of one class in a test window | Previous-label baseline | Adaptive reference |
| --- | --- | --- | --- | --- |
| abrupt_balanced | development | 1.000 | 0.310 | 0.766 |
| incremental_balanced | development | 0.222 | 0.159 | 0.635 |
| incremental_abrupt_balanced | confirmatory | 1.000 | 0.465 | 0.790 |
| incremental_reoccurring_balanced | confirmatory | 1.000 | 0.413 | 0.767 |
| gradual_balanced | confirmatory | 1.000 | 0.286 | 0.736 |
| gradual_imbalanced | confirmatory | 0.553 | 0.238 | 0.628 |

The previous-label baseline predicts, for each reading, the label of the reading before it. All scores are balanced accuracy on unshared test readings; guessing gives 0.167.

- **The class mix drifts along the streams.** Three of the four confirmatory streams contain test windows of 1,000 readings that hold a single class.
- **Label order alone is worth a lot.** On incremental_abrupt_balanced the previous-label baseline scores 0.465, the same as the frozen classifier with the common correction.
- **The extra flags sit where one class surges.** In incremental_abrupt_balanced male *Ae. albopictus* has 76 to 286 readings in six tenths of the stream and 1,525 to 4,072 in the other four. The three extra flags, at readings 21500, 49500 and 75500, fall in three of those four tenths.
- **Reading.** The drift in these streams is partly a drift in class mix. A learner that sees labels can follow it. The label-free state cannot tell a temperature shift from an influx of a class it barely knows.
- **A pointer, not a finding.** incremental_balanced, the development stream on which the correction recovered most of the loss, is also the only stream whose class mix stays even: no class exceeds 22.2% of any test window.

## Not done yet

The exploratory analyses listed in the plan, including the comparison of the estimated state with the public temperature levels of the shared readings.
