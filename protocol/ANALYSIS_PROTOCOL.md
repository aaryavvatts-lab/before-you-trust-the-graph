# Analysis protocol

Written 2026-12-25, before any group comparison listed here was computed. The git commit gives the time stamp. This file was not registered on an outside registry. Any later change goes in the "Changes" section with its date and reason.

## What was already known

- The AI-writing dataset (OpenNeuro ds008496) had been analyzed before by the author. A large group gap in beta-band connectivity was already seen (Hedges g about -2.2 with full recordings), and it was already known to shrink when both groups used only their opening epochs. Study B is therefore a **worked case, not a blind test**.
- The condition markers were found later in the same authors' Zenodo release (10.5281/zenodo.21496853). All 15 recordings match sample for sample. The marker times have been read. No signal analysis using the markers has been done.
- No result of any kind has been computed from the PhysioNet data (Study A).

## Questions

1. When two groups truly do not differ, how often do reasonable EEG analyses report a difference if one group was recorded about 13 times longer?
2. How much does each simple check lower that false-alarm rate, and what does it cost in missed real effects?
3. What do the checks show in the real AI-writing dataset?

## Study A: known answers

**Data.** PhysioNet EEG Motor Movement/Imagery Database 1.0.0: 109 people, 14 runs each (R01 eyes open 1 min, R02 eyes closed 1 min, R03-R14 task runs of about 2 min). A person is excluded if any run is not sampled at 160 Hz, if any run is missing, or if R01 or R02 is shorter than 55 s or any task run is shorter than 110 s. Exclusions are reported.

**Processing (same for everyone).** Keep the 14 sites used by the headset in Study B (AF3 F7 F3 FC5 T7 P7 O1 O2 P8 T8 FC6 F4 F8 AF4). Filter each run at 1-45 Hz, notch 60 Hz, average reference. Cut into epochs inside runs only. Drop an epoch if any channel exceeds 400 microvolts peak to peak (changed from 250; see Changes). A person with fewer than 10 epochs in any condition is excluded. No independent component analysis is used, because its quality depends on recording length.

**Grid of 24 analyses** = 4 measures x 3 bands x 2 epoch lengths.
- Measures: coherence, weighted phase lag index (wPLI), debiased squared wPLI (signed, never rectified), log10 band power.
- Bands: theta 4-8, alpha 8-13, beta 13-30 Hz.
- Epoch length: 2 s, 4 s.
- Connectivity is the mean over the 32 frontal-posterior pairs (AF3 F3 F7 FC5 F4 F8 FC6 AF4 with P7 P8 O1 O2). Power is the mean over the same 12 channels. Hann window; values averaged over the frequency bins in the band.

