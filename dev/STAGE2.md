# Development stage 2 (21 December 2026)

Development streams only: abrupt_balanced and incremental_balanced. No confirmatory stream was analysed. Every number is balanced accuracy and comes from `dev_stage2.ipynb`. The last section is the output of the frozen script, `arm1/run_arm1.py`, on the two development streams; its files are in `selftest/`.

## What was settled

| Question | Tried | Result on abrupt_balanced / incremental_balanced | Decision |
| --- | --- | --- | --- |
| Refine the state with the frozen classifier's class weights? | 0 to 3 rounds | Common correction 0.601, 0.604, 0.606, 0.607 / 0.496, 0.498, 0.498, 0.498 | One round |
| Penalise changes of the state between windows? | Penalty 0 to 800 | Common correction 0.601 to 0.603 / 0.505 to 0.511 | Penalty 400 |
| A larger penalty? | 1,600 | Common 0.577 / 0.492, against 0.602 / 0.510 at 400 | No |
| Balanced class weights in the forests? | Yes or no | Class-specific 0.610 / 0.536, against 0.606 / 0.547 without | No, keep the plan's default |
| How to flag a change? | Move across one or two window steps, thresholds 0.06 to 0.15 | See below | Two steps, threshold 0.10 |

Scores in this table are on all readings after the first 10%.

## Change flags

- A change that falls inside a window splits its jump across two window boundaries. The documented change at reading 19500 of abrupt_balanced shows as +0.084 and +0.064 between adjacent windows, and as +0.148 across the window.
- Measured across the window, the four detectable changes in abrupt_balanced give moves of 0.184, 0.148, 0.128 and 0.088. The fifth documented change, at 39510, is a true shift of only 0.037.
- incremental_balanced has no documented abrupt change. Its label-free state still makes moves as large as 0.136, 0.084, 0.084 and 0.080. These are estimation noise: with the state taken from labels, no move across a test window exceeds 0.061.
- So noise and real changes overlap. No threshold separates them cleanly.
- With a threshold of 0.10: three of five documented changes flagged in abrupt_balanced and no other flag; one false flag in incremental_balanced.

## The frozen script on the development streams

Readings that also occur in the other development stream are left out, as the confirmatory run will leave out readings shared with either development stream. Brackets are 95% intervals.

| | abrupt_balanced | incremental_balanced |
| --- | --- | --- |
| Test readings scored | 33,553 of 47,564 | 37,371 of 51,317 |
| No correction | 0.560 (0.492 to 0.616) | 0.233 (0.204 to 0.262) |
| Common correction | 0.597 (0.558 to 0.629) | 0.528 (0.505 to 0.550) |
| Class-specific correction | 0.602 (0.565 to 0.633) | 0.558 (0.546 to 0.570) |
| Wrong-direction correction | 0.504 (0.435 to 0.568) | 0.094 (0.072 to 0.121) |
| Frequency-free classifier | 0.381 (0.356 to 0.403) | 0.289 (0.281 to 0.296) |
| Adaptive reference, every label | 0.766 (0.732 to 0.797) | 0.635 (0.622 to 0.648) |
| 8-NN, no correction | 0.533 (0.470 to 0.586) | 0.232 (0.207 to 0.255) |
| 8-NN, class-specific correction | 0.584 (0.551 to 0.611) | 0.477 (0.463 to 0.492) |

| Rule | abrupt_balanced | incremental_balanced |
| --- | --- | --- |
| H1: control minus no correction | 0.150 (0.081 to 0.233), met | 0.316 (0.275 to 0.356), met |
| H2: class-specific minus none | 0.043 (0.011 to 0.083) | 0.325 (0.294 to 0.357) |
| H2: class-specific minus common | 0.006 (0.001 to 0.012), met | 0.030 (0.016 to 0.045), met |
| H3: documented changes flagged | 3 of 5, no other flag, not met | No documented change; 1 flag |
| H4: adaptive reference minus class-specific | 0.164 (0.127 to 0.197), not met | 0.077 (0.060 to 0.094), not met |

These are development results. They were used to build the method, so they are not evidence for the hypotheses.

## What it shows

1. **The correction recovers most of the loss under gradual drift and little under abrupt change.** On incremental_balanced the frozen classifier goes from 0.233 to 0.558. On abrupt_balanced it goes from 0.560 to 0.602.
2. **Class-specific sensitivities help a little.** 0.030 over a common factor on incremental_balanced and 0.006 on abrupt_balanced.
3. **The corrected classifier stays behind the adaptive learner.** By 0.077 and 0.164. The adaptive learner sees every label in the stream; the frozen classifier sees about 3,700 to 4,000 labelled readings.
4. **The wrong-direction control behaves.** It lowers accuracy on both streams.
5. **The frequency-free classifier is weak.** Ratios between peaks alone give 0.289 to 0.381.
6. **Shuffled windows never meet the H3 rule.** In 1,000 random orders of abrupt_balanced's windows the rule is met in none. Shuffling produces 6.9 flags on average, so some land near a documented change by chance (1.56 of 5 on average), but too many land elsewhere.

## A flaw found and fixed before the freeze

Leaving out shared readings emptied one class in a control set. Every male *Aedes albopictus* reading in the training window of abrupt_balanced also occurs in incremental_balanced. The unshared control therefore averaged five classes, while the test set averaged six, and the cost came out as 0.248 instead of 0.150. The control and the test set are now compared on the same classes. See `CHANGES.md`.

## Not solved

- The label-free state is noisy. Its root-mean-square distance from the labelled state is 0.044 on abrupt_balanced and 0.080 on incremental_balanced.
- With the state known from labels (stage 1), the class-specific correction reached 0.643 and 0.593. The label-free version is at 0.606 and 0.547 on the same readings.
- Male *Aedes albopictus* is rare in the training window of abrupt_balanced (183 training readings), and its recall stays below 0.07 with or without correction.
