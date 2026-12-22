# Hungarian recordings: result (21 December 2026)

One run, with the plan and scripts of commit `a66dc2d`. The plan is [PLAN.md](PLAN.md). Tables are in `results/`, the design check in `design/`, code and output in `hungarian.ipynb`.

| Step | Time (UTC, 22 December 2026; the evening of 21 December for the author) |
| --- | --- |
| Plan and scripts committed and pushed | 05:17:41 |
| Run started | 05:18:25 |
| Run ended | 05:19:19 |

A first attempt, seconds earlier, stopped at its own check of the commit before any audio file was opened; the check was corrected and the run started. Both are in the notebook.

## Verdicts

| Question | Read in | Verdict by the plan's rule | Number behind it |
| --- | --- | --- | --- |
| F1. Does a common slope beat no correction? | Test A, transfer across 25 °C | Inconclusive | +0.038 (−0.123 to +0.124) |
| | Test B, all temperatures | Inconclusive | −0.028 (−0.084 to +0.013) |
| F2. Do species-specific slopes beat a common slope? | Test A | Inconclusive | +0.067 (−0.190 to +0.122) |
| | Test B | Inconclusive | +0.012 (−0.005 to +0.030) |
| F3. Do the groups' slopes differ? | Regression, seven groups | Not supported | p = 0.86 in Hz, 0.84 in log frequency |

Numbers are differences in balanced accuracy with 95% intervals over recording dates.

**The recordings decide nothing about temperature correction.** They neither confirm nor contradict the audit's exploratory finding that species-specific slopes beat a common slope. The reason is the data, not the method: the individuals scatter more than twice as much as the design check assumed, and four of the seven groups have nearly the same wingbeat frequency. Both points are set out below.

## What the recordings do show

**The frequency estimate worked.** All 4,405 clips got an estimate. 23 of 435 individuals (5.3%) were unstable, against a limit of 20%. Within an individual, clips agree to 1.5% (median).

**Frequency rises with temperature, at about the published rate.** One slope for all seven groups is 8.0 Hz per °C, or 1.75% per °C. The general equation of Saha et al. 2024 gives 8.4 to 9.6 Hz per °C at these frequencies, and that value lies inside the interval of every group.

| Group | Individuals | Set aside as wrong harmonic | Frequency at 25 °C (Hz) | Slope (Hz per °C) | 95% interval | General equation |
| --- | --- | --- | --- | --- | --- | --- |
| *Aedes albopictus* F | 71 | 3 | 504 | 8.4 | 3.7 to 15.0 | 9.6 |
| *Aedes albopictus* M | 25 | 2 | 675 | 4.0 | −13.1 to 35.6 | 8.7 |
| *Aedes koreicus* F | 42 | 0 | 354 | 0.1 | −12.8 to 9.4 | 8.6 |
| *Aedes vexans* F | 21 | 2 | 354 | 8.0 | 0.4 to 35.5 | 8.7 |
| *Culex pipiens* F | 100 | 1 | 336 | 10.6 | 3.8 to 19.0 | 8.4 |
| *Culex pipiens* M | 67 | 3 | 584 | 14.9 | −3.1 to 37.1 | 9.4 |
| *Ochlerotatus geniculatus* F | 25 | 2 | 348 | 11.9 | −9.7 to 44.4 | 8.6 |

Only three intervals exclude zero. The intervals are far too wide to tell the groups apart.

![Wingbeat frequency against air temperature for the seven groups](../figures/fig3_hungarian_slopes.png)

Panels a to g: one point per mosquito, with the least-squares line; wrong-harmonic estimates are not drawn. Panel h: each group's slope with its 95% interval over recording dates, and the slope the general equation gives at the group's frequency. *Ae.*, *Aedes*; *Cx.*, *Culex*; *Oc.*, *Ochlerotatus*; F, females; M, males.

**Wingbeat frequency alone hardly separates these species.** Four female groups sit between 323 and 358 Hz (median). In test B, without correction, *Aedes koreicus*, *Aedes vexans* and *Ochlerotatus geniculatus* females are found in 12%, 0% and 16% of cases; they are most often taken for *Culex pipiens* females. No correction can help where the groups coincide.

## Test A, transfer across 25 °C

Six groups. 176 training individuals from 21 dates (mean 23.2 °C), 125 test individuals from 32 dates (mean 26.6 °C), 25 left out. Six training frequencies were set aside as wrong-harmonic estimates.

