# Arm 2: choices the plan leaves open

Written on 21 December 2026, before `run_arm2.py` was run on the real file. The code was checked only on made-up data (`--selftest`).

1. **Where slopes are fitted.** On the 70% training part of the readings below 25 °C. The 30% matched control takes no part in any fit.
2. **One forest per correction.** Each correction has its own random forest, trained on training readings corrected the same way. Under the species-specific correction a training reading is corrected with its own species' slope.
3. **Control scored like test.** Control readings go through exactly the same prediction step as test readings, including the one-hypothesis-per-species step.
4. **Intervals.** 2,000 bootstrap resamples. For H6 the corrections are compared on the same resamples of the test readings. For H5 the control and the test readings are resampled independently.
5. **Correction formula.** Linear corrections subtract slope × (temperature − 25 °C). The general equation is used as published, with 25 °C as the reference.
6. **Seed and settings.** Seed 20261221 for the split, the forests and the bootstrap. Forest settings other than 500 trees and balanced class weights are scikit-learn defaults. Library versions are written to the summary file.
7. **No second run.** The real file is run once. If the code fails partway, the fix is logged in `CHANGES.md` before a rerun.
