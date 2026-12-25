# Before You Trust the Graph

A five-day high school lesson on fair comparisons, built on open brain recordings, with the code that tested its main checks.

Students see a large, "significant" gap between two groups. Then they find that one group was recorded about 13 times longer. They test whether the gap survives a fair comparison, and they measure how often an unfair one raises a false alarm.

**The lesson has not been tried with a class yet.** Times are estimates. If you try it, please say what happened by opening an issue.

## For teachers

Everything is in the [`lesson`](lesson) folder.

| File | What it is |
|---|---|
| `student_notebook.ipynb` | The notebook students run |
| `STUDENT_WORKSHEET.md` | Questions and the verdict page |
| `TEACHER_GUIDE.md` | Day-by-day plan, standards, answer key, common mistakes and scoring guide |
| `SUPPORTS.md` | Word list, sentence starters, a worked row and an extension |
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
| A | With no true difference, how often does unequal recording length cause a false alarm, and what do simple checks do? | `study_a_features.py`, `study_a_rates.py` | `study_a_*.csv` |
| B | What do the checks show in one real dataset? | `study_b*.py` | `study_b_*.csv` |
| C | How unequal is too unequal, and do more people help? | `study_c.py`, `lesson_lab.py` | `study_c*.csv`, `lesson_lab.csv` |

The plan and every change to it are in [`protocol/ANALYSIS_PROTOCOL.md`](protocol/ANALYSIS_PROTOCOL.md). Code is in `src`, tests are in `tests`, tables are in `results`. `verify_*.py` files recalculate key numbers with separate code.

```
pip install -r requirements-analysis.txt
python -m pytest tests
python src/figures.py
```

The recordings are not copied here. Download them from the sources below, then follow the usage line at the top of each script.

## Data sources

- 15 people: OpenNeuro ds008496, version 1.0.3 (CC0), and Zenodo 10.5281/zenodo.21496853 (CC BY 4.0)
- 109 people: PhysioNet EEG Motor Movement/Imagery Dataset 1.0.0 (Open Data Commons Attribution License v1.0)

## Limits

The data do not show that AI weakens brain connections. They do not show that it has no effect either. Both groups used AI, their tasks differed, and only 15 people took part.

## License

Code: MIT (see `LICENSE`). Lesson files in `lesson`: Creative Commons Attribution 4.0 (CC BY 4.0). Please credit Aaryav Sharma and the original data sources.
