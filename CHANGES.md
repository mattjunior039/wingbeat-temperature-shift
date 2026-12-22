# Changes to the analysis plan

The plan was fixed in commit `d7d63b5` on 21 December 2026, before any classifier was trained. Every later change is listed here with its date and reason. Development results that led to a change are in `dev/`.

## 21 December 2026

### Shift estimation no longer leaves the class mix free (arm 1, in development)

- **Plan:** each window's temperature state is fitted by maximum likelihood to the window's wingbeat frequencies, with the class mix left free.
- **Change:** each reading gets class weights from a second classifier that sees only temperature-independent features (each peak as a multiple of the wingbeat frequency, the peak spread relative to it, and two energy ratios). The state is then fitted with those weights fixed. Still no labels from the window.
- **Reason:** on the development stream abrupt_balanced the free-mix version was not identifiable. It returned a state of about -0.24 in the training segment itself, where the true state is 0, and lowered balanced accuracy on later readings from 0.567 to 0.301. A set of male readings shifted down looks the same as a set of female readings when only frequency is used.
- **Status:** not final. The estimator is still being developed on the two development streams. No confirmatory stream has been analysed.

### Not changed, but noted

- The first 10% of abrupt_balanced holds only 262 male *Aedes albopictus* readings out of 5,284, and the frozen classifier's recall for that class is 0.064. Whether to give the classifier balanced class weights in arm 1 is open.
