# Hungarian recordings: plan for a test on fresh data

Fixed on 21 December 2026, after both arms, the exploratory analyses and the audit. The commit that adds this file is the record of when. No mosquiTUNER audio had been decoded at that point. The three scripts are committed with it, and the tests are run once with them and reported whichever way they come out.

| Script | What it does | SHA-256 |
| --- | --- | --- |
| `f0.py` | wingbeat frequency of one clip | `77c6ed19f480528b140d4cbe6c8b2488bd54a9dd3b485fb75a660166562f92bb` |
| `extract_f0.py` | runs `f0.py` over the chosen clips of the archive | `af5a0e701abc4a4c6b1ca3837dc56254fa7a904b5ec560032b533b9e5731afef` |
| `run_test.py` | the tests and their rules | `5a266fc1ac8ccf5c90a2d4cca8e7fa3558a2ba8ce0fb598016c1e370c7272c3c` |

This test is outside the confirmatory plan (`ANALYSIS_PLAN.md`, commit `d7d63b5`). The verdicts on H1 to H6 stand as recorded. It replaces the exploratory item "Hungarian recordings" of that plan; the change is logged in `CHANGES.md`.

## Why

The audit left one finding open. With a likelihood-based classifier, species-specific temperature slopes beat a common slope by 0.20 on the WBFInsects file. That analysis was made on a file that had already been analysed, so it is exploratory.

The Hungarian recordings are the only temperature-labelled data in this project that no analysis has touched. They also differ from the other data in every other respect: a microphone instead of an optical sensor, other species, outdoor air temperature instead of a set chamber temperature. A pattern that shows up here as well does not come from one dataset.

## What had been seen before this plan was fixed

- The mosquiTUNER metadata table: species, sex, individual, recording date and air temperature of every clip. It holds no wingbeat frequency.
- The list of file names and sizes in the audio archive.
- None of the audio. The download of the archive had started; no audio file had been opened or decoded.
- The scripts' behaviour on made-up signals and made-up individuals, described below.

Groups, splits and thresholds were chosen from the metadata alone.

## Data

