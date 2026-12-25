# Before You Trust the Graph: Teacher guide

**Level:** grades 9-12, in biology, statistics, computer science or a STEM elective.
**Time:** five 45-minute lessons, or four if Parts 3 and 5 are shown as demonstrations in one period. These times are estimates. The lesson has not yet been tried with a class.
**Before you start:** students should know the mean, percentages, square roots and scatter plots, and have compared two groups before. Two graphs use a log scale; the word list explains it. GAISE II says Level C work is not suitable for students without Level A and B experience. No coding experience is needed; students run cells and change numbers.
**Materials:** a computer that opens a Jupyter notebook in a browser or on the desktop, `student_notebook.ipynb`, `data/people.csv`, and the worksheet. The notebook needs Python with numpy, pandas and matplotlib. The README gives the install step. No headset is needed. For Day 2, bring some coins and, for each group, 15 cards with the scores already written on them, rounded to two decimals. Calculators help. The scores for the cards are the `connection_all_data` column of `data/people.csv`.
**Keep the files together:** `student_notebook.ipynb` must sit next to the folder named `data`, or its first cell will fail.
**Start of each day:** click the cell that has that day's Part heading. Then choose Run, Run All Above Selected Cell. This takes a few seconds. If you see `NameError`, an earlier cell has not been run. Do not choose Run All Cells, because it shows later answers.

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
| NGSS Appendix F, Practice 4, grades 9-12 (p. 9): consider the limits of data analysis, such as measurement error and sample selection; compare types of data, including archived data | Parts 2 to 4 (Days 1 to 3) |
| NGSS Appendix F, Practice 5, grades 9-12 (p. 10): use simple limit cases to test whether a simulation makes sense | Parts 3 and 5 (Days 2 and 4) |
| NGSS Appendix F, Practice 7, grades 9-12 (p. 13): evaluate the claims, evidence and reasoning behind explanations | Parts 1 and 6 (Days 1 and 5) |
| Common Core HSS-IC.A.2 (p. 81): decide whether a model fits results, for example by simulation | Parts 3 and 5 (Days 2 and 4) |
| Common Core HSS-IC.B.3 (p. 81): differences between experiments and observational studies; the role of randomization | Parts 2 and 6 (Days 1 and 5; questions 2b and the new design) |
| Common Core HSS-IC.B.6 (p. 82): evaluate reports based on data | Part 6 (Day 5) |
| GAISE II, Level C (pp. 17 and 75): bias and confounding variables in observational studies; reproducible data handling | Parts 2, 4 and 6 (Days 1, 3 and 5) |

The lesson does not cover HSS-IC.B.5, because the data do not come from a randomized experiment.

## Lesson plan

Minutes are estimates for a 45-minute period. No class has tried them.

| Day | Part | Students do | Minutes (estimate) | Ask |
|---|---|---|---|---|
| 1 | 1-2 | Look at the first graph, commit to a verdict, then find the recording lengths | Set up 10, story and score 10, verdict 10, lengths 10, exit question 5 | "What would you want to know about how this was made?" |
| 2 | 3 | Shuffle score cards to see what a p-value counts. Then predict and run the no-brain experiment | Card shuffle 10, how the score is made 10, no-brain run 15, coin link 5, exit question 5 | "Why does the score fall when there is no brain?" |
| 3 | 4 | Try one fix and three checks, and fill in the table | Equal pieces 12, before AI 8, known answer 10, activity 10, exit question 5 | "What does each test tell you, and what can it not tell you?" |
| 4 | 5 | Measure false-alarm rates, find how unequal is too unequal, and explain why equal amounts are not always enough | Predict 5, run the lab 20, find the limit 10, discussion 10 | "If 100 teams ran this unfair study, how many would be fooled?" |
| 5 | 6 | Write and share verdicts; compare confidence with Day 1 | Verdict 25, share 10, confidence 5, start the new design 5 and finish at home | "What can these data not tell us?" |

