# Changes to the analysis plan

The plan was fixed in commit `d7d63b5` on 21 December 2026, before any classifier was trained. Every later change is listed here with its date and reason. Development results that led to a change are in `dev/`.

## 21 December 2026

### Shift estimation no longer leaves the class mix free (arm 1, in development)

- **Plan:** each window's temperature state is fitted by maximum likelihood to the window's wingbeat frequencies, with the class mix left free.
- **Change:** each reading gets class weights from a second classifier that sees only temperature-independent features (each peak as a multiple of the wingbeat frequency, the peak spread relative to it, and two energy ratios). The state is then fitted with those weights fixed. Still no labels from the window.
- **Reason:** on the development stream abrupt_balanced the free-mix version was not identifiable. It returned a state of about -0.24 in the training segment itself, where the true state is 0, and lowered balanced accuracy on later readings from 0.567 to 0.301. A set of male readings shifted down looks the same as a set of female readings when only frequency is used.
- **Status:** superseded later the same day by the final form below.

### Not changed, but noted

- The first 10% of abrupt_balanced holds only 262 male *Aedes albopictus* readings out of 5,284, and the frozen classifier's recall for that class is 0.064. Whether to give the classifier balanced class weights in arm 1 is open.

## 21 December 2026, before the code was frozen

Everything below was decided on the two development streams. No confirmatory stream had been analysed. The evidence is in `dev/STAGE2.md`.

### Shift estimation, final form (arm 1)

- **Plan:** one temperature-state value per window of 1,000, fitted by maximum likelihood, class mix left free.
- **Final:** two passes, both without labels.
  1. Class weights come from the forest on temperature-independent features, as in the entry above.
  2. Every reading is corrected with the pass-1 state, class weights are taken from the frozen classifier, and the state is fitted again.
- **Also new:** the states of all windows are fitted together, with a penalty of 400 on the total change between adjacent windows. Windows inside the training window are held at 0.
- **Reason:** the second pass raised balanced accuracy on abrupt_balanced from 0.601 to 0.604 and on incremental_balanced from 0.496 to 0.498. Two further rounds added 0.003 and nothing, so one round is used. The penalty left accuracy unchanged (0.601 to 0.603 and 0.505 to 0.511 for penalties from 0 to 800) and removed small back-and-forth moves that would count as change flags. A penalty of 1,600 lowered accuracy to 0.577 and 0.492.

### Change flags measured across a window (arm 1, H3)

- **Plan:** a change is flagged when the state moves between adjacent windows by more than a threshold fixed on the development streams.
- **Final:** the move is measured across one window, as the state of the next window minus the state of the one before. Flags on neighbouring windows in the same direction count as one change, placed where the move is largest. The threshold is 0.10.
- **Reason:** a change that falls inside a window splits its jump across two boundaries. The documented change at reading 19500 of abrupt_balanced showed as +0.084 and +0.064 between adjacent windows and as +0.148 across the window.
- **How it did in development:** three of the five documented changes of abrupt_balanced flagged and nothing else; one false flag in incremental_balanced. The label-free state is noisy enough that no threshold separates real changes from noise cleanly.

### The control and the test set are compared on the same classes (arm 1, H1)

- **Plan:** H1 is matched-control accuracy minus uncorrected test accuracy, both on readings that occur in neither development stream.
- **Final:** both sides are averaged over the same classes: those with at least 30 scored readings in the control and in the test set. Classes left out are listed in each stream's summary file.
- **Reason:** leaving out shared readings can empty a class in the control. In abrupt_balanced every male *Aedes albopictus* reading of the training window also occurs in incremental_balanced. The unshared control averaged five classes and the test set six, which put the cost at 0.248. On the same five classes it is 0.150; on all readings and six classes it is 0.132.
- **Scope:** H2 and H4 compare methods on one and the same test set and are not affected.

### Kept as planned

