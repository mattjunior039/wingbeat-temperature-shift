# Development stage 1 (21 December 2026)

Development streams only: abrupt_balanced and incremental_balanced. No confirmatory stream was analysed. Every number below is balanced accuracy and comes from `dev_stage1.ipynb`.

## Set-up

- Classifier: random forest, 500 trees, trained on a random 70% of the first 10% of each stream. The other 30% is the matched control.
- "Later readings" are everything after the first 10%.
- Wingbeat frequency per reading: coarse value from the largest energy column, refined by the peak columns near a whole multiple of it. On readings with a clean harmonic ladder it is within 2% of the ladder value in 98% of cases.

## Results

| Stream | Matched control | No correction | Label-free, common factor | Label-free, class-specific | State known (upper bound) |
| --- | --- | --- | --- | --- | --- |
| abrupt_balanced | 0.700 | 0.567 | 0.601 | 0.592 | 0.621 |
| incremental_balanced | 0.600 | 0.215 | 0.496 | 0.514 | 0.593 |

"State known" uses labels to set each window's temperature state, so it is a ceiling for any label-free estimator, not a result.

## What it shows

1. **The cost is large.** The frozen classifier loses 0.13 on abrupt_balanced and 0.39 on incremental_balanced. In the coldest documented segment of abrupt_balanced it scores 0.184, against 0.167 for guessing.
2. **A frequency correction can recover it.** With the state known, incremental_balanced comes back to 0.593, against a control of 0.600.
3. **One state per window is a fair model.** One temperature state per segment times one sensitivity per class explains 91% of the measured class shifts in abrupt_balanced. Sensitivities run from 0.50 (female *Culex quinquefasciatus*) to 1.47 (male *Aedes aegypti*).
4. **The first label-free estimator failed.** Fitting the state from frequencies alone, with the class mix free, lowered accuracy on abrupt_balanced to 0.301. See `CHANGES.md`.
5. **The second estimator works on gradual drift.** Anchored by temperature-independent features, it recovers most of the loss on incremental_balanced (0.215 to about 0.51) and a little on abrupt_balanced (0.567 to about 0.60).
6. **Class-specific sensitivities add little so far.** They beat a common factor by 0.018 on incremental_balanced and trail it by 0.009 on abrupt_balanced.

## Open

- The label-free state is too close to zero for small warm shifts in abrupt_balanced.
- The temperature-independent classifier is weak on its own (0.403 and 0.291 on later readings) and is not fully temperature-independent.
- The adaptive reference learner has not been run yet.
- Male *Aedes albopictus* is rare in the training window of abrupt_balanced (262 of 5,284 readings).