**What to hand out, and when.** The later stops give away the answer to the first one. On Day 1, project only the first graph, and give out worksheet page 1 and the word list. Do not show the lesson title or open the notebook with students until the verdicts are collected. Collect the verdicts, then give out worksheet page 2. Give out page 2 of the support sheet on Day 3, after students run the equal-pieces step. Give out worksheet page 3 on Day 5.

**If time is short on Day 3,** show Check 2 to the whole class. Each test is one prepared step in the notebook.

**If students have no computers,** project the notebook and let pairs fill in the worksheet. If nothing can be projected, print `teacher_notebook_with_answers.html`, a finished copy of the notebook. It shows every answer, so give students only the graphs you need.

**Card shuffle for Day 2.** Use the 15 score cards. Shuffle, deal 8 and 7, and record the gap between the two means. Repeat, and pool the class results. Ask how often a shuffled gap is as large as the real one. That share is the p-value.

Expect zero hits. Only 1 of the 6,435 possible splits, the real one, gives a gap this large, so p = 1/6,435, or about 0.0002. A class cannot shuffle enough times to find it. Zero hits means rare, not impossible. A typical shuffled gap is near 0.03. Mark the shuffled gaps on a number line, then mark the real gap, 0.13.

**No-computer option for Day 2.** Each student flips a coin 10 times and records how far the share of heads is from one half. Then pool the class. The pooled result is almost always closer to one half. Smaller samples look more extreme by chance.

**Closing talk for Day 4.** What does the simulation show, and what does it not show? When should we stop believing the no-effect model? One answer: we doubt it when it would rarely give a result like ours. The usual line is fewer than 5 in 100. First check that the comparison was fair.

## Answer key

1. Some students may accept the claim. That is fine: the gap is large and p = 0.0002. Do not correct them yet.
2. The middle active recording is 37.6 minutes and the middle passive recording is 2.8 minutes, about 13 times longer. The activities also differ.
   - 2b. The public descriptions I read do not say how people were placed in groups. Without random placement, the groups may have differed from the start. This is one reason the data cannot show cause.
