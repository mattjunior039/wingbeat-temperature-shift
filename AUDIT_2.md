# Second audit (21 December 2026)

Made after the Hungarian test and before the report. The first audit (`AUDIT.md`) covered both arms and the exploratory analyses. This one covers what it did not:

1. the Hungarian test, in full;
2. one open question about arm 1, whether its matched control is inflated;
3. whether the frozen code is still the code that was frozen.

Code and output are in `audit2/audit2.ipynb`, tables in `audit2/tables/`.

## Outcome

- **No leakage was found.**
- **No verdict changes.**
- **Two flaws were found in the design of the Hungarian test.** Both are mine. The intervals of test A are biased low, and test B is biased against correction. Neither changes a verdict, and both make the test weaker than its plan said.
- **The frequency estimate is the weakest link of that test.** A second estimator disagrees with it on 28% of clips. Three checks say the committed estimator is the one to trust, and no verdict depends on the choice.
- **One error was found in the source data.** The metadata give the wrong sample rate for three quarters of the Hungarian clips. The analysis had used the right one.

## What was checked

| Part | Check | Result |
| --- | --- | --- |
| Hungarian | Individuals with more than one species, sex, recording date or microphone | 0 of 474 |
| Hungarian | Recordings that hold two individuals, or span two dates | 0 of 508 |
| Hungarian | Recordings or dates with clips on both sides of test A | 0 |
| Hungarian | Clips whose file is byte for byte the same as another's | 0 of 4,405 |
| Hungarian | Clips cut from overlapping stretches of one recording | 1 pair, same individual |
| Hungarian | Sample rate, measured from clip lengths | The file headers are right, the metadata wrong. Finding 1 |
| Hungarian | A second, independent frequency estimator | Agrees on 72% of clips. Finding 2 |
| Hungarian | Bias of the intervals in test A | Biased low. Finding 3 |
| Hungarian | Training labels shuffled, 300 times | Accuracy falls to guessing. Finding 5 |
| Hungarian | Temperatures shuffled within groups, 100 times | Test B is biased against correction. Finding 4 |
| Arm 1 | Matched control: random split against whole blocks held out | Not inflated. Finding 6 |
| Both arms | Frozen scripts and plan | Unchanged. Finding 7 |

Checks made right after the Hungarian run are in `hungarian/RESULTS.md`: the scores recomputed with separate code, test labels shuffled, and the run repeated from the complete, checksum-verified archive.

## Finding 1. The metadata give the wrong sample rate; the analysis used the right one

The metadata table says 48 kHz for every Hungarian clip. The file headers say 44.1 kHz for the clips of one microphone. The estimator reads the header.

Which is right can be measured. The metadata give each clip's start and end in its recording, and the file gives its length in samples.

| Microphone | Clips | Rate in the header | Rate in the metadata | Samples per second of segment time, fitted |
| --- | --- | --- | --- | --- |
| CMP5247TFK | 3,310 | 44,100 | 48,000 | 44,071 |
| Audiomoth | 1,056 | 48,000 | 48,000 | 47,915 |

At the header's rate every clip is its segment plus 0.20 s of padding, with a spread of 0.008 s. At 48 kHz the padding of the CMP5247TFK clips would vary three times as much. The headers are right. With the metadata's rate, three quarters of the frequencies would have been 8.8% too high.

## Finding 2. Two frequency estimators disagree on 28% of clips; the committed one holds up

The committed estimator (`hungarian/f0.py`) had only been checked on made-up tones. For this audit a second estimator was written that shares nothing with it: the autocorrelation of the band-passed signal, taking the shortest lag with a near-highest peak. On 216 made-up tones it is within 2% every time.

On the 4,405 real clips:

| Second estimator against the committed one | Clips | Share |
| --- | --- | --- |
| Agree within 3% | 3,181 | 72.2% |
| Second is half | 602 | 13.7% |
| Second is a third | 203 | 4.6% |
| Second is double | 54 | 1.2% |
| Other | 365 | 8.3% |

Where they disagree, three checks favour the committed estimator.

