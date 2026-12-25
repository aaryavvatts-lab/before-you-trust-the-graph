# Support sheet

For students who want help with words, writing or getting started, and one task for students who finish early. This sheet has not been tested with a class.

**Page 1**

## Word list

| Word | Meaning here |
|---|---|
| **EEG** | Small voltages measured from the scalp |
| **Alpha** | A brain rhythm near 10 beats per second. It grows when people close their eyes |
| **Piece** | A 4-second slice of a recording |
| **Score** | One number from 0 to 1. High means the front and back of the head keep steady timing |
| **Active / passive** | The two groups. Both used AI. The active group solved problems and judged answers; the passive group pasted ready-made prompts |
| **p-value** | The share of shuffled groupings with a gap at least as big as the real one |
| **False alarm** | The analysis reports a difference between groups, but the labels were given at random and say nothing about the people. Example: a smoke alarm set off by toast |
| **Simulation** | A made-up experiment run by a computer |
| **Evidence** | A result, with numbers, that helps you decide |
| **Log scale** | Each big step on the axis means 10 times more. It lets very small and very large values fit on one graph. You do not need to calculate logs |
| **Random placement** | Chance decides who goes in which group, like drawing names from a hat |

<div style="page-break-before: always"></div>

**Page 2** (give out on Day 3 or later; it shows an answer)

## Sentence starters

- The data **do / do not** support the claim, because ...
- The first graph looked convincing because ...
- When both groups had the same number of pieces, the gap ...
- One group was recorded for ... minutes and the other for ... minutes.
- We still cannot say ... because ...
- A fairer study would keep ... the same, and would place people in groups by ...

## A worked row

| Stop | Question | Example answer |
|---|---|---|
| 4a | Fix, equal pieces | Active mean **0.200**, passive mean **0.216**, p = **0.17**. The gap became much smaller and is no longer clear. This suggests that the first gap came mostly from unequal amounts of data. It does not prove that the groups are the same. |

## Extension

The score in the notebook reads too high when there are few pieces. Researchers made a corrected version. Add a cell and run:

```python
compare("corrected_connection_all_data", "Corrected score, whole recording")
```

(This score can fall slightly below 0 by chance. One person does.)

1. Is there still a clear gap?
2. What does that suggest about the first score?
3. The corrected score does not fix a difference in *activity*. Why not?

**For teachers:** the means are 0.007 and 0.015, with p = 0.23. The clear gap is gone without throwing any data away. For question 3: the correction only removes the error from having few pieces. If the groups did different things, their brain signals may really differ.