| Correction | Training side, one date left out | Test side | 95% interval |
| --- | --- | --- | --- |
| none | 0.555 | 0.440 | 0.307 to 0.540 |
| general | 0.581 | 0.486 | 0.313 to 0.572 |
| common | 0.583 | 0.479 | 0.311 to 0.561 |
| species | 0.519 | 0.546 | 0.252 to 0.562 |

| Contrast | Difference | 95% interval |
| --- | --- | --- |
| species minus common | +0.067 | −0.190 to +0.122 |
| species minus none | +0.106 | −0.188 to +0.135 |
| common minus none | +0.038 | −0.123 to +0.124 |
| general minus none | +0.046 | −0.127 to +0.145 |
| species minus general | +0.060 | −0.206 to +0.121 |

- The cost of the temperature change, training side minus test side without correction, is 0.115 (−0.059 to +0.280). It cannot be told from zero. The two sides are 3.4 °C apart.
- "species" has the highest score and the widest interval, and its score sits near the top of that interval. A group's own slope from 10 to 71 training individuals is mostly noise: the training sides give 42 Hz per °C for *Aedes albopictus* males and −5.7 for *Aedes koreicus* females, where all individuals give 4.0 and 0.1.

Recall per group on the test side:

| Group | Test individuals | none | common | species |
| --- | --- | --- | --- | --- |
| *Aedes albopictus* F | 47 | 0.404 | 0.638 | 0.745 |
| *Aedes albopictus* M | 14 | 0.571 | 0.429 | 0.357 |
| *Aedes koreicus* F | 20 | 0.150 | 0.000 | 0.200 |
| *Aedes vexans* F | 6 | 0.500 | 0.500 | 0.833 |
| *Culex pipiens* F | 22 | 0.455 | 0.682 | 0.455 |
| *Culex pipiens* M | 16 | 0.562 | 0.625 | 0.688 |

## Test B, all temperatures, one recording date left out

Seven groups, 351 individuals from 57 dates, 20.5 to 31.5 °C.

| Correction | Balanced accuracy | 95% interval |
| --- | --- | --- |
| none | 0.384 | 0.327 to 0.443 |
| general | 0.372 | 0.322 to 0.417 |
| common | 0.356 | 0.308 to 0.398 |
| species | 0.368 | 0.313 to 0.416 |

| Contrast | Difference | 95% interval |
| --- | --- | --- |
| species minus common | +0.012 | −0.005 to +0.030 |
| species minus none | −0.016 | −0.075 to +0.031 |
| common minus none | −0.028 | −0.084 to +0.013 |
| general minus none | −0.013 | −0.068 to +0.032 |
| species minus general | −0.003 | −0.029 to +0.016 |

When training covers all temperatures, no correction changes the score by more than 0.03 in either direction.

## F3, do the slopes differ?

338 individuals on 57 dates; 13 set aside as wrong-harmonic estimates.

| Frequency scale | Ordinary F test | Clustered Wald, F reference | Wild cluster bootstrap (the rule) |
| --- | --- | --- | --- |
| Hz | F(6, 324) = 0.74, p = 0.62 | p = 0.75 | p = 0.86 |
| log | F(6, 324) = 1.00, p = 0.42 | p = 0.73 | p = 0.84 |
| Hz, nobody set aside | F(6, 337) = 0.98, p = 0.44 | p = 0.18 | p = 0.40 |
| log, nobody set aside | F(6, 337) = 1.14, p = 0.34 | p = 0.11 | p = 0.29 |

No version comes near 0.05.

**This does not show that the slopes are equal.** The design check assumed that individuals scatter by 5% around their group's line. In the recordings they scatter by 10.5% to 16.9% (median 11.7%). With that scatter, made-up slopes of 1.0 to 3.5% per °C are detected in 21% of datasets, where the plan had said 77% to 83%. Slopes of 0 to 5% per °C are detected in 66%, and equal slopes in 4%. The assumption was mine and it was too optimistic; the check with the scatter actually seen was made after the run and is in `results/hungarian_F3_power_observed_scatter.csv`.

## Checks made after the run

| Check | Result |
| --- | --- |
| All eight balanced accuracies recomputed with separate code (SciPy regression, scikit-learn densities and scores) | Equal to six decimals |
| Ordinary F test of F3 recomputed with separate code | Equal to four decimals |
| Labels of the test individuals of test A shuffled (91 of 125 changed) | Fitted slopes and every prediction identical |
| Recording dates on both sides of test A | 0 |
| Individuals on both sides of test A | 0 |
| Highest training temperature, lowest test temperature | 24.9 °C, 25.0 °C |
| Individuals recorded on more than one date | 0 |
| Complete archive, downloaded in full after the run | 7,690,222,527 bytes; MD5 equal to the one Zenodo states |
| Both extractions repeated from the complete archive | Output files identical, byte for byte |
| Tests run again from the repeated extraction | All eight output files identical |

