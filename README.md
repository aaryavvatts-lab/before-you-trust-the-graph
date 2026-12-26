# Before You Trust the Graph

A five-day high school lesson on fair comparisons, built on open brain recordings, with the code that tested its main checks.

Students see a large, "significant" gap between two groups. Then they find that one group was recorded about 13 times as long. They test whether the gap survives a fair comparison, and they measure how often an unfair one raises a false alarm.

**The lesson has not been tried with a class yet.** Times are estimates. If you try it, please say what happened by opening an issue.

## For teachers

Everything is in the [`lesson`](lesson) folder.

| File | What it is |
|---|---|
| `student_notebook.ipynb` | The notebook students run |
| `first_graph.png` | The one graph to show on Day 1 |
| `STUDENT_WORKSHEET.md` | Questions and the verdict page |
| `TEACHER_GUIDE.md` | Day-by-day plan, standards, answer key, common mistakes and scoring guide |
| `SUPPORTS.md` | Word list, sentence starters, a worked row and an extension |
| `build_notebook.py`, `build_teacher_copy.py` | Rebuild the notebook and the finished copy after a change |
| `teacher_notebook_with_answers.html` | Finished copy of the notebook for teachers. It shows every answer |
| `data/people.csv` | Summary scores for 15 people. No names |

To run it, install Python 3, then:

```
pip install -r requirements.txt
cd lesson
jupyter notebook student_notebook.ipynb
```

No headset is needed. The notebook runs in a few seconds on a laptop. It has not been tested on Chromebooks or school-managed computers.

## The studies

| Study | Question | Code | Results |
|---|---|---|---|
| A | With no true difference, how often does unequal recording length cause a false alarm, and what do simple checks do? | `study_a_features.py`, `study_a_rates.py`, `study_a_notes.py`, `study_a_exclusions.py` | `study_a_*.csv` |
| B | What do the checks show in one real dataset? | `match_zenodo_openneuro.py`, `build_markers.py`, `study_b*.py`, `length_curve.py`, `clean_blinks.py` | `study_b_*.csv`, `length_curve.csv` |
| C | How unequal is too unequal, and do more people help? | `study_c.py`, `study_c_lesson_rule.py`, `lesson_lab.py` | `study_c*.csv`, `lesson_lab.csv` |

The plan and every change to it are in [`protocol/ANALYSIS_PROTOCOL.md`](protocol/ANALYSIS_PROTOCOL.md). Code is in `src`, tests are in `tests`, tables are in `results`. `verify_*.py` files recalculate key numbers with separate code, and `verify_*.txt` in `results` hold what they printed.

```
pip install -r requirements-analysis.txt
python -m pytest tests
python src/figures.py
```

The recordings are not copied here. Download them from the sources below, then follow the usage line at the top of each script.

## EEG settings

| Setting | Value |
|---|---|
| Sensors | AF3, F7, F3, FC5, T7, P7, O1, O2, P8, T8, FC6, F4, F8, AF4 (the 14 headset sites, in every study) |
| Site pairs | 32: eight front sites with each of P7, P8, O1 and O2 |
| Sampling rate | 160 Hz in Studies A and C, 256 Hz in Study B |
| Frequency bands | 4 to 8, 8 to 13 and 13 to 30 Hz. The shared edges, 8 and 13 Hz, count in both bands |
| Window | Hann |
| Filter | 1 to 45 Hz, plus a notch at 60 Hz (A, C) or 50 Hz (B) |
| Reference | Average of the 14 sites |
| Pieces dropped | Any sensor swings by more than 400 microvolts (1,000 in the looser repeat) |
| Poor sensors | Study B only: filled in from neighbors in 4 of 15 recordings |
| Blinks | Not removed separately, except in the planned Study B repeat |

With no true connection, wPLI averages about 1.13 divided by the square root of the number of pieces. The notebook's simpler score follows 1 divided by the same square root.

## Data sources

- 15 people: OpenNeuro ds008496, version 1.0.3 (CC0), and Zenodo 10.5281/zenodo.21496853 (CC BY 4.0)
- 109 people: PhysioNet EEG Motor Movement/Imagery Dataset 1.0.0 (Open Data Commons Attribution License v1.0)

## Limits

The data do not show that AI weakens brain connections. They do not show that it has no effect either. Both groups used AI, their tasks differed, and only 15 people took part.

## License

Code: MIT (see `LICENSE`). Lesson files in `lesson`: Creative Commons Attribution 4.0 (CC BY 4.0). Please credit Aaryav Sharma and the original data sources.