- **The spectrum.** If the lower value were the wingbeat, the spectrum would have peaks between the committed estimator's harmonics. It does not. In the 805 clips where the second estimator gives a half or a third, the spectrum at those places sits at the noise floor (median 1.10 and 1.14, against 1.07 in clips where both agree), and 1 clip of 805 has a clear peak there. The peaks at the committed harmonics stand 4.3 to 4.4 times above the floor.
- **Agreement between an individual's clips.** With the committed estimator 5.3% of individuals have clips that disagree by more than 5%. With the second it is 11.2%.
- **Agreement with the same species and sex.** Among the individuals on whom the two disagree, the committed value is nearer to the group's median in 98 cases and the second in 22.

So the second estimator is the one that slips, mostly to a sub-harmonic. The 22 cases suggest that the committed estimator is itself wrong for about 6% of individuals.

**No verdict depends on the estimator.** The whole test was run again with the second estimator, and with only the clips on which both agree. Both runs are exploratory.

| | Committed estimator (the run) | Second estimator | Only clips where both agree |
| --- | --- | --- | --- |
| Individuals | 435 | 435 | 411 |
| Scatter around the group's line (median) | 11.7% | 15.7% | 11.9% |
| One slope for all groups | 1.75% per °C | 0.16% per °C | 2.2% per °C |
| Balanced accuracy, test B, no correction | 0.384 | 0.300 | 0.409 |
| F1, test A: common minus none | +0.038 (−0.123 to +0.124) | −0.028 (−0.100 to +0.084) | −0.017 (−0.110 to +0.177) |
| F1, test B | −0.028 (−0.084 to +0.013) | +0.010 (+0.002 to +0.020) | +0.024 (−0.032 to +0.083) |
| F2, test A: species minus common | +0.067 (−0.190 to +0.122) | −0.065 (−0.198 to +0.092) | +0.060 (−0.159 to +0.134) |
| F2, test B | +0.012 (−0.005 to +0.030) | +0.034 (+0.002 to +0.068) | −0.011 (−0.043 to +0.021) |
| F3, p in Hz and in log frequency | 0.86 and 0.84 | 0.20 and 0.08 | 0.75 and 0.75 |
| Verdicts | all inconclusive, F3 not supported | the same | the same |

Two things follow.

- **The scatter is in the recordings.** On the clips where both estimators agree, individuals still scatter by 11.9% around their group's line. The scatter that made the test weak is not produced by estimator errors.
- **The pooled slope is known only roughly.** It is 1.75% per °C in the run and 2.2% on the agreed clips. The report gives it as about 2% per °C.

## Finding 3. The intervals of test A are biased low, most of all for species-specific slopes

The plan's intervals for test A resample the training dates and fit everything again. A resampled training side holds on average only 64% of the distinct training individuals, so the refitted models are worse than the model that was scored. A group's own slope suffers most, because it rests on the fewest individuals.

| Test A | Estimate | Mean over the resamples |
| --- | --- | --- |
| Balanced accuracy, no correction | 0.440 | 0.429 |
| Balanced accuracy, common slope | 0.479 | 0.434 |
| Balanced accuracy, species slopes | 0.546 | 0.416 |
| Species minus common | +0.067 | −0.018 |

An interval that sits below its own estimate cannot support that estimate. This is why the design check never returned "supported" for F2 in test A, in 0 of 40 made-up datasets, even when the slopes truly differed. The plan read that as low power. It was a flaw in the interval.

What other intervals give for test A:

| Contrast | Plan: percentile, training refitted | Model kept as fitted, test dates resampled | Bias-corrected percentile |
| --- | --- | --- | --- |
| Common minus none (F1) | −0.123 to +0.124 | −0.125 to +0.127 | −0.042 to +0.213 |
| Species minus common (F2) | −0.190 to +0.122 | −0.004 to +0.190 | +0.015 to +0.222 |
| Species minus none (F2) | −0.188 to +0.135 | −0.000 to +0.213 | +0.070 to +0.244 |

