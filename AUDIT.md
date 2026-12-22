# Audit (21 December 2026)

Made after both arms and the exploratory analyses. Two questions: did any test label or test reading leak into a score, and was each method sound? Code and output are in `audit/audit.ipynb`; tables are in `audit/tables/`.

The audit found no leakage into any test score. It found one defective procedure: the species-specific rule of arm 2. The planned verdict on H6 stands as recorded, but it says little about species-specific slopes.

## What was checked

| Arm | Check | Result |
| --- | --- | --- |
| 1 | Test readings that repeat a reading of the training window, in whole, in the 26 energy values or in the 7 peak values | 0 in all four confirmatory streams |
| 1 | Control readings that repeat a training reading | 0 in all four |
| 1 | Readings shared with a development stream, found again by exact comparison of all 33 values | Same rows as the script marked, in all four |
| 1 | Test labels permuted, pipeline run again | None of the 12 label-free outputs changed, in all four |
| 1 | One stream run again in full | Every output file identical |
| 1 | Scores recomputed with scikit-learn from the saved predictions | Equal, up to floating-point rounding |
| 1 | Order of events | Code frozen 02:42 UTC, run 03:14 to 03:25 UTC; script and plan unchanged since |
| 2 | Result reproduced from the committed script | Exact |
| 2 | Test readings whose frequency and temperature also occur in training | 0; no test label enters any fit |
| 2 | Control readings with an exact twin in the training part | 96.4%. See finding 3 |
| 2 | The species-specific rule | Defective. See finding 2 |
| Both | Repository | No data files, no keys, no private paths |

## Finding 1. No leakage into any test score

**Arm 1.** The label-permutation check is the direct one. The labels of all test readings were shuffled, which changed 78% to 83% of them, and the frozen pipeline was run again without the adaptive reference. The estimated states and every prediction of the forest and the nearest-neighbour classifier came out identical. So no test label reaches any of them. The adaptive reference uses labels by design, tested before trained.

**Arm 2.** The training side is below 25 °C and the test side at 25 °C and above, so no reading can sit on both. Slopes and classifiers are fitted on the training part only.

## Finding 2. The species-specific rule of arm 2 was defective

**What the plan specified.** Train a forest on readings corrected with their own species' slope. Correct a test reading once under each species' slope, and give it to the species whose own corrected value gets the highest probability.

**Why it fails.** The wingbeat frequency in WBFInsects takes 106 values and the temperature 154. After a species-specific correction, every training value occurs for one species only (100%, against 34.2% under the common slope and 0.4% with no correction). The corrected value therefore encodes the label, and the forest memorises it:

- Control readings corrected with their true species' slope score 0.906. That number uses the label and is not a result.
- Under the plan's rule, 2.17 of the 5 hypotheses per control reading claim the reading with a probability of 0.5 or more, and two or more do in 77% of control readings. The rule cannot choose between them. This is why it scored below the uncorrected classifier even on the control (0.478 against 0.521).

**The planned verdict stands.** H6 was "not supported" by the rule fixed in advance, and that is what is reported. But the outcome reflects the procedure, not the slopes.

**Exploratory re-analysis.** Same split, same slopes. Each species gets a smooth density of its corrected frequency, and a reading goes to the species with the highest density. This compares likelihoods, and a smooth density cannot memorise single values. Balanced accuracy with 95% bootstrap intervals:

| Correction | Classifier | Control | Test |
| --- | --- | --- | --- |
| None | Forest, as planned | 0.521 | 0.270 |
| None | Density | 0.517 (0.500 to 0.532) | 0.280 (0.276 to 0.285) |
| Common slope | Forest, as planned | 0.670 | 0.469 |
| Common slope | Density | 0.553 (0.536 to 0.571) | 0.466 (0.462 to 0.471) |
| Species slopes | Forest and the plan's rule | 0.478 | 0.443 |
| Species slopes | Density | 0.556 (0.539 to 0.574) | 0.666 (0.661 to 0.671) |

With the density classifier, species slopes beat the common slope on the test side by +0.2000 (+0.1925 to +0.2078).

**Checks on the re-analysis.** These use densities fitted on at most 4,000 training readings per species, which gives 0.669 for species slopes and 0.464 for the common slope.

- *Slopes given to the wrong species.* The five fitted slopes were handed to the species in all 120 possible orders. The true order ranks first. The other orders have a median of 0.402 and a worst of 0.128. The best of them, 0.664, swaps species 1 and 5, whose slopes are nearly equal (8.3 and 10.1 Hz per °C).
- *Temperatures shuffled among test readings.* Species slopes fall from 0.669 to 0.592, and the common slope from 0.464 to 0.446. So each reading's own temperature matters, and most of the gain comes from giving each species its own average shift.
- *Within narrow temperature bands.* Species slopes beat the common slope in every band of the test side:

| Temperature, °C | Part | Readings | None | Common slope | Species slopes |
| --- | --- | --- | --- | --- | --- |
| 17 to 21 | control | 5,471 | 0.330 | 0.443 | 0.536 |
| 21 to 23 | control | 5,336 | 0.597 | 0.590 | 0.590 |
| 23 to 25 | control | 4,403 | 0.447 | 0.532 | 0.573 |
| 25 to 27 | test | 8,427 | 0.367 | 0.520 | 0.570 |
| 27 to 29 | test | 24,442 | 0.280 | 0.489 | 0.674 |
| 29 to 31 | test | 12,297 | 0.237 | 0.443 | 0.657 |
| 31 to 34 | test | 5,534 | 0.238 | 0.396 | 0.619 |

**Status of this result.** It is exploratory. It was found after the planned result was known, on the same file, by changing the classifier. It needs a test on data that have not been looked at.

## Finding 3. The corrected controls of arm 2 were too high

96.4% of control readings have a training reading with the same frequency, temperature and species. With no correction this does no harm, because frequency alone cannot identify a reading. After a correction, the corrected value carries the frequency and temperature pair, and a forest can memorise it. The control of the common-slope forest, 0.670, is 0.553 with the density classifier.

- **Not affected:** H5. The cost is 0.251 with the forest and 0.236 (0.220 to 0.253) with the density classifier.
- **Not affected:** every test score. Test readings share no frequency and temperature pair with training.
- **Corrected:** the statement in `arm2/RESULTS.md` that the corrected test score stays far below the corrected control.

## Finding 4. The class-specific rule of arm 1 has the same form

Arm 1 also corrects a reading once per class and keeps the class whose own probability is highest. Its forest is trained on uncorrected readings, so the label is not encoded and the failure above does not occur. But comparing a classifier's probabilities across differently corrected inputs is still not a comparison of likelihoods. H2's verdict is a verdict on that rule. It was not re-analysed, because a different rule would be a new method chosen after the result.

## Limits that these data cannot remove

- No insect identifiers exist. A held-out reading can come from an insect that is also in the training data.
- All streams come from one recording campaign and share readings with each other.
- The class mix drifts along the INSECTS streams (see `arm1/RESULTS.md`).
- The state path behind H3 is estimated from all readings of a window, including those shared with a development stream. Their labels are not used.
- The settings of arm 1 were chosen after several looks at the two development streams. Results on those streams are not evidence.

## What is not done

- A confirmatory test of species-specific correction with a likelihood-based classifier, on data not yet looked at. The Hungarian recordings were tried for this later the same day, with a plan fixed before any audio was decoded. They decided nothing: too few individuals, too scattered, too narrow a temperature range (`hungarian/RESULTS.md`). The test needs another dataset.
- The write-up.