The AUGUSTIN source of mosquiTUNER ([Zenodo record](https://doi.org/10.5281/zenodo.24118590), CC BY 4.0).

- 4,405 clips at 48 kHz, one mosquito per clip, 0.11 to 1.62 s long (median 0.38 s). 3,997 clips have an air temperature.
- Two microphones: CMP5247TFK (3,342 clips) and Audiomoth (1,063 clips).
- 435 individuals have a temperature and a sex. Each was recorded on one date, at one temperature to within 0.4 °C. Temperatures run from 20.5 to 31.5 °C.
- The individuals were recorded on 62 dates. On 53 of these, individuals differ in temperature, by up to 3.9 °C.

## Measurement

`f0.py` gives one frequency per clip. It averages the spectrum over windows of 85 ms, divides it by its running median so that harmonics stand out from the noise floor, and takes the candidate between 150 and 1,200 Hz whose first four harmonics sum highest. On 324 made-up tones (three sample rates, three lengths, two noise levels, a wandering pitch, low rumble) every estimate was within 2% of the truth.

An individual's frequency is the median over its clips. No clip is dropped by hand. Clips that are missing, unreadable or too short are counted and reported.

Two rules guard against a bad estimate. Both were fixed here.

- **Is the estimate usable at all?** An individual is unstable when its clips disagree by more than 5% (median absolute deviation over median). If more than 20% of individuals are unstable, the estimate is declared unreliable and the tests are reported as not interpretable. This check uses neither species nor temperature. A repaired estimator would be a logged change, and its result exploratory.
- **Wrong harmonics.** A harmonic sum sometimes returns half or double the true frequency. A frequency further than a factor of 1.6 from the median of its group is treated as such an error. The rule needs the group label, so it is applied only where labels may be used: to the training individuals of every fit, and to the regression of F3. An individual that is being classified is never removed.

## Units, groups and splits

The unit is the individual. A group is a species and sex.

Individuals recorded on the same date share a session, and with it the microphone position, the rearing batch and the weather. So the recording date is treated as a cluster throughout:

- no model is scored on an individual whose recording date contributed to the fit;
- every interval resamples recording dates, not individuals.

**Test A, transfer across 25 °C.** The test side is every individual recorded at 25 °C or above. The training side is every individual below 25 °C that was recorded on a date on which nobody, of any species, was at 25 °C or above. Individuals below 25 °C on the remaining dates are left out. A group takes part if it has at least 10 training and 5 test individuals.

| Group | Training individuals | on dates | Test individuals | on dates | Left out |
| --- | --- | --- | --- | --- | --- |
| *Aedes albopictus* F | 20 | 13 | 47 | 21 | 4 |
| *Aedes albopictus* M | 10 | 5 | 14 | 10 | 1 |
| *Aedes koreicus* F | 19 | 12 | 20 | 10 | 3 |
| *Aedes vexans* F | 12 | 6 | 6 | 4 | 3 |
| *Culex pipiens* F | 71 | 17 | 22 | 7 | 7 |
| *Culex pipiens* M | 44 | 17 | 16 | 7 | 7 |
| All six | 176 | 21 | 125 | 32 | 25 |

The training side averages 23.2 °C and the test side 26.6 °C. No date is on both sides.

**Test B, all temperatures.** Every group with at least 20 individuals: the six above and *Ochlerotatus geniculatus* F, 351 individuals on 57 dates. Each individual is classified by a model fitted on the individuals of all other recording dates.

These counts come from the metadata. An individual without any frequency estimate drops out, and the counts actually used are reported.

## Corrections and classifier

Four versions of each frequency, the last three moved to 25 °C:

| Name | Correction | Fitted on |
| --- | --- | --- |
| none | none | nothing |
| general | the equation of Saha et al. 2024 | nothing |
| common | one slope in Hz per °C for all groups, pooled within groups | training individuals |
| species | one slope per group | that group's training individuals |

Each group gets a smooth density of its training individuals' corrected frequency (Gaussian kernel, SciPy's default bandwidth). An individual goes to the group whose density is highest at its corrected frequency, with equal weight for every group. Under "species" its frequency is corrected with each group's slope in turn. The score is balanced accuracy, the mean recall over groups. This is the density rule of the audit, not the rule of arm 2 that the audit found defective.

## Three questions and their rules

Every interval is a 95% percentile interval from 2,000 resamples of recording dates. In test A the training dates and the test dates are resampled separately and everything is fitted again in each resample. In test B the dates are resampled and each individual keeps its outcome.

**F1. Does a temperature correction help on fresh data?** Read in test A and in test B.

- Supported: "common" beats "none" by at least 0.05, with the interval above 0.
- Contradicted: the interval lies below 0.
- Otherwise inconclusive.

**F2. Do species-specific slopes classify better than one common slope?** Read in test A and in test B.

- Supported: the interval of "species" minus "common" lies above 0, and "species" beats "none" by at least 0.05 with its interval above 0.
- Contradicted: the interval of "species" minus "common" lies below 0.
- Otherwise inconclusive.

**F3. Do the groups differ in how fast frequency rises with temperature?** A regression over the individuals of the seven groups of test B: frequency on temperature, with an intercept per group. The null is one slope for all groups.

- The statistic is a Wald statistic with a covariance clustered by recording date. Its p-value comes from a wild cluster bootstrap with the null imposed: the residuals of the one-slope fit get a random sign per recording date, 1,999 times.
- The test is made twice: on frequency in Hz, where the null is the same Hz per °C, and on log frequency, where the null is the same percentage per °C.
- Supported: p below 0.05 in both. Otherwise not supported.

Asking for both means that neither "the same Hz per degree" nor "the same percentage per degree" describes all groups.

## Reported without a rule

- "general" against "none", and "species" against "general".
- The cost of the temperature change: balanced accuracy on the training side, leaving one date out, minus balanced accuracy on the test side, both without correction.
- The slope of every group with its interval, in Hz and in percent per °C, next to the slope the general equation gives at that frequency.
- Recall per group.
- Checks of the frequency estimate: the male-to-female ratio per species, the spread within individuals, the share of clips without an estimate, and the two microphones.
- F3 with the ordinary F test, with the clustered Wald test against an F distribution, and without the wrong-harmonic rule.

## What this design can detect

The whole procedure was run on made-up frequencies that keep the real individuals, groups, temperatures and recording dates. The made-up worlds assume a frequency of 400 to 880 Hz at 25 °C depending on the group, a spread of 5% between individuals, 2% of individuals with a doubled frequency, and for F1 and F2 a session effect of 2% per recording date. Tables: `design/`.

Share of made-up datasets in which each question came out "supported" (F1 and F2: 40 datasets per world; F3: 300 per world):

| Made-up world | F1, test A | F1, test B | F2, test A | F2, test B | F3 |
| --- | --- | --- | --- | --- | --- |
| No temperature effect | 0.000 | 0.000 | 0.000 | 0.000 | 0.023 |
| Same slope in Hz for all groups | 0.400 | 0.575 | 0.000 | 0.000 | 0.013 |
| 2% per °C for all groups | 0.200 | 0.300 | 0.000 | 0.000 | 0.023 |
| 1.5 to 2.5% per °C, by group | 0.250 | 0.550 | 0.000 | 0.025 | 0.157 |
| 1.0 to 3.5% per °C, by group | 0.225 | 0.350 | 0.000 | 0.075 | 0.767 |

Without the session effect, the F3 column reads 0.033, 0.027, 0.030, 0.167 and 0.827.

What this says, before any real frequency is seen:

- **F2 will most likely come out inconclusive.** Even when the made-up slopes differed by a factor of 3.5, species-specific slopes were "supported" in at most 8% of datasets. With 10 to 71 training individuals per group over a few degrees, a group's own slope is too noisy to beat a pooled one. An inconclusive F2 is therefore no evidence against species-specific slopes.
- **F1 can be decided, but often will not be.** It was supported in 20% to 58% of the datasets with a temperature effect, and never without one.
- **F3 is the question these data can answer**, if the differences are large: supported in 77% to 83% of datasets when slopes ranged from 1.0 to 3.5% per °C, in 16% to 17% when they ranged from 1.5 to 2.5%, and in 1% to 3% when they did not differ.
- No question was "contradicted" in more than 8% of the datasets of any world.

The clustered Wald test against an F distribution, without the bootstrap, called equal slopes different in 18% to 22% of datasets. That is why the rule uses the wild cluster bootstrap.

## Safeguards against leakage

- Slopes and densities come from training individuals only. The temperature of a test individual is used, as a thermometer reading would be; its label is not.
- An individual is one unit. Its clips never sit on both sides of a split.
- Recording dates never sit on both sides of a split, in either test.
- The wrong-harmonic rule, which needs labels, never removes an individual that is being classified.
- The frequency estimator, the groups, the split and the rules were fixed before any audio was decoded, and the estimator is not tuned afterwards.

## Other sources, descriptive only

For the three species of the INSECTS benchmark, the archive holds clips from other sources that state a temperature:

| Source | Species | Sex | Clips | Temperature |
| --- | --- | --- | --- | --- |
| INSECTSOUND | *Aedes aegypti* | F, M | 5,000 each | 21.3 °C |
| INSECTSOUND | *Culex quinquefasciatus* | F, M | 5,000 each | 21.3 °C |
| WANG | *Aedes aegypti* | not recorded | 4,875, two mosquitoes per clip | 28.0 °C |
| WINGBEATS | *Aedes albopictus* | not recorded | 17,440 | 25.2 to 25.9 °C |

From each of these six cells, 500 clips are drawn at random with a fixed seed, and `f0.py` is run on them. The table reports the median and quartiles of the frequency per cell, beside the Hungarian *Aedes albopictus*. There is no test and no claim: the sources differ in sensor, strain and protocol as well as in temperature.

## Limits

- The temperature was not set by an experimenter. It is the air temperature on the recording day, so it may go along with season, time of day or rearing batch. Among the individuals of the six groups of test A, temperature has a rank correlation of 0.05 with the day of the year and 0.14 with the hour of the day.
- The two sides of test A are 3.4 °C apart on average. The stream benchmark spans far more.
- Groups are small. *Aedes albopictus* males have 10 training individuals from 5 dates.
- Only *Aedes albopictus* is shared with the stream benchmark.
- A supported F3 shows that slopes differ between these groups. It does not show that correcting with them improves a classifier; that is F2.

## Order of work

1. Commit and push this plan and the three scripts.
2. Run `extract_f0.py` on the 4,405 Hungarian clips, then `run_test.py`, once.
3. Run `extract_f0.py` on the sample from the other sources and tabulate it.
4. Report F1, F2 and F3 by the rules above, with everything listed under "Reported without a rule".

The Hungarian clips are read from a partial copy of the archive that holds exactly their bytes and the table of contents, because the full download was still running. Every file's CRC-32 is checked on reading. Once the full archive has arrived and its MD5 matches Zenodo's, the extraction is repeated from it and has to give the same values.
