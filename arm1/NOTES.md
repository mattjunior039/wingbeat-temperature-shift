# Arm 1: what the frozen script does

`arm1/run_arm1.py` analyses one INSECTS stream. Every setting in it was chosen on the two development streams, abrupt_balanced and incremental_balanced. The script refuses a confirmatory stream unless it is given the commit hash of the frozen code.

Departures from the wording of `ANALYSIS_PLAN.md` are listed in `CHANGES.md`. This file lists the steps and the choices the plan left open. All were settled before any confirmatory stream was analysed.

## Steps

1. **Split.** The first 10% of the stream is the training window. A stratified random 70% of it trains every model; the other 30% is the matched control. All later readings are the test set. Seed 20261221.
2. **Shared readings.** A reading whose 33 feature values also occur in a development stream is marked. Primary scores leave marked readings out; scores on all readings are reported beside them.
3. **Wingbeat frequency.** The largest energy column gives a coarse value. Peak columns that sit within one grid step (43.07 Hz) of a whole multiple of it refine it.
4. **Models, fitted on the training part only.**
   - The frozen classifier: random forest, 500 trees, scikit-learn defaults.
   - A second forest (300 trees) on temperature-independent features, used only to weight classes in step 5.
   - A third forest (500 trees) on the five ratios between peak positions: the plan's frequency-free control.
   - For each class, the density of log wingbeat frequency.
5. **Temperature state, without labels.** Windows of 1,000 readings, one state per window. The state is the shift in log wingbeat frequency relative to the training window.
   - Pass 1: class weights come from the second forest. The state path maximises the likelihood of the window's frequencies minus 400 times the total change between adjacent windows.
   - Pass 2: every reading is corrected with the pass-1 state, and class weights come from the frozen classifier. The path is fitted again, once with a common shift and once with class-specific shifts (state times the class's sensitivity).
   - Windows inside the training window are held at state 0.
6. **Corrections.** None, common, class-specific, as in the plan. A correction divides columns 1 to 7 by the factor and resamples the energy profile in columns 8 to 33.
7. **Reference.** Adaptive Random Forest, River defaults, tested and then trained on every reading with its label.
8. **Scores.** Balanced accuracy with 95% percentile intervals from 2,000 resamples.
9. **Change flags.** Computed from the common-shift path.
10. **Negative controls.** The common correction applied in the wrong direction, and the change flags recomputed on 1,000 random orders of the test windows.

## Choices the plan left open

- **Windows** are counted from the start of the stream. The window that straddles the end of the training window is estimated from all its readings. Readings after the last full window join it.
- **Search range.** States are searched from -0.40 to 0.40 in steps of 0.004. A window whose state lands on the edge of that range counts as not converged and is scored uncorrected, as the plan requires.
- **Class weights in step 5** are 0.9 times the classifier's probability plus 0.1 spread evenly.
- **Sensitivities** are the six values calibrated with labels on abrupt_balanced in development stage 1. They are written into the script.
- **Ties in the class-specific correction** go to the class that is more probable under the common correction. This matters for the 8-nearest-neighbour run, whose probabilities come in eighths.
- **The 8-nearest-neighbour run** reuses the states estimated in the primary run. Only the classifier changes.
- **Bootstrap.** Test readings are resampled in blocks of 1,000, with the same resampled blocks for every method. Control readings are resampled one by one, because the control spans only two to fourteen blocks. Control and test are resampled independently.
- **Adaptive reference seed.** 20261221, so the run can be repeated.
- **Shuffled-window control.** Reported as the share of 1,000 random orders in which the H3 rule is met.
- **Class weights of the forests.** Left at the plan's default. Balanced weights were tried in development and changed balanced accuracy on later readings by between -0.011 and +0.006.
- **A class with fewer than 20 training readings** gets a normal curve with the other classes' median spread instead of a kernel density; with fewer than 5 it is ignored when the state is estimated.

## Outputs per stream

- `arm1_<stream>_accuracy.csv`: balanced accuracy of every method, on unshared readings and on all readings.
- `arm1_<stream>_contrasts.csv`: the differences behind H1, H2 and H4, with intervals.
- `arm1_<stream>_recall.csv`: recall per class on unshared test readings.
- `arm1_<stream>_windows.csv`: the estimated state and balanced accuracy per window.
- `arm1_<stream>_summary.json`: counts, settings, flags and the decision for each hypothesis.

## Running time

About two minutes for a development stream on two CPU cores. Most of it is the adaptive reference.