- The forests keep scikit-learn's default class weights. Balanced weights moved balanced accuracy on later readings by between -0.011 and +0.006.

Choices the plan left open, such as how ties are broken and how the control is resampled, are listed in `arm1/NOTES.md`.

## 21 December 2026, after both arms, the exploratory analyses and the audit

### Hungarian recordings: a planned test replaces the exploratory item

- **Plan:** an exploratory check. "Refit temperature slopes per species. Test the two species-and-sex groups that have at least five individuals both at 23 °C or below and at 26 °C or above, splitting by individual."
- **Change:** a test whose questions and rules are fixed in advance, in `hungarian/PLAN.md`.
  - Three questions: does a correction help (F1), do species-specific slopes classify better than a common slope (F2), do the groups' slopes differ (F3).
  - Six groups split at 25 °C, instead of two groups split at 23 and 26 °C.
  - A second design over all temperatures and seven groups.
  - Whole recording dates are held out, and every interval resamples recording dates.
  - A descriptive table of the benchmark's three species in the archive's other sources replaces the plan's "cross-source comparison".
- **Reason:** the audit found the species-specific rule of arm 2 defective and left the gain of 0.20 under the density rule exploratory. The Hungarian recordings are the only temperature-labelled data in this project that no analysis has touched. The metadata show that individuals recorded on one date share a session, so dates are kept together; and that a split at 25 °C keeps six groups where the planned one keeps two.
- **When:** fixed before any audio was decoded; the commit that adds `hungarian/PLAN.md` is the record. Run once.
- **Status of the result:** outside the confirmatory plan of commit `d7d63b5`. H1 to H6 stand as recorded.
- **Stated before the run:** on made-up data with the real temperatures and dates, F2 came out "supported" in at most 8% of datasets even when slopes truly differed, so F2 will most likely be inconclusive. F3 was supported in 77% to 83% of datasets when slopes differed widely, and in 1% to 3% when they did not.

### Hungarian recordings: what was added after the run

The run itself followed `hungarian/PLAN.md` without change. Four descriptive tables were added afterwards and are marked as such in `hungarian/RESULTS.md`:

- The scatter of individuals around their group's line, and what F3 could detect with that scatter. **Reason:** the design check had assumed a scatter of 5%. The recordings show 10.5% to 16.9%, so the detection rates stated in the plan for F3 were too high, and "not supported" needed that correction to be read properly.
- Recall per group and the table of confusions in test B.
- Median frequency by microphone, because the file headers give a sample rate that the metadata table does not.

One thing differs from the plan's last paragraph. The sample from the other sources was read from two further byte ranges of the archive, fetched from Zenodo into the partial copy, and not from the full download, which was still running. Each file's CRC-32 was checked on reading, as for the Hungarian clips.

### How this repository was assembled; commit hashes differ from those cited in the documents

This repository was assembled on 21 December 2026 from an earlier private repository, in which the work was done. In every commit:

- the author and committer fields were set to the repository owner's GitHub identity;
- in the notebooks, an export notice and tool-specific cell tags were removed, and the folders of the machine that ran the code were replaced by placeholders (`<repo>`, `<workdir>`, `<plugin>`);
- nothing else changed. Plans, scripts, write-ups, tables, figures and run records are identical byte for byte, and every commit keeps its message and its dates.

A commit's hash covers its author fields and its files, so the hashes differ from those cited in the documents, which were written before this. The table gives the present hash of each commit.

All commits were pushed to this repository together, later than the dates they carry. The dates are those recorded when each commit was made. GitHub's log of when each step was first pushed belongs to the earlier repository, which is kept privately.