**Sample rate.** The metadata give 48 kHz for every clip. The file headers give 48 kHz for the Audiomoth clips and 44.1 kHz for the CMP5247TFK clips. The estimator reads the header. The two microphones agree within a few percent where both recorded enough individuals: 330 and 322 Hz for *Culex pipiens* females (34 and 66 individuals), 577 and 573 Hz for males (23 and 44). With 48 kHz applied to every clip, the CMP5247TFK values would be 8.8% higher.

**Clip length.** The clips are 0.30 to 1.82 s long (median 0.59 s), longer than the segment times in the metadata suggest.

## Other sources, descriptive only

500 clips per cell, drawn with the seed fixed in the plan. All 3,000 got an estimate. Frequencies are per clip, not per individual.

| Species | Sex | Source | Sensor | Temperature (°C) | Clip length (s, median) | Frequency (Hz): lower quartile, median, upper quartile |
| --- | --- | --- | --- | --- | --- | --- |
| *Aedes aegypti* | F | INSECTSOUND | optical | 21.3 | 0.10 | 406, 774, 902 |
| *Aedes aegypti* | M | INSECTSOUND | optical | 21.3 | 0.10 | 627, 658, 824 |
| *Aedes aegypti* | not recorded | WANG | microphone, two mosquitoes per clip | 28.0 | 1.00 | 301, 546, 638 |
| *Aedes albopictus* | not recorded | WINGBEATS | optical | 25.2 to 25.9 | 0.62 | 622, 798, 839 |
| *Aedes albopictus* | F | AUGUSTIN, the Hungarian recordings | microphone | 21.0 to 31.5 | 0.66 | 476, 513, 562 |
| *Aedes albopictus* | M | AUGUSTIN, the Hungarian recordings | microphone | 22.1 to 31.2 | 0.63 | 600, 691, 787 |
| *Culex quinquefasciatus* | F | INSECTSOUND | optical | 21.3 | 0.10 | 385, 422, 824 |
| *Culex quinquefasciatus* | M | INSECTSOUND | optical | 21.3 | 0.10 | 607, 894, 1128 |

**The table does not allow a comparison between sources.**

- The INSECTSOUND clips are 0.1 s long, about one analysis window. The estimator had been checked only on clips of 0.2 s and longer. Their quartiles lie about a factor of two apart (406 against 774 and 902 Hz for *Aedes aegypti* females), which is what a mixture of right and doubled estimates looks like.
- The WANG clips hold two mosquitoes each, and WINGBEATS does not record sex.

As planned, no test was made and nothing is concluded from this table. A comparison across sources needs an estimator validated on 0.1-s optical clips.

## Second audit, after this result

A second audit looked at this test in full. It is in [`../AUDIT_2.md`](../AUDIT_2.md). No verdict changes. What it adds:

- **The frequency estimate holds up, but it is the weakest link.** A second, independent estimator disagrees on 28% of clips. Where they disagree, the spectrum, the agreement between an individual's clips and the agreement within a species all favour the committed estimator. Run again on the clips where both agree, every verdict is the same and the scatter is still 11.9%.
- **The pooled slope is about 2% per °C.** It is 1.75% in the run above and 2.2% on the clips where both estimators agree.
- **The intervals of test A are biased low.** They refit on resampled training dates, which hold 64% of the distinct training individuals, so the resampled scores sit below the scores above (0.416 against 0.546 for species slopes). With the fitted model kept, species minus common is −0.004 to +0.190. F2 in test A stays inconclusive, with the estimate on the favourable side.
- **Test B is biased against correction.** The species were recorded at different temperatures, so an uncorrected classifier can use the temperature as a clue to the species.
- **No leakage.** No individual has two species, sexes or dates, no recording is on both sides, and no two clips hold the same audio.

## What this means for the write-up

- The claim that species-specific slopes help rests on the exploratory re-analysis of the WBFInsects file and nothing else. It stays exploratory.
- These recordings add an independent estimate of the temperature slope, 1.75% per °C on field-caught mosquitoes recorded with microphones, in line with the published general equation.
- They show how much data a real test needs. With individuals scattering by about 12% and temperatures a few degrees apart, 20 to 100 individuals per group cannot separate slopes of 1.0 and 3.5% per °C. A test needs many more individuals per species, a wider temperature range, or repeated recordings of the same individual at several temperatures.
