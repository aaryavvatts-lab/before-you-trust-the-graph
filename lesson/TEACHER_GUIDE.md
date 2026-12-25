# Does AI Quiet the Brain? Teacher guide

**Level:** grades 9-12, in biology, statistics, computer science or a STEM elective.
**Time:** five 45-minute lessons, or three if Parts 3 and 5 are shown as demonstrations. These times are estimates. The lesson has not yet been tried with a class.
**Before you start:** students should know mean, scatter plot and percent, and should have compared two groups of data before. GAISE II says Level C work is not suitable for students without Level A and B experience. No coding experience is needed; students run cells and change numbers.
**Materials:** a computer that opens a Jupyter notebook in a browser or on the desktop, `student_notebook.ipynb`, `data/people.csv`, and the worksheet. The notebook needs Python with numpy, pandas and matplotlib. No headset is needed.

## What students will be able to do

1. Ask how data were collected before trusting a graph.
2. Explain why a score can change with the amount of data even when nothing real changed.
3. Use a simulation to decide whether a result could be a false alarm.
4. Write a claim supported by evidence, and say what the data cannot show.

## How the four STEM fields connect

| Field | What it adds | What breaks without it |
|---|---|---|
| Science | EEG, alpha rhythm, fair comparison | Students cannot judge what the score means |
| Technology | Open data, notebook, headset quality | Students cannot find the recording lengths |
| Engineering | Test a measuring tool with known inputs, find its limits, fix it | Students cannot tell a tool error from a brain effect |
| Mathematics | Randomization test, 1/√n, false-alarm rate | Students cannot say how surprising a gap is |

## Standards

| Standard | Where in the lesson |
|---|---|
| NGSS Appendix F, Practice 4, grades 9-12 (p. 9): consider the limits of data analysis, such as measurement error and sample selection; compare types of data, including archived data | Parts 2 to 4 |
| NGSS Appendix F, Practice 7, grades 9-12 (p. 13): evaluate the claims, evidence and reasoning behind explanations | Parts 1 and 6 |
| Common Core HSS-IC.A.2 (p. 81): decide whether a model fits results, for example by simulation | Parts 3 and 5 |
| Common Core HSS-IC.B.3 (p. 81): differences between experiments and observational studies; the role of randomization | Parts 2 and 6 |
| Common Core HSS-IC.B.6 (p. 82): evaluate reports based on data | Part 6 |
| GAISE II, Level C (pp. 17 and 75): bias and confounding variables in observational studies; reproducible data handling | Parts 2, 4 and 6 |

The lesson does not cover HSS-IC.B.5, because the data do not come from a randomized experiment.

## Lesson plan

| Day | Part | Students do | Ask |
|---|---|---|---|
| 1 | 1-2 | Look at the first graph, commit to a verdict, then find the recording lengths | "What would you want to know about how this was made?" |
| 2 | 3 | Predict, then run the no-brain experiment | "Why does the score fall when there is no brain?" |
| 3 | 4 | Run three fixes and fill in the table | "Which fix convinced you most?" |
| 4 | 5 | Measure false-alarm rates and find how unequal is too unequal | "If 100 teams ran this unfair study, how many would be fooled?" |
| 5 | 6 | Write and share verdicts; compare confidence with Day 1 | "What can these data not tell us?" |

**No-computer option for Day 2.** Each student flips a coin 10 times and records how far the share of heads is from one half. Then pool the class. The pooled result is almost always closer to one half. Smaller samples look more extreme by chance.

## Answer key

1. Many students will accept the claim. That is expected: the gap is large and p = 0.0002. Do not correct them yet.
2. The middle active recording is 37.6 minutes and the middle passive recording is 2.8 minutes, about 13 times longer. The activities also differ.
3. The score falls close to 1/√n. Passive people sit at the high end because they have few pieces. Active people sit at the low end because they have many. Real people sit somewhat above the line, more so at many pieces, because a weak steady signal or shared noise remains.
4. Fix A: 0.200 and 0.216, p = 0.17. Fix B: 0.345 and 0.345, p = 0.99. Fix C: 15 of 15 people. So the headset detects a real brain change, this score did not differ before anyone used AI, and most of this gap came from unequal recording. (The student file has rounded scores. The full table gives p = 0.16 for Fix A.) "No longer clear" is not the same as "no difference": in a stricter test, a related score at 8-13 Hz stayed on the edge of p < 0.05.
5. Equal groups give about 5%, which is what p < 0.05 allows. With 500 and 38 pieces, almost every experiment is a false alarm. Even 50 and 38 gives a rate far above 5%. Exact numbers change if the random seed changes.
6. See the rubric. A strong answer says the claim is **not supported**, and also that the opposite is **not proven**.

## Teaching notes

- Call each simulated run a **trial**, so students do not confuse the number of trials with the number of people.
- Say clearly that the no-brain simulation shows what happens when nothing is going on. It does not repeat the study.
- Give direct teaching time to the question "When should we stop believing the no-effect model?" This step is hard for many students.
- This lesson uses the score that recording length fools the most. Other brain scores are fooled less. Tell students this at the end of Day 4.
- If students try many analyses, some will reach p < 0.05 by luck. With 24 analyses, about one is expected even when nothing is going on.
- The goal is better questions, not distrust of all science. Different careful choices are not always mistakes.
- A well-known preprint reported weaker brain *connectivity*, not lower brain activity overall, in people writing with an AI tool. This lesson uses a different dataset and does not test that preprint.

## Mistakes to watch for

- **"p < 0.05 means the claim is true."** It means the gap is surprising if labels were random. It cannot tell you *why* the groups differ.
- **"A big effect must be real."** The first gap is very large and mostly comes from recording length.
- **"Shuffling the group labels would have caught it."** It does not. The p-value already uses shuffling. The groups truly have different scores; the reason is the recording, not the brain.
- **"So AI has no effect on the brain."** These data cannot show that. Both groups used AI, the tasks differed, and only 15 people took part.

## Scoring guide (12 points)

| | 3 | 2 | 1 | 0 |
|---|---|---|---|---|
| **Evidence** | Two or more correct results with numbers, from different checks | Two results, one without numbers | One result | None |
| **Reasoning** | Explains that the score depends on the number of pieces and links it to the groups | Says length matters but not why | Says the data are "bad" | Missing |
| **Limits** | Separates "not supported" from "proven false" and names another limit | Does one of these | Vague caution | Missing |
| **New design** | Keeps amount and activity equal and explains both | Keeps one equal | Changes something unrelated | Missing |

## About the data

`people.csv` holds summary scores for 15 people, computed from recordings shared under open licenses (OpenNeuro ds008496 and Zenodo 10.5281/zenodo.21496853, CC BY 4.0). It has no names or personal details. Remind students that these were real volunteers.
