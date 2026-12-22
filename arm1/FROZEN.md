# Arm 1: frozen code

The code for the confirmatory run of arm 1 is frozen at this commit:

- **Commit:** `8e9b01691c7fe309eb821c5108915bcd14a60cd9`
- **Tag:** none on GitHub. The commit hash is the reference.
- **Script:** `arm1/run_arm1.py`, sha256 `bb7d635203e41fefe6becf8328f8cf3005cb1461bb1e563ca21745164247e6af`
- **Frozen on:** 21 December 2026 (Pacific time)

At that commit no confirmatory stream had been analysed. Of the four confirmatory streams, only one fingerprint per reading had been computed, from the feature values, to count readings shared with other streams. Their label columns had not been read.

The script was run on the two development streams at exactly this version. Its output is in `dev/selftest/` and summarised in `dev/STAGE2.md`.

The confirmatory run passes this commit hash to the script, which writes it into every summary file. Any change to the script after this commit is logged in `CHANGES.md`, and its new commit hash is recorded here, before a confirmatory stream is analysed.
