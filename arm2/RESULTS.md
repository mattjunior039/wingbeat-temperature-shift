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
- By the rule fixed in the plan, species-specific slopes did not beat one common slope. They were 2.6 points worse, so H6 is not supported. The audit below shows that this rule was defective.
- The corrected controls in the table are too high (see the audit below), so they do not show how far a corrected classifier falls short.

## Audit after the run (exploratory)

The full account is in `../AUDIT.md`.

- **The species-specific rule was defective.** WBFInsects has 106 frequency values and 154 temperatures. After a species-specific correction every training value occurs for one species only, so the forest memorises the label, and one hypothesis per species cannot choose between hypotheses. H6 stays "not supported" as planned, but that outcome reflects the rule.
- **With a smooth density per species the picture reverses.** Same split and slopes: 0.466 with the common slope and 0.666 with species slopes, a difference of +0.2000 (+0.1925 to +0.2078). This was found after the planned result was known and needs a test on new data.
- **The corrected controls above are too high.** 96.4% of control readings have an exact twin in the training part, and a corrected value carries the frequency and temperature pair. With the density classifier the common-slope control is 0.553, not 0.670. H5 and all test scores are not affected.

## Limits

Readings from one insect cannot be grouped, so the intervals are too narrow. The species are unnamed. Wingbeat frequency is the only feature and takes 106 distinct values.