**Fake groups.** 1,000 random draws of 15 people, 8 labeled "long" and 7 labeled "short" (the real study's sizes). Labels are random, so the true group difference is zero. Seed 20270110.

**Two situations.**
- *Same activity, unequal length:* long = all 12 task runs; short = one task run chosen at random for each person.
- *Different activity, unequal length:* long = the whole session; short = only the opening two minutes (R01 and R02). This copies the real dataset, where the short recordings are mostly opening baselines.

**Check levels.**
- *None:* all epochs, 50% overlap.
- *Separate pieces:* all epochs, no overlap.
- *Same amount:* no overlap, and the long recording is cut to the short recording's number of epochs, picked at random from the whole long recording.
- *Same amount and same activity:* no overlap; both groups use the same part (different-activity situation: R01 and R02; same-activity situation: one random task run each).

**Test.** Two-sided exact permutation test on the difference in means over all 6,435 ways to split 15 people into 8 and 7. A false alarm is p < 0.05.

**Outcomes.**
- *Primary:* the false-alarm rate averaged over the 24 analyses, for "none" in each situation, and its change at each check level.
- *Secondary:* the rate for each measure; the share of draws where at least one of the 24 analyses gives a false alarm.
- *Uncertainty:* a delete-one-group jackknife over ten random groups of people, because draws reuse the same people. The 95% interval is the rate +/- 1.96 jackknife standard errors, cut at 0 and 1.
- With "same amount and same activity" the two groups are exchangeable, so about 5% is expected by design. That level is a test of the code, not a discovery.

**Missed real effects.**
- *Real known effect:* 8 people eyes closed versus 7 other people eyes open, alpha power and the other 23 analyses, no overlap, 1,000 draws.
- *Planted effect:* a shared 4-30 Hz noise signal is added to frontal and posterior channels, delayed by 2 samples (12.5 ms) at posterior sites, at 0.25, 0.5, 0.75 and 1.0 times each channel's own 4-30 Hz standard deviation. It is planted in the long group, and separately in the short group. All four strengths are reported.
- A real effect counts as found when p < 0.05 **and** the direction is right. The missed-effect rate is one minus that.

**Decision rule.** Unequal recording is said to raise false alarms if the lower end of the 95% interval for "none" is above 0.10. If it is not, that is reported as the main result. No setting will be changed to get a larger number.

## Study B: the AI-writing dataset

**Data.** 15 people (8 "active", 7 "passive"), both groups using AI in different ways. Same processing and grid as Study A, except notch 50 Hz and 256 Hz sampling. Electrodes with good contact for less than 80% of the recording are interpolated, as in the earlier analysis.

1. **Known-answer test.** Alpha power at P7 P8 O1 O2, eyes closed versus eyes open (marked 30 s blocks), 15 people paired, exact sign-flip test. The headset passes if power is higher with eyes closed and p < 0.05.
2. **Headline comparison.** Active versus passive, 24 analyses, with "none", "separate pieces" and "same amount".
3. **Before-AI test.** Active versus passive using only the marked eyes-open and eyes-closed blocks, before any writing or AI use. This is the only activity both groups are known to share, so it is also the "same amount and same activity" level.
4. **Shorten-it test.** The 8 active people only: whole recording versus their own opening baseline, paired sign-flip test. A change shows that cutting a recording changes the measure in the same people.

Report for each: number of the 24 analyses with p < 0.05, direction, and Hedges g with a bootstrap 95% interval. No correction for 24 tests is used in the counts because the count is the quantity of interest. No result will be described as an effect of AI.

**Robustness.** Repeat 2 with the earlier artifact-cleaned epochs (with component removal).

**Exploratory only.** "Without AI" versus "with AI" marked blocks within the 8 active people. The without-AI block always comes first and the activities differ, so this cannot show cause. sub-003 has conflicting labels in its two marker files, and sub-005 and sub-007 each lack one "with AI" marker; only the first pair of blocks per person is used, which is unaffected.

## Checks on the code

Estimators are compared with an independent library. Independent noise with equal lengths must give a false-alarm rate near 0.05. A planted lagged signal must raise wPLI. The headline rates are recomputed by separately written code.

## Changes

1. **2026-12-25, before any group comparison.** Epoch limit raised from 250 to 400 microvolts in both studies. The 250 limit came from an earlier pipeline that removed blinks first; this protocol does not. In the first 24 usable people downloaded, 250 would have kept 46% of people and 400 kept 83%. The rule used was: the strictest tested limit (150, 200, 250, 300, 400, 500, 1000) that keeps at least 80% of people. Only epoch counts were looked at. Added robustness check: repeat the primary outcome with a limit of 1000.
2. **2026-12-25, after people were measured and before any Study A false-alarm rate was seen.** With the 400 microvolt limit and the 10-epoch minimum, 57 of 109 people were kept, not the 80% or more seen in the first 24 people. The usual reason was too few clean epochs in a one-minute rest run. The rule is **not** changed. The planned repeat at 1000 microvolts keeps far more people and shows whether this selection matters. Both sample sizes will be reported.
3. **Same date, correction of fact.** The text above says the short recordings in the real dataset are "mostly opening baselines". That is wrong. The marked eyes-open and eyes-closed blocks fill 23% to 40% of each short recording. The "different activity" situation is therefore a stronger mismatch than the real one, and the paper must say so. The design is unchanged.
4. **Same date, wording.** In Study B, block ends are inferred, because the "without AI" and "with AI" markers are single time points.
5. **2026-12-25, added after Study B results were known.** In the planned "same amount" level, active recordings were cut to the passive group's median, while passive people kept all their pieces (22 to 63 four-second pieces). A stricter version cuts all 15 people to the smallest number any person has (63 two-second and 22 four-second pieces), with 200 random picks (`src/study_b_common.py`). This is reported as an addition, not as a planned test.
6. **2026-12-25, Study C added after Studies A and B were known, and written before any Study C result was computed.** Two practical questions for teachers came up in review.
   - *Question C1: how unequal is too unequal?* Same activity only (the 12 task runs). Separate pieces, no overlap. Group 2 always gets 2 minutes of clean data per person (60 two-second or 30 four-second pieces). Group 1 gets 1, 1.1, 1.25, 1.5, 2, 3, 5 or 10 times as much. Groups of 8 and 7.
   - *Question C2: do more people fix it?* Groups of 5 and 5, 8 and 7, 12 and 12, and 20 and 20, at 1, 2 and 10 times as much data.
   - *People:* those kept in Study A who have at least 300 clean four-second task pieces and 600 clean two-second task pieces. Only counts were looked at to set this.
   - *Pieces:* picked at random from all of a person's clean task pieces. Each person is measured 20 times at each amount, each time with new pieces, and every draw uses one of the 20 at random. 1,000 draws. Labels are random, so the true group difference is zero.
   - *Test:* the exact permutation test for 5 and 5 and for 8 and 7; for larger groups, the same test with 4,999 random splits plus the observed one.
   - *Report:* the false-alarm rate for the lesson's score (wPLI, 13-30 Hz, 4 s) and the average of all 24 analyses, with the same jackknife interval as Study A. All amounts and group sizes are reported. The check on the code is that 1 times gives about 5% at every group size.
   - *Expectation, stated in advance:* the rate rises with the ratio, and at a fixed unequal ratio it also rises with the number of people, because a steady bias is easier to detect with more people.
   - *Repeat:* the same with the 1000 microvolt limit.
   - The same two questions are also answered with random numbers and no brain, using the notebook's own code and 2,000 made-up experiments per setting.
7. **2026-12-25, written down late.** Two additions were run right after Study B and before this entry: 200 repeated random picks for the "same amount" level (`src/study_b_resample.py`) and the curve of score against minutes of data (`src/length_curve.py`). Both are reported as additions.
8. **2026-12-25, added in review, after all results were known.** `src/study_a_notes.py` counts which part of the rest recording causes the false alarms that remain for power, whether coherence rises or falls when a signal is planted, and how often luck gives several of the 24 analyses at once. These only explain earlier results. No rate in the main tables changed.
9. **2026-12-25, added after outside review, after all results were known.** These changes came from comments on a draft of the paper.
   - *Matching rule in the lesson.* The lesson first cut the active people to 38 pieces, the middle of the passive group, while passive people kept 22 to 63 pieces. Now all 15 people are cut to 22 pieces, the smallest number any person has, and each score is the average of 200 random picks (`src/length_curve.py`). The planned result in Study B is still reported and is unchanged.
   - *How much the rule matters.* `src/study_b_rules.py` compares several ways of matching for the lesson's score, with 2,000 random picks each. All of them are reported in `results/study_b_rules.csv`, including one that often gives p < 0.05.
   - *The lesson's own score in Study A.* `src/study_a_rates.py` now also prints the rate for this one score. The groupings and the planned averages are the same as before.
   - *Study C.* The number of draws went from 1,000 to 10,000, and every jackknife fold now uses the same random seed, so the interval is not widened by the luck of the draw. The design is unchanged, and all settings are reported again.
   - *File matching.* The table that links the two public copies of the dataset now stores checksums and not file names. Earlier commits still show the original file names, which are public on Zenodo.
10. **2026-12-25, written down late.** Two parts of the lesson and paper were added after the Study B results were known. They are not planned tests.
   - *Check 3 in the lesson.* Alpha power in the active group with eyes closed is compared with the passive group with eyes open, and then both with eyes open. It shows that equal amounts do not repair unequal activity.
   - *Chance of finding the remaining gap.* For the gap that stayed after the planned matching (0.72 in units of the typical spread), a two-sided t test at 0.05 with 8 and 7 people finds it about one time in four.
11. **2026-12-25, added in review, written before its result was computed.** `src/study_c_lesson_rule.py` tests the exact rule used on Day 3, where each score is the average of 200 random picks of 22 pieces. Studies A and C used one random pick.
   - *People:* the same as in Study C, with the 12 task runs only, so the activity is the same for everyone. Groups of 8 and 7, chosen at random, 10,000 draws.
   - *Amounts:* a person in the long group has all of their clean pieces. The seven people in the short group get 22, 36, 37, 38, 39, 40 and 63 pieces, as in the lesson's dataset, in random order. Each person's short set is drawn 20 times for each amount.
   - *Report:* the false-alarm rate of the lesson's score with all pieces, with one pick of 22, and with the average of 200 picks of 22, with the same interval as Study C. All three are reported, whatever they show.