| Committed (Pacific time) | Hash cited in the documents | Present hash | Commit |
| --- | --- | --- | --- |
| 17:57 | `d7d63b5` | `16ea6be` | Fix the analysis plan before any classifier is trained |
| 18:04 | `8650c20` | `81b0fe4` | Development stage 1: leakage audit, baseline, calibration, first label-free estimators |
| 18:12 | `6b684b7` | `bbb3e40` | Arm 2: analysis script and open choices, before the real file is run |
| 18:14 | `a3e68e3` | `33b4c34` | Arm 2 result: cost supported (H5), species-specific recovery not supported (H6) |
| 18:42 | `8e9b016` | `5a0bc88` | Arm 1: pipeline script, development stage 2 and logged changes, before any confirmatory … |
| 18:42 | `740c59b` | `87766ad` | Record the frozen commit of the arm 1 pipeline |
| 18:43 | `525985f` | `74ecead` | FROZEN.md: the commit hash is the reference (no tag on GitHub) |
| 18:44 | `8f916b8` | `39c106c` | Notes: state the gain of one refinement round exactly |
| 19:29 | `41638f1` | `e14458f` | Arm 1 result: H1 supported; H2, H3 and H4 not supported (one run at frozen commit 8e9b016) |
| 19:52 | `f13d1a0` | `46bbfed` | Exploratory analyses from the plan, and two figures |
| 20:12 | `cd41822` | `7ba9ce6` | Audit: no leakage into test scores; arm 2's species-specific rule found defective; … |
| 21:17 | `a66dc2d` | `fc08a7f` | Hungarian recordings: plan, frequency estimator, extraction and test scripts, fixed before … |
| 21:51 | `b8bacae` | `19bd2e8` | Hungarian recordings, result: F1 and F2 inconclusive in both designs, F3 not supported (one … |
| 22:21 | `a5ffab5` | `341a53b` | Second audit: the Hungarian test in full, the matched control of arm 1, the frozen code. No … |
| 22:31 | `0924f79` | `ad64b48` | Figure 2 redrawn: flag key and track names moved out of the plot area so that no dashed line … |

## 21 December 2026

### Correction: how the temperature of the Hungarian recordings was measured

`hungarian/PLAN.md` describes the temperature of the Hungarian recordings as an outdoor air temperature, "the air temperature on the recording day". That description was written from the metadata table alone and is wrong. According to the paper that describes the recordings ([Augustin et al. 2026](https://doi.org/10.1371/journal.pone.0343060)), the temperature was logged inside the recording box during each recording. The room was not climate-controlled, and a heater kept the box at 20 °C or above.

The plan is left as it was committed. No result depends on the wording: every analysis used the temperature column of the metadata table, and the temperature still varies with the season and so with the recording date.

## 22 December 2026

### Correction: the five labels of WBFInsects are classes, not species

`ANALYSIS_PLAN.md` and the write-ups of arm 2 call the five labels of WBFInsects species and speak of species-specific slopes. The wording came from the file, whose label column is named `species`. When the plan was written, the paper that describes the file had not been read in full, and the plan marks it so. It has now been read in full ([dos Reis, Maletzke and Batista 2018](https://doi.org/10.1145/3167132.3167189)).

- **What the paper says.** The file was collected in the laboratory with an optical sensor. It holds three species: *Aedes aegypti*, *Aedes albopictus* and *Culex quinquefasciatus*. The two *Aedes* species are divided by sex, which gives five classes. The paper does not say which label is which class, and neither does the file.
- **Check against the file.** The number of readings per label on each side of 25 °C equals Table 1 of the paper, for all ten counts (`corrections/wbfinsects_counts_against_paper.csv`).
- **What changes.** Wording only. A slope per label is a slope per class, so "species-specific" in the plan, in `arm2/`, in `AUDIT.md` and in `exploratory/` is to be read as "class-specific". Those files are left as they were committed. `README.md` now says class. In figure 1, the fifth correction of panel a is labelled "class slopes"; 1,953 of 3,913,950 pixels changed, all within one box of 143 by 38 pixels at that label.
- **What does not change.** No analysis, number or verdict. Every analysis used the label column as it stands in the file.
- **What it means for the open question.** The fitted slopes of the five labels run from 8.3 to 31.2 Hz per °C. The labels are species and sexes, and it is not known which is which, so that spread cannot be assigned to species or to sex.
- **The plan's question to the authors.** The plan lists a question for the benchmark's authors: which species the five labels are. The paper says which classes the file holds. Which label is which class stays open.

**Descriptive numbers added with this correction.** They were computed after every planned result was known, on the training readings of arm 2, with the split and the slope fits of `arm2/run_arm2.py` (`corrections/wbfinsects_labels.csv`). The percentage is the slope divided by the fitted frequency at 25 °C, as in `hungarian/run_test.py`. The last column is the slope that the general equation of Saha et al. (2024) gives at that frequency.

| Label | Training readings | Fitted frequency at 25 °C (Hz) | Slope (Hz per °C) | Slope (% per °C) | General equation (Hz per °C) |
| --- | --- | --- | --- | --- | --- |
| 1 | 1,448 | 504 | 8.3 | 1.7 | 9.6 |
| 2 | 3,008 | 761 | 31.2 | 4.1 | 7.4 |
| 3 | 4,845 | 515 | 22.8 | 4.4 | 9.6 |
| 4 | 393 | 749 | 29.3 | 3.9 | 7.6 |
| 5 | 25,796 | 575 | 10.1 | 1.8 | 9.5 |

**What the paper reports for this file.** Random forests were trained on 100 readings from each side of 25 °C, in ten repetitions. Always using the model of the right side gave 77.8% accuracy, one model trained on both sides 66.0%, and the paper's label-free choice between the two models 75.7%. These are plain accuracies in a file where one label holds 59% of the readings, so they cannot be set beside the balanced accuracies of arm 2. The paper does not train on one side of 25 °C and test on the other, and it tests no correction of the frequency. Its authors note that their statistic is sensitive to changes in the class proportions, which is the confound that the exploratory analysis of arm 1 met.

The code and its output are in `corrections/wbfinsects_classes.ipynb`. Its two cells ran shortly before midnight on 21 December, Pacific time, and were committed on 22 December.

### Checks against four source papers, read in full

Four papers behind the data and the general equation were read in full on 22 December 2026, and numbers printed in them were set beside the code and the result files here. No planned analysis was run again, and no analysis, number or verdict changes. The code and its output are in `corrections/checks_against_papers.ipynb`, with six tables beside it (`corrections/papers_*.csv`).

**The general equation ([Saha et al. 2024](https://doi.org/10.3390/insects15050342)).** `arm2/run_arm2.py` and `hungarian/run_test.py` use the coefficients printed with the paper's Equation 3. They move frequencies to 25 °C; the paper uses 20 °C. Two things in the paper limit how the "general" correction should be read.

- The equation was fitted to the slopes of five clusters of insects whose mean frequencies run from 50.5 to 525.6 Hz. The slope it gives is largest at 516 Hz (9.6 Hz per °C) and falls above that, to 7.6 Hz per °C at 750 Hz. Labels 2 and 4 of WBFInsects sit at 761 and 749 Hz, so for them the equation is used well above the frequencies it was fitted on. Label 5 (575 Hz) and two groups of the Hungarian test (584 and 675 Hz) are above the highest cluster mean as well.
- The paper's Table 2 lists model slopes that are 6.6% to 10.7% lower than the printed equation gives at the same frequencies (8.51 against 9.11 Hz per °C at 400 Hz). The printed equation matches the cluster slopes of the paper's Table 1 to within 0.3 Hz per °C. This study used the printed equation throughout.

**The Hungarian recordings ([Augustin et al. 2026](https://doi.org/10.1371/journal.pone.0343060)).**

- The paper counts 475 mosquitoes and 4,261 sounds of 15 species. The Hungarian source of the archive holds 4,405 clips and 474 individuals of the same 15 species. For 12 species the two agree exactly. The archive has 145 more clips of *Aedes albopictus* and 5 more of *Ochlerotatus annulipes*: these are its 150 clips with no individual and no temperature, and none of them is in the test. It has 6 fewer clips and one individual fewer of *Culex pipiens*.
- The frequencies estimated here agree with the paper's own. The seven groups of the test have a fitted frequency at 25 °C of 336 to 675 Hz, and the paper's Table 3 gives means of 324 to 687 Hz for them. No group differs by more than 12.6 Hz or by more than 3.7%.
- The paper's Table 5 gives slopes of 4 to 12 Hz per °C for those seven groups. Each lies inside the interval found here, where the slopes ran from 0.1 to 14.9 Hz per °C.
- The paper finds that species differ in their response to temperature. Its test is a mixed model on single sounds, fitted for each sex, with a random slope per species (likelihood-ratio test, P < 0.001 for females and P = 0.008 for males). The model has random effects for individual, origin and species and no term for the recording date. F3 here tested seven groups with one frequency per mosquito and treated each recording date as a cluster.

**The INSECTS streams ([Souza et al. 2020](https://arxiv.org/abs/2005.00113), version 2).**

- Seven stream files were checked: the six used here and `abrupt_imbalanced`. Each has the number of rows given in the paper's Table 2.
- The paper's No-Change baseline predicts the label of the reading before. In six of the seven files, the share of readings whose label repeats the one before equals that baseline's accuracy in the paper's Table 5 to within 0.04 percentage points. In `gradual_balanced` the share is 36.6% and the paper reports 38.4%. The reason for that gap is not known.
- On the three balanced confirmatory streams the paper reports 38% to 42% for that baseline. Labels in random order would give 16.7%.
- The paper reports 75% to 79% accuracy for Adaptive Random Forest on the four confirmatory streams, over all readings. The reference learner here scored 0.63 to 0.79 in balanced accuracy on the later readings. The two measures differ, so the numbers are not compared further.

**The secondary classifier ([Chen et al. 2014](https://doi.org/10.1007/s10905-014-9454-4), read in the authors' manuscript).** The plan takes k = 8 for the nearest-neighbour run from this paper. The paper chose that value by validation, for a nearest-neighbour density estimate inside a Bayesian classifier, on recordings made at 20.5 to 22 °C.

### Sensitivity check of the general equation (exploratory)

The check above found that the paper's Table 2 lists lower model slopes than its printed equation gives. This check asks whether the choice of coefficients matters. It was made on 22 December 2026, after every result was known, so it is exploratory.

- **Which coefficients.** A quadratic through the origin fitted to the six model slopes of Table 2 has a = −3.012e-5 and b = 0.03333. The printed values are −3.605e-5 and 0.0372. A least-squares refit of the five cluster slopes in the paper's Table 1 gives −3.598e-5 and 0.03717, so the printed equation is the one that follows from the paper's own cluster slopes.
- **How it was run.** The frozen scripts were imported unchanged. Split, classifier, scoring and resampling are theirs, with their seeds, and only the general equation was swapped. The run reproduces every committed score of the uncorrected classifier, the printed general equation and the common slope: 18 values in arm 2 and 12 in the Hungarian test.
- **Arm 2.** On the test side the general correction scores 0.407 (0.402 to 0.412) with the Table 2 coefficients and 0.417 (0.411 to 0.423) with the printed ones. The difference is −0.010 (−0.017 to −0.003). Both are below the common slope (0.469) and well above no correction (0.270).
- **Hungarian recordings.** The Table 2 coefficients change the score of the general correction by +0.0214 (−0.0309 to +0.0725) in design A and by −0.0081 (−0.0249 to +0.0044) in design B.
- **What it means.** The choice of coefficients moves the general correction by 0.01 in arm 2 and by amounts that cannot be told from zero in the Hungarian recordings. No decision rule involves the general equation, so no verdict could change.

The code and its output are in `corrections/sensitivity_general_equation.ipynb`, with three tables beside it (`corrections/sensitivity_general_equation_*.csv`).

### Follow-up checks after a review of the draft preprint (exploratory)

A review of the draft preprint raised points that the tables could answer. The checks were made on 22 December 2026, after every result was known, so all of them are exploratory. No planned analysis was run again, and no number or verdict of the planned analyses changes. The write-up is `followup/FOLLOWUP.md`, with two notebooks and fifteen tables beside it and one figure in `figures/`.

- **The estimated shift against labels.** The labels of the streams give a direct measure of the shift in each window. Over the test windows of the four confirmatory streams it correlates with the label-free state at 0.71 to 0.94. In the eight windows of `incremental_abrupt_balanced` that hold only male *Aedes albopictus*, that class beats at 889 to 945 Hz, against 654 Hz in the training window. The large moves of the state there are real shifts in frequency.
- **What this supersedes.** Section 1 of `exploratory/EXPLORATORY.md` says that every flag sits at the start or end of a block of one class, that the temperature of those windows is unknown, and that the two matched flags cannot be credited to temperature alone. The blocks end a temperature cycle, and the measured shift moves in the same direction as the state at every flag of that stream. That file and its figure are left as committed. The README row that summarises it now points to the follow-up.
- **Where the estimate fails.** In `incremental_reoccurring_balanced`, across twelve windows at the hottest public level, the state falls from 0.296 to 0.024 while the measured shift stays between 0.235 and 0.308. The class mix changes there, and warm females beat where cool males did in the training window.
- **What the errors cost.** With each class's measured shift in place of the label-free state, class-specific factors score 0.031 to 0.083 higher on the four streams. The adaptive reference stays 0.077 to 0.328 ahead.
- **A control from the warm side of WBFInsects.** The planned forest, trained on 70% of the readings at 25 °C and above, scores 0.661 on the other 30% without correction. The planned control, from below 25 °C, is 0.521. The classes are easier to tell apart at 25 °C and above, which is why the first audit's exploratory score for class-specific slopes (0.666) can lie above the planned control. Against the planned control the common slope recovers 20 of the 25 points; against the warm control it closes about half of the gap. H5 was judged against the planned control, as its rule says, and stands.
- **Each class's average shift.** With every test reading of arm 2 corrected at the mean test temperature, class-specific slopes score 0.648 with the density classifier, against 0.666 with each reading's own temperature. Most of the exploratory gain of class-specific slopes comes from each class's average shift between the two sides of 25 °C.
- **Smaller numbers.** The share of the loss that each correction won back, the mean temperature of the two sides of WBFInsects, the share of readings above the range that the general equation was fitted on, and a count of the mosquitoes in each part of the Hungarian test.

The figure of the first check is `figures/label_based_shift_along_streams.png`. `figures/fig2_state_along_stream.png` belongs to the first exploratory write-up and is unchanged.

### Correction: a sign in the second audit

Finding 6 of `AUDIT_2.md` says that holding out whole blocks changes the matched control of arm 1 "by −0.005 to +0.024". The table behind that sentence (`audit2/tables/audit2_arm1_control_split.csv`) holds the random split minus the blocks of 200, so the sentence has the sign reversed. Holding out whole blocks changes the control by −0.024 to +0.005. The audit's conclusion stands: the change is within the spread between random splits (0.003 to 0.029), and H1 is not affected. `AUDIT_2.md` is left as committed. The column is recomputed in `followup/checks_after_review.ipynb`, cell 2.

### Wording: the README no longer says that the label-free correction recovers little

The third finding on the front page said that, without a thermometer, the correction built here "recovers little". On the classes that the control and the test set share, the label-free correction won back 23% to 74% of the loss, depending on the stream and the version, and 42% to 47% over the four streams together (`followup/FOLLOWUP.md`, section 3). `arm1/RESULTS.md` already says that it recovers part of the loss. The README now says "recovers only part of the loss". The verdicts on H2, H3 and H4 are unchanged.