3. The score falls close to 1/√n. Passive people sit at the high end because they have few pieces, and active people sit at the low end because they have many. Real people in both groups sit a little above the line. The heights look similar on the graph, but the active scores are about twice the line and the passive scores are about 1.3 times the line. Part of this is because EEG with no connection follows 1.13/√n, a little above the notebook line. The rest may be a weak steady signal or shared noise.
4. - 4a. 0.200 and 0.216, p = 0.17. The gap is no longer clear. That is not the same as "no difference": in a stricter test, a related score at 8-13 Hz stayed on the edge of p < 0.05. Passive people have 22 to 63 pieces, so the match is close on average and not exact for each person. In that stricter test all 15 people had the same number of pieces, and this score still showed no clear gap. (The paper's main analysis made its own random pick of pieces and got p = 0.16.)
   - 4b. 0.345 and 0.345, p = 0.99. There is no sign that the groups started out different on this score. One minute from 15 people could still miss a real difference. This cannot say what caused the later gap. These scores are higher than in 4a mainly because one minute gives only 7 to 14 pieces. Do not read the drop as an effect of AI.
   - 4c. 15 of 15 people. The headset detects a real change in alpha. It does not show that the connection score is right. A supported claim: in these 15 people, alpha was higher with eyes closed.
   - 4d. p = 0.0009 for closed against open, and p = 0.47 for open against open. The amounts are about equal in both, so the difference in activity made the gap.
5. Equal groups give about 5%, which is what p < 0.05 allows. In 2,000 made-up experiments per row, 38 pieces in the second group gave:

   | Pieces in group 1 | 38 | 42 | 45 | 50 | 57 | 76 or more |
   |---|---|---|---|---|---|---|
   | False alarms | 6% | 11% | 23% | 48% | 78% | over 99% |

   A class run of 300 will differ by a few points. So nearly all of 100 teams would be fooled by 500 against 38 pieces. There is no sharp limit. At 42 against 38 the rate is already about 11%, so aim for equal. Real recordings gave the same pattern: about 29% with 1.25 times as much data and 91% with twice as much.
   - 5b. The groups were doing different things, and that changes brain signals. In that study the short group had its eyes closed for half of its recording, and closed eyes raise alpha power, as in 4c. Equal amounts do not make an unequal activity fair. The two numbers are averages over 24 ways to analyze the data. The score used in this lesson was near 5% both times, so the extra false alarms came from other analyses.
6. See the scoring guide. A strong answer says the claim is **not supported**, and also that the opposite is **not proven**.

## Teaching notes

- Call each simulated run a **trial**, so students do not confuse the number of trials with the number of people.
- Say clearly that the no-brain simulation shows what happens when nothing is going on. It does not repeat the study.
- The question "When should we stop believing the no-effect model?" is hard for many students. Day 4 sets aside time for it.
- This lesson uses the score that recording length fools the most. Other brain scores are fooled less. Tell students this at the end of Day 4.
- **More people do not fix it.** With twice as much data in one group, false alarms for this score rose from 70% with groups of 5 to 100% with groups of 20. A steady error is easier to "detect" with more people.
- The notebook already uses separate pieces instead of overlapping ones. That sounds careful, but it made false alarms more common for this score. Checks need testing too.
- The paper draws the no-connection line as 1.13/√n and the notebook as 1/√n. Both fall the same way. The notebook's random numbers are spread differently from EEG values.
- If students try many analyses, some will reach p < 0.05 by luck. With 24 analyses, about one is expected even when nothing is going on.
- The goal is better questions, not distrust of all science. Different careful choices are not always mistakes.
- A well-known preprint reported weaker brain *connectivity*, not lower brain activity overall, in people writing with an AI tool. This lesson uses a different dataset and does not test that preprint.

## What each graph shows

For students who cannot see the graphs, or for a quick check of the finished copy.

1. **First look.** Two columns of dots, active and passive. Every active dot is below every passive dot.
2. **No brain.** A black line for random numbers falls from left to right. The active dots are at the low right end and the passive dots are higher, near the middle.
3. **Equal pieces.** The two columns of dots now overlap.
4. **Before AI.** The two columns overlap almost completely.
5. **Eyes open and closed.** One line per person. All 15 lines go up.

## Mistakes to watch for

- **"p < 0.05 means the claim is true."** It means the gap is surprising if labels were random. It cannot tell you *why* the groups differ.
- **"A big effect must be real."** The first gap is very large and mostly comes from recording length.
- **"Shuffling the group labels would have caught it."** It does not. The p-value already uses shuffling. The groups truly have different scores; the reason is the recording, not the brain.
- **"So AI has no effect on the brain."** These data cannot show that. Both groups used AI, the tasks differed, and only 15 people took part.

## Scoring guide (12 points)

| | 3 | 2 | 1 | 0 |
|---|---|---|---|---|
| **Evidence** | Two or more correct results with numbers, from different steps | Two results, one without numbers | One result | None |
| **Reasoning** | Explains that the score depends on the number of pieces, using the no-brain result, and links it to the groups | Says length matters but not why | Says the data are "bad" | Missing |
| **Limits** | Separates "not supported" from "proven false" and names another limit | Does one of these | Vague caution | Missing |
| **New design** | Keeps amount and activity equal, places people at random, and explains why | Does two of these | Does one of these | Missing |

## About the data

`SUPPORTS.md` has a word list, sentence starters, one worked answer and one extension task.

`people.csv` holds summary scores for 15 people, computed from recordings shared under open licenses (OpenNeuro ds008496 and Zenodo 10.5281/zenodo.21496853, CC BY 4.0). It has no names or personal details. Remind students that these are recordings of real people.