- **The verdicts stand.** By the plan, F1 and F2 are inconclusive in test A. With the fitted model kept, both stay inconclusive; the interval for species minus common just includes zero.
- **The bias-corrected interval would call F2 supported, and it is not adopted.** That correction assumes that the estimate is itself biased the way the resamples are. Here the bias comes from the resampling, so the correction pushes too far. It is reported because it was computed.
- **Honest reading of F2 in test A.** The estimate is on the favourable side, +0.067, and the evidence is too thin to call it either way. Test B, F3 and the shuffled temperatures below show no gain from species-specific slopes.

## Finding 4. Test B is biased against correction

In test B the common slope did slightly worse than no correction, −0.028. To see what that is worth, the temperatures were shuffled among the individuals of each group, 100 times.

| Test B | Real temperatures | Shuffled temperatures, 95% of shuffles |
| --- | --- | --- |
| Common minus none | −0.028 | −0.023 to +0.013 |
| Species minus common | +0.012 | −0.038 to +0.042 |

- **The real temperatures do worse than shuffled ones for the common slope**, in 99 of 100 shuffles. The likely reason is that the species were recorded at different temperatures. Without correction, a warm recording raises the frequency, and that is a clue to the species. The correction removes the clue. So in test B "no correction" has an advantage that it would not have in the field, and F1 could hardly have been supported there.
- **Species-specific slopes show nothing.** The real value lies in the middle of the shuffles; 29 of 100 are at or above it.

## Finding 5. With shuffled training labels the classifier guesses

The training labels of test A were shuffled 300 times and the test side scored with its real labels. Balanced accuracy averaged 0.171, 0.169 and 0.171 for no correction, the common slope and species slopes. Guessing gives 0.167. The real scores, 0.440, 0.479 and 0.546, lie above 97.5% of the shuffles, whose upper end is 0.36. No information reaches the test scores except through the training labels.

## Finding 6. The matched control of arm 1 is not inflated

H1 is the only hypothesis of arm 1 that was supported, and it rests on a matched control: 30% of the training window, drawn at random. If neighbouring readings resembled each other, a random draw would flatter the control and overstate the cost of a temperature change. So the control was drawn again as whole blocks of consecutive readings.

| Stream | Role | Random split, as in the run | Random split, mean of 3 | Blocks of 50 held out | Blocks of 200 held out | Blocks of 200, with a gap of 20 |
| --- | --- | --- | --- | --- | --- | --- |
| abrupt_balanced | development | 0.700 | 0.691 | 0.692 | 0.689 | 0.683 |
| incremental_balanced | development | 0.600 | 0.607 | 0.600 | 0.611 | 0.610 |
| incremental_abrupt_balanced | confirmatory | 0.516 | 0.527 | 0.525 | 0.519 | 0.511 |
| incremental_reoccurring_balanced | confirmatory | 0.551 | 0.536 | 0.529 | 0.532 | 0.531 |
| gradual_balanced | confirmatory | 0.502 | 0.530 | 0.521 | 0.506 | 0.506 |
| gradual_imbalanced | confirmatory | 0.620 | 0.618 | 0.613 | 0.618 | 0.617 |

Balanced accuracy of the control over all classes of the training window. Holding out whole blocks changes it by −0.005 to +0.024, which is within the spread between random splits (0.003 to 0.029). The costs behind H1 are 0.069 to 0.250. H1 stands.

## Finding 7. The frozen code is the code that ran

- `arm1/run_arm1.py` has the SHA-256 recorded at the freeze, `bb7d6352…47e6af`, and one commit in its history, `8e9b016`.
- `arm2/run_arm2.py` has one commit, `6b684b7`. `ANALYSIS_PLAN.md` has one commit, `d7d63b5`.
- The three Hungarian scripts and `hungarian/PLAN.md` are unchanged since `a66dc2d`.

## What this audit changes in the record

- `hungarian/RESULTS.md` gains a section that points here.
- The pooled slope of the Hungarian recordings is given as about 2% per °C, not as 1.75%.
- The plan's statement that F2 "will most likely come out inconclusive" in test A was right for a reason the plan did not see. The interval could not have supported it.

## Limits that remain

- No ground truth exists for the wingbeat frequency of a Hungarian clip. The checks above compare estimators with each other and with the spectrum.
- Species and temperature are tied together in those recordings, and so are temperature and season. A slope fitted there can carry both.
- The limits listed in `AUDIT.md` for the two arms still hold.
