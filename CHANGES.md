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

