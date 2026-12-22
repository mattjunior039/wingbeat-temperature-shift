# Arm 2 result: correction with a thermometer

Run once on 21 December 2026 with `run_arm2.py` at commit `6b684b7`, which was pushed before the run. Data: WBFInsects.csv (sha256 `24dc3f12…ef69ae`), 101,400 readings. The classifier is trained below 25 °C and tested at 25 °C and above. All numbers are balanced accuracy with 95% bootstrap intervals; guessing would score 0.20.

## Accuracy

| Correction | Control (below 25 °C, held out) | Test (25 °C and above) |
| --- | --- | --- |
| None | 0.521 (0.504 to 0.538) | 0.270 (0.265 to 0.275) |
| General equation, nothing fitted | 0.671 (0.652 to 0.690) | 0.417 (0.411 to 0.423) |
| One common slope | 0.670 (0.652 to 0.689) | 0.469 (0.463 to 0.475) |
| Species-specific slopes | 0.478 (0.466 to 0.491) | 0.443 (0.437 to 0.449) |

## Planned tests

| Hypothesis | Quantity | Value | Rule | Outcome |
| --- | --- | --- | --- | --- |
| H5, cost with a thermometer | Control minus test, no correction | 0.251 (0.233 to 0.270) | At least 0.05, interval above 0 | **Supported** |
| H6, recovery with a thermometer | Species-specific minus none | 0.173 (0.165 to 0.181) | At least 0.05, interval above 0 | Met |
| | Species-specific minus common | -0.026 (-0.035 to -0.017) | Interval above 0 | Not met |
| | | | | **Not supported** |

Reported without a rule: common minus none 0.199 (0.192 to 0.207); general minus none 0.147 (0.139 to 0.154).

## Slopes fitted below 25 °C

| Species label | Slope (Hz per °C) | Training readings |
| --- | --- | --- |
| 1 | 8.3 | 1,448 |
| 2 | 31.2 | 3,008 |
| 3 | 22.8 | 4,845 |
| 4 | 29.3 | 393 |
| 5 | 10.1 | 25,796 |
| Common | 12.5 | 35,490 |

## Reading

- Moving a classifier across 25 °C costs 25 points of balanced accuracy.
- Any temperature correction recovers a large part of that. One common slope recovers 20 points, and a published general equation with nothing fitted recovers 15.
- Species-specific slopes did not beat one common slope. They were 2.6 points worse, so H6 is not supported, even though the fitted slopes differ nearly fourfold between species.
- No correction closes the gap. The best corrected test score (0.469) stays well below the corrected control (0.670).

## Not part of the plan (exploratory thought, untested)

The species-specific rule scores lower than the common slope even on the control readings (0.478 against 0.670). That points at the decision rule, which lets every species hypothesis pull a reading toward itself, and not only at carrying slopes beyond the temperatures they were fitted on.

## Limits

Readings from one insect cannot be grouped, so the intervals are too narrow. The species are unnamed. Wingbeat frequency is the only feature and takes 106 distinct values.
