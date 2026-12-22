# Analysis plan: temperature shift in insect wingbeat classification

Dec 21, 2026 · @Matt

Status: approved by the author on 21 December 2026 and committed to the project’s git repository before any classifier was trained. It is not filed with a registry. This plan fixes the hypotheses, data splits and decision rules for a secondary analysis of public insect-sensor data. Its layout follows the [secondary-data preregistration template](https://preregr.opens.science/articles/form_prereg2D_v1.html).

## Study information

**Working title.** Is temperature-driven drift in an insect wingbeat benchmark a removable physical effect? A secondary analysis of public insect-sensor data, with the plan fixed in advance.

**Authors.** Matthew, sole author. A mentor can be added later.

**Research questions**

1. How much accuracy does a classifier trained at one temperature lose when the temperature changes?
2. Can that loss be recovered without new labels, by estimating and undoing a class-specific shift in wingbeat frequency?
3. Do the estimated shifts locate the benchmark’s documented change points?
4. When a thermometer reading is available, does a species-specific temperature correction recover the loss?

**Hypotheses.** All are directional. H1 to H4 belong to arm 1, the INSECTS streams. H5 and H6 belong to arm 2, the temperature file.

- **H1, cost.** A frozen classifier scores lower balanced accuracy on readings taken after a temperature change than on held-out readings from its own training segment.
- **H2, recovery.** A class-specific frequency correction raises the frozen classifier’s balanced accuracy on later readings above both no correction and a single common correction.
- **H3, tracking.** Jumps in the estimated shift coincide with the documented change points.
- **H4, labels not needed.** The corrected frozen classifier comes within 5 percentage points of an adaptive learner that is given every label.
- **H5, cost with a thermometer.** In the temperature file, a classifier trained below 25 °C scores lower balanced accuracy at 25 °C and above than on held-out readings from below 25 °C.
- **H6, recovery with a thermometer.** Correcting each reading to 25 °C with a species-specific slope raises that classifier’s balanced accuracy above both no correction and a single common slope.

**Rationale.** Insect wingbeat frequency rises with air temperature, and the rise differs by species ([Saha 2024](https://doi.org/10.3390/insects15050342), [Augustin 2026](https://doi.org/10.1371/journal.pone.0343060)). The benchmark’s authors varied temperature from 20 to 40 °C and found per-temperature classifiers beat a single one, 90% against 84% ([Souza 2020](https://doi.org/10.1007/s10618-020-00698-5)). Work that uses the benchmark treats temperature as a hidden cause of drift. This study tests whether using the known cause removes the drift.

## Data

Three public sources are used. The INSECTS streams carry arm 1 and the WBFInsects file carries arm 2. The rest is exploratory.

**INSECTS streams.** Optical-sensor readings of mosquitoes crossing a light beam, collected over about three months in chambers held between 20 and 40 °C ([Souza 2020](https://arxiv.org/abs/2005.00113)). Each reading has 33 numeric features and a class label. Readings are ordered by temperature to create drift, and the temperature itself is withheld. The streams sit in the [USP Data Stream Repository](https://sites.google.com/view/uspdsrepository) under CC BY 4.0; the copies used are the files the [River library](https://riverml.xyz/dev/api/datasets/Insects/) downloads.

| Stream | Readings | Documented change points | Role | Opened so far |
| --- | --- | --- | --- | --- |
| abrupt\_balanced | 52,848 | 14352; 19500; 33240; 38682; 39510 | Development | Features and labels |
| incremental\_balanced | 57,018 | Throughout | Development | Features and labels |
| abrupt\_imbalanced | 355,275 | 83859; 128651; 182320; 242883; 268380 | Set aside, not used | Labels counted; row fingerprints |
| incremental\_abrupt\_balanced | 79,986 | 26568; 53364 | Confirmatory | Row fingerprints only |
| incremental\_reoccurring\_balanced | 79,986 | 26568; 53364 | Confirmatory | Row fingerprints only |
| gradual\_balanced | 24,150 | 14028 | Confirmatory | Row fingerprints only |
| gradual\_imbalanced | 143,323 | 58159 | Confirmatory | Row fingerprints only |

**mosquiTUNER, Hungarian recordings.** 3,997 one-second microphone clips from 438 mosquitoes, each with an air temperature between 20.5 and 31.5 °C ([Zenodo record](https://doi.org/10.5281/zenodo.24118590), CC BY 4.0). Used only for exploratory checks.

**Supplement files with temperature.** Three files that three of the benchmark’s four authors released with an earlier paper ([dos Reis 2018](https://doi.org/10.1145/3167132.3167189) (not read in full); [files on GitHub](https://github.com/denismr/Unsupervised-Context-Switch-For-Classification-Tasks/tree/master/data)). WBFInsects has 101,400 readings of five unnamed species, each with a wingbeat frequency and an air temperature between 17.8 and 33.1 °C. It carries arm 2. AedesSex and AedesQuinx have 24,000 readings each, with a wingbeat frequency, 25 energy values and a temperature range in six levels. They are used only for exploratory checks. The repository states no licence and asks that the paper be cited.

**Access dates.** Every file was first downloaded on 21 December 2026.

**What had been seen when this plan was fixed**

- mosquiTUNER: the metadata table only, no audio.
- abrupt\_balanced and incremental\_balanced: feature ranges, class counts, the first peak’s median per class in each documented segment, class shares along the stream, and one figure of those medians.
- The same two streams, without labels: the order of the six peak columns, column 7 against the spread of the peaks, the frequency grid behind the peak positions, and the largest energy column against the fundamental.
- The same two streams: how often a label repeats the one before it.
- abrupt\_imbalanced: class-label counts, and one fingerprint per reading to count readings shared with other streams. Its features were not studied.
- The four confirmatory streams: one fingerprint per reading, computed from its feature values, to count readings shared with other streams. No feature value was examined and the label column was not read.
- A mirrored copy of abrupt\_balanced: its header lines only.
- Supplement files: column names, readings per species or class and per temperature level, and the temperature span of each species in WBFInsects.
- WBFInsects: the species mix below and above 25 °C, each species’ temperature span below 25 °C, the number of distinct frequency values, repeated rows and the file order.
- Overlap: how many readings of abrupt\_balanced and incremental\_balanced also occur in AedesSex or AedesQuinx, per class. The temperature levels of the matched readings were not read.
- No classifier had been trained and no accuracy computed on any stream or file.
- Known from the benchmark paper: adaptive learners score roughly 70 to 80% on these streams.

**Previous work by the author with these data.** None.

## Variables

**Outcome.** The class label, with six classes. The files use numeric codes; matching their counts in abrupt\_imbalanced to [published per-class counts](https://www.iieta.org/journals/isi/paper/10.18280/isi.280117) gives a one-to-one mapping. Two later checks agree with it. The header of [a mirrored copy](https://github.com/skiran13/online_learning_insect_stream) of abrupt\_balanced lists the classes in the same order. And the 4,598 readings of abrupt\_balanced and 4,802 of incremental\_balanced that also occur in the supplement files carry the same label there in every case, for the three classes those files cover.

| Code | Class |
| --- | --- |
| 2 | *Aedes aegypti*, female |
| 3 | *Aedes aegypti*, male |
| 4 | *Aedes albopictus*, female |
| 5 | *Aedes albopictus*, male |
| 11 | *Culex quinquefasciatus*, female |
| 12 | *Culex quinquefasciatus*, male |

**Predictors.** 33 features per reading, unnamed in the files. The benchmark paper says only that they relate to the “energy sum of frequency peaks and harmonics positions”. The definitions below come from the “lab standard” method of a 2026 Python package, [insect-audio-features](https://pypi.org/project/insect-audio-features/), which names its outputs as the authors’ supplement files do. Each was checked against the two opened streams.

| Columns | Content | Check against the data |
| --- | --- | --- |
| 1 to 6 | Frequencies in hertz of the six highest peaks of the averaged spectrum, ordered by peak height | Ascending in frequency in about 7% of readings. Positions cluster on a 43.07 Hz grid, the spacing of a 1,024-point transform at 44,100 Hz |
| 7 | Standard deviation of columns 1 to 6 | Within 0.1% of the sample standard deviation in every reading |
| 8 to 33 | For each of 26 candidate fundamentals from 86 to 1,163 Hz in steps of 43.07 Hz, the summed spectrum at that frequency and at two, three and four times it | The largest column lies within one step of the fundamental in 98% of readings with a clean harmonic pattern |

The window shape, the overlap between windows and the peak interpolation cannot be checked from the features.

**Derived variables.** Wingbeat frequency, estimated from the peak columns and the energy profile together, because column 1 is the lowest peak in only about one reading in eight; position in the stream; documented segment.

**Hidden variable.** Temperature is not released with the streams, and no confirmatory analysis conditions on it. A six-level temperature range is public for the readings shared with AedesSex and AedesQuinx: 8.7% of abrupt\_balanced and 8.4% of incremental\_balanced, all in three of the six classes.

**Unit of analysis.** One reading, which is one insect passing the sensor. No insect identifiers exist. The benchmark’s authors shuffled readings within windows, so order inside a window carries no information.

**Inclusion, missing data, outliers.** Every reading is kept, including those without a clean harmonic pattern. A reading with a missing or non-finite feature is dropped and counted in the report. There are no sampling weights.

**Arm 2 variables.** The outcome is the species, one of five unnamed labels. The only predictor is the wingbeat frequency, which takes 106 distinct values in the file. Air temperature per reading is used to correct the frequency and for nothing else. Every reading is kept.

## Design

Arm 1 is built on the development streams, frozen, and then run once on the confirmatory streams. Arm 2 has no development phase: every setting is fixed in this document.

1. **Develop.** Every method choice, including the wingbeat-frequency estimator and all tuning values, is made on the two development streams, abrupt\_balanced and incremental\_balanced.
2. **Calibrate.** Each class’s sensitivity, meaning how far its wingbeat frequency moves per unit of temperature state, is estimated once, with labels, from abrupt\_balanced.
3. **Freeze.** The code is tagged and its commit hash is added to this plan before any confirmatory stream is analysed.
4. **Confirm.** In each confirmatory stream the first 10% of readings form the training window. A random 70% of it, stratified by class, trains the classifier; the other 30% is the matched control. All later readings are the test set, and their labels are used only for scoring. Primary scores count only readings that occur in neither development stream.

**Known limit of the split.** The confirmatory streams come from the same recording campaign and the same pool of readings as the development streams. They test whether a frozen method works on other temperature patterns, not on new insects.

## Leakage safeguards

A fingerprint of each reading’s 33 feature values was used to count readings that occur in more than one place. The counts set the rules below.

| Confirmatory stream | Readings also in a development stream | Test readings left for primary scoring |
| --- | --- | --- |
| incremental\_abrupt\_balanced | 28.8% | 50,555 of 71,988 |
| incremental\_reoccurring\_balanced | 31.0% | 48,794 of 71,988 |
| gradual\_balanced | 24.6% | 15,788 of 21,735 |
| gradual\_imbalanced | 14.7% | 108,088 of 128,991 |

- **Shared readings are not scored.** A test or control reading that also occurs in abrupt\_balanced or incremental\_balanced is left out of the primary scores. Scores on all readings are reported beside them.
- **abrupt\_imbalanced is set aside.** It holds between 67% and 99% of the readings of each confirmatory stream, so it takes no part in development.
- **Training and test do not share readings.** In all seven streams, no reading after the first 10% also occurs in the first 10%.
- **Only training data are fitted.** The classifier, the scaling for the nearest-neighbour run and the class shapes come from the training window alone. Sensitivities and thresholds come from the development streams alone. Test labels are used only for scoring.
- **Classifier inputs are the features alone.** Stream position, window number, the estimated temperature state and, in arm 2, the temperature are never inputs.
- **Arm 2 slopes come from the training side.** Every slope is fitted below 25 °C and then applied above it.
- **Arm 2 guards against species mix.** Species 5 makes up 72.7% of readings below 25 °C and 45.1% above, so the classifier uses balanced class weights and scores are balanced accuracy.

**What these rules cannot fix.** No insect identifiers exist, so a held-out reading can come from an insect that is also in the training data. That makes the matched controls optimistic and the intervals too narrow. The confirmatory streams also share readings with each other: two thirds of each incremental stream occurs in the other, and all of gradual\_balanced lies inside gradual\_imbalanced. Agreement across streams is therefore not independent evidence.

## Analysis plan

**Classifier.** A random forest with 500 trees, scikit-learn defaults and a fixed seed, trained once per stream and never updated. A secondary run uses 8-nearest-neighbour on standardised features, the k used in [Chen 2014](https://doi.org/10.1007/s10905-014-9454-4).

**Shift estimation.** Test readings are taken in consecutive windows of 1,000. Each window gets one temperature-state value, and class c’s log-frequency shift is its calibrated sensitivity times that value. The class mix in the window is left free. Both are fitted by maximum likelihood to the window’s wingbeat frequencies, using class shapes from the training window and no labels.

**Corrections compared**

- **None.** The frozen classifier as trained.
- **Common.** One frequency factor per window, applied to every reading.
- **Class-specific.** Each class hypothesis gets its own factor, and the reading goes to the most probable class.
- **Frequency-free.** The classifier retrained on features that do not depend on absolute frequency: ratios between the peak positions. The energy columns are left out because each belongs to a fixed frequency.

A correction divides columns 1 to 7 by the estimated factor. It also resamples the energy profile in columns 8 to 33 along its frequency axis by the same factor, with linear interpolation, because each energy column belongs to a fixed frequency. A position outside the profile takes the nearest end value.

**Reference.** Adaptive Random Forest with the River library’s default settings, tested and then trained on every reading with its label.

**Metric and uncertainty.** Balanced accuracy over the test readings that occur in neither development stream. Intervals are 95% percentile intervals from a block bootstrap with blocks of 1,000 consecutive readings and 2,000 resamples.

**Change detection.** A change is flagged when the temperature-state value moves between adjacent windows by more than a threshold fixed on the development streams.

**Negative controls.** A correction applied in the wrong direction should lower accuracy. Shuffling the order of windows should remove any match with the documented change points.

**Arm 2: correction with a thermometer.** Every setting is fixed here, and nothing is tuned on the file.

- **Data and split.** WBFInsects. Readings below 25 °C are the training side and readings at 25 °C and above are the test side, 50,700 each. This is the file’s own split into two contexts. A random 30% of the training side, stratified by species, is held out as the matched control.
- **Classifier.** A random forest with 500 trees, balanced class weights and a fixed seed. Its only input is the wingbeat frequency.
- **No correction.** The frequency as recorded.
- **General correction.** The single equation of [Saha 2024](https://doi.org/10.3390/insects15050342), whose slope depends on the frequency itself, moves each reading to 25 °C. Nothing is fitted.
- **Common correction.** One slope for all species, fitted by least squares with a separate intercept for each species. Each reading’s frequency is reduced by the slope times its temperature above 25 °C.
- **Species-specific correction.** One least-squares slope per species. A training reading is corrected with its own species’ slope. A test reading is corrected once under each species’ slope, and goes to the species whose own corrected value gets the highest probability.
- **Uncertainty.** 95% percentile intervals from 2,000 bootstrap resamples of the test readings.

**Deviations.** Any change made after the plan is committed is logged with its date and reason.

## Decision rules

Each hypothesis has one quantity and one rule, fixed here.

| Hypothesis | Quantity | Supported if |
| --- | --- | --- |
| H1, cost | Matched-control accuracy minus uncorrected test accuracy | The difference is at least 0.05 and its 95% interval lies above 0 |
| H2, recovery | Class-specific minus none, and class-specific minus common | Both 95% intervals lie above 0 |
| H3, tracking | Flagged changes in incremental\_abrupt\_balanced | Both documented change points are matched within 1,000 readings, with at most two other flags |
| H4, labels not needed | Adaptive reference minus class-specific | The upper end of the 95% interval is below 0.05 |

H1, H2 and H4 are judged on each confirmatory stream and count as supported overall when the rule holds on at least three of the four. H3 is judged on the one stream named.

Arm 2 has one test set, so each of its rules is judged once.

| Hypothesis | Quantity | Supported if |
| --- | --- | --- |
| H5, cost with a thermometer | Matched-control accuracy minus uncorrected test accuracy | The difference is at least 0.05 and its 95% interval lies above 0 |
| H6, recovery with a thermometer | Species-specific minus none, and species-specific minus common | The first difference is at least 0.05, and both 95% intervals lie above 0 |

The general correction is reported beside these and carries no rule.

**Smallest effect of interest.** 5 percentage points of balanced accuracy. This is the author’s choice of the smallest gap worth acting on in a deployed sensor.

**Multiple comparisons.** No correction is applied. Every stream and every comparison is reported, whatever the outcome.

**Precision.** The smallest confirmatory stream leaves roughly twenty test blocks for the bootstrap, so its intervals will be wide. Leaving out shared readings thins male *Aedes albopictus* most: 2,021 to 2,640 of its readings per balanced stream are unshared, out of 4,025 or 13,331. In arm 2 the intervals are too narrow, because readings from one insect cannot be grouped. The 0.05 thresholds guard against reading too much into them.

**If a model fails.** If the shift estimate does not converge in a window, that window is scored with the uncorrected classifier and counted in the report.

## Exploratory analyses and limits

The analyses below carry no hypothesis test and are labelled exploratory in any report.

- **Hungarian recordings.** Refit temperature slopes per species. Test the two species-and-sex groups that have at least five individuals both at 23 °C or below and at 26 °C or above, splitting by individual.
- **Cross-source frequencies.** Compare wingbeat frequency for species recorded at different temperatures in different collections.
- **Simulated field swings.** Rescale a single-temperature dataset by published slopes to estimate losses at larger temperature changes.
- **General correction.** Apply the single equation of [Saha 2024](https://doi.org/10.3390/insects15050342) wherever a temperature is available.
- **Public temperature levels.** For readings shared with AedesSex and AedesQuinx, compare the estimated temperature state with the public six-level range. This runs on the development streams first, and on the confirmatory streams only after the confirmatory run.

**Limits**

- Temperature is withheld in INSECTS, so remedies that need a thermometer reading cannot be tested there. Arm 2 tests them in WBFInsects, but with wingbeat frequency alone and unnamed species.
- In WBFInsects the wingbeat frequency takes only 106 distinct values, and the slopes are carried from below 25 °C to above it.
- The features are derived values, not raw signals. Their definitions rest on a later port of the extraction code and a match against the data, not on the benchmark paper.
- The public temperature levels cover three of the six classes and between 11% and 23% of each. The files do not say what the six levels mean in degrees.
- Leaving out shared readings does not leave out shared insects, which cannot be identified.
- The Hungarian check is underpowered: 438 mosquitoes, most within a band of about 4 °C, with temperature tied to recording date.

## Open items

- [ ] Add full name and affiliation.
- [ ] Push the plan commit to a public GitHub repository, so its date can be checked. Arm 2 and the confirmatory run of arm 1 wait for this.
- [ ] Ask the benchmark’s authors three things: whether the feature recipe under Variables is right, what the six temperature levels mean in degrees, and which species the five labels in WBFInsects are.
- [ ] Decide whether to also ask them for the per-reading temperatures. If obtained, thermometer-based corrections are added to arm 1 as a logged change before the confirmatory run.
- [x] Confirm the choices made here: 5 percentage points as the smallest effect of interest, the first 10% of each stream as the training window, resampling of the energy profile, the second arm and the exploratory analyses.
- [ ] If entering an ISEF-affiliated science fair, check its rule that forms come before the first experiment.
- [ ] Freeze the code and record its commit hash here before analysing any confirmatory stream.

## Sources

- Souza, dos Reis, Maletzke and Batista (2020), [Challenges in benchmarking stream learning algorithms with real-world data](https://arxiv.org/abs/2005.00113): the INSECTS streams, their change points and the 20 to 40 °C range.
- [USP Data Stream Repository](https://sites.google.com/view/uspdsrepository): hosting and licence.
- [River library, Insects dataset](https://riverml.xyz/dev/api/datasets/Insects/): the file copies used.
- dos Reis, Maletzke and Batista (2018), [Unsupervised context switch for classification tasks on data streams with recurrent concepts](https://doi.org/10.1145/3167132.3167189) (not read in full), and its [data files](https://github.com/denismr/Unsupervised-Context-Switch-For-Classification-Tasks/tree/master/data): WBFInsects, AedesSex and AedesQuinx.
- dos Reis, Maletzke, Silva and Batista (2018), [Classifying and counting with recurrent contexts](https://doi.org/10.1145/3219819.3220059) (not read in full): the six temperature ranges used as contexts.
- Velasquez (2026), [insect-audio-features 0.1.7](https://pypi.org/project/insect-audio-features/): the feature recipe.
- [mosquiTUNER on Zenodo](https://doi.org/10.5281/zenodo.24118590): the Hungarian recordings and their metadata.
- Saha, Genoud, Park and Thomas (2024), [Temperature dependency of insect’s wingbeat frequencies](https://doi.org/10.3390/insects15050342).
- Augustin and colleagues (2026), [Proximate determinants of the frequency of mosquito sounds](https://doi.org/10.1371/journal.pone.0343060).
- Chen, Why, Batista, Mafra-Neto and Keogh (2014), [Flying insect classification with inexpensive sensors](https://doi.org/10.1007/s10905-014-9454-4).
- Van den Akker and colleagues (2021), [Preregistration of secondary data analysis: a template and tutorial](https://doi.org/10.15626/mp.2020.2625).
