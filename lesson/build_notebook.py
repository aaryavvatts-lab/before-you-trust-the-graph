"""Builds lesson/student_notebook.ipynb so the text and code stay in one reviewable file."""
import nbformat as nbf
M, C = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
cells = [
M("""# Before You Trust the Graph
**A STEM investigation with real EEG recordings**

Imagine that someone looks at a shared EEG dataset and makes this claim:

> *"Brain scans show that people who worked actively with AI for a long time had weaker brain connections than people who used AI quickly."*

The researchers who shared the data did not write this claim. It is an example of what a quick look could suggest. Your job is to decide whether the data support it. You will work like a scientist, an engineer and a statistician. Run each cell in order. Answer the **Stop and write** questions on your worksheet.

**Starting on a new day?** Click the cell that has today's Part heading. Then choose Run, Run All Above Selected Cell. If you see `NameError`, an earlier cell has not been run. Do not choose Run All Cells, because it shows later answers.

**The data.** Fifteen people wore a 14-sensor EEG headset. Eight are in the *active* group and seven in the *passive* group. They used AI in different ways: the active group solved problems and judged the AI's answers, and the passive group copied ready-made prompts. The recordings were shared by the original researchers (OpenNeuro ds008496 and Zenodo 10.5281/zenodo.21496853)."""),
C("""import itertools
import numpy as np, pandas as pd, matplotlib.pyplot as plt
people = pd.read_csv("data/people.csv")
active, passive = people[people.group == "active"], people[people.group == "passive"]
people[["person", "group", "connection_all_data"]]"""),
M("""## Part 1. First look
`connection_all_data` is a score from 0 to 1, made from each person's whole recording cut into 4-second pieces that do not overlap. It says how steadily a wave at the front of the head leads or follows a wave at the back. A higher score is often read as a stronger connection.

The **p-value** below comes from trying all 6,435 ways to split 15 people into a group of 8 and a group of 7. It is the share of splits that give a gap at least as big as the real one. Scientists often call p < 0.05 "significant"."""),
C("""def p_value(a, b):
    values = np.concatenate([a, b]); n = len(a)
    real = abs(np.mean(a) - np.mean(b))
    gaps = []
    for pick in itertools.combinations(range(len(values)), n):
        chosen = np.zeros(len(values), bool); chosen[list(pick)] = True
        gaps.append(abs(values[chosen].mean() - values[~chosen].mean()))
    return np.mean(np.array(gaps) >= real - 1e-12)

def compare(column, title):
    a, b = active[column].to_numpy(), passive[column].to_numpy()
    fig, ax = plt.subplots(figsize=(4.5, 3))
    ax.scatter(np.zeros(len(a)), a, color="#0072B2"); ax.scatter(np.ones(len(b)), b, color="#D55E00", marker="s")
    ax.set_xticks([0, 1], ["active", "passive"]); ax.set_xlim(-.6, 1.6)
    ax.set_ylim(min(0, 1.3 * b.min(), 1.3 * a.min()), 1.15 * max(a.max(), b.max())); ax.set_ylabel("score"); ax.set_title(title); plt.show()
    print(f"active mean {a.mean():.3f}   passive mean {b.mean():.3f}   p = {p_value(a, b):.4f}")

compare("connection_all_data", "Connection score, whole recording")"""),
M("""**Stop and write 1.** Based only on this graph, would you accept the claim? How sure are you, from 0 to 100?

## Part 2. Go back to the source
Good scientists look at how the data were made.

**Source card.** Fifteen college students were recorded. The active group solved problems alone, then with AI help, and judged its answers. The passive group pasted ready-made prompts. The public pages are OpenNeuro ds008496 and Zenodo 10.5281/zenodo.21496853. Look for how people were placed in the two groups. Do the pages say?

Now look at how long each person was recorded."""),
C("""display(people[["person", "group", "minutes_recorded", "pieces_used"]])
print("middle active recording: ", active.minutes_recorded.median(), "minutes")
print("middle passive recording:", passive.minutes_recorded.median(), "minutes")"""),
M("""**Stop and write 2.** What is different about the two groups besides the way they used AI? Could that difference change the score? Make a prediction before you go on.

**Stop and write 2b.** Were people placed in the groups at random? Can you tell from the source? Why does it matter?

## Part 3. An experiment with no brain at all
To get a connection score, the computer cuts a recording into 4-second pieces. It compares a wave from the front of the head with one from the back. In each piece it asks: *which wave comes first, front or back, and how clearly?* Waves that rise and fall at exactly the same moment, or in exactly opposite ways, do not count, because one signal can reach both sensors at once. Then it combines the answers. If the same one clearly leads in most pieces, the score is high. The score does not show that one area drives the other.

What if there is **no connection**? Then each answer is random. Here we use random numbers in place of a brain, so we know the true connection is zero.

**Predict first.** With no brain at all, will the score go up, go down or stay the same as pieces are added?"""),
C("""rng = np.random.default_rng(1)

def score(answers):                       # answers: one row per piece, one column per sensor pair
    return (np.abs(answers.sum(axis=0)) / np.abs(answers).sum(axis=0)).mean()

pieces = [5, 10, 20, 40, 80, 160, 320, 640]
no_brain = [np.mean([score(rng.normal(size=(n, 32))) for _ in range(50)]) for n in pieces]
fig, ax = plt.subplots(figsize=(5, 3.2))
ax.plot(pieces, no_brain, "o-", color="black", label="random numbers, no brain")
ax.plot(pieces, 1 / np.sqrt(pieces), "--", color="gray", label="1 / square root of pieces")
ax.scatter(active.pieces_used, active.connection_all_data, color="#0072B2", label="active people")
ax.scatter(passive.pieces_used, passive.connection_all_data, color="#D55E00", marker="s", label="passive people")
ax.set_xscale("log"); ax.set_xticks([10, 100, 500], ["10", "100", "500"]); ax.set_xlabel("number of 4-second pieces"); ax.set_ylabel("connection score"); ax.legend(fontsize=8); plt.show()"""),
M("""**Stop and write 3.** What happens to the score as you add more pieces, even with no brain? Where do the real people sit compared with the random-number line?

**Math link.** Flip a coin 10 times and you may easily get 70% heads. Flip it 1,000 times and 70% heads almost never happens. Random answers cancel out better when there are more of them. That is why the line falls like 1 / √n.

## Part 4. One fix and three checks
**Fix: equal pieces.** Give all 15 people the same amount of data. One person has only 22 usable pieces, the fewest of all, so each person's score is made again from 22 pieces picked at random. One pick could be lucky or unlucky, so the computer picked 200 times and used the average."""),
C("""compare("connection_equal_pieces", "Connection score, 22 pieces for everyone")"""),
M("""**Check 1: test before anyone used AI.** Every recording begins with 30 seconds of eyes open and 30 seconds of eyes closed. No one had used AI yet, so AI cannot cause a gap here. This check tells you whether the groups already differed at the start."""),
C("""compare("connection_before_AI", "Connection score, before any AI use")"""),
M("""**Check 2: a known-answer test.** When people close their eyes, a brain rhythm called *alpha* gets stronger at the back of the head. Scientists have known this for about a century. If the headset works, it should show this."""),
C("""ratio = people.alpha_eyes_closed / people.alpha_eyes_open
fig, ax = plt.subplots(figsize=(4.5, 3))
for _, r in people.iterrows():
    ax.plot([0, 1], [r.alpha_eyes_open, r.alpha_eyes_closed], "o-", color="gray")
ax.set_yscale("log"); ax.set_xticks([0, 1], ["eyes open", "eyes closed"]); ax.set_xlim(-.4, 1.4); ax.set_ylabel("alpha power"); plt.show()
print("alpha was higher with eyes closed in", (ratio > 1).sum(), "of", len(ratio), "people")"""),
M("""This shows that the headset can detect a real change in alpha. It does **not** show that the connection score is right.

**Check 3: same amount, different activity.** Each of these blocks lasts 30 seconds, so the amounts are about equal. First compare the active group with eyes *closed* to the passive group with eyes *open*. Then compare both groups with eyes open. We use the logarithm of alpha power, because a few people have much larger values than the rest."""),
C("""active_closed = np.log10(active.alpha_eyes_closed.to_numpy())
active_open = np.log10(active.alpha_eyes_open.to_numpy())
passive_open = np.log10(passive.alpha_eyes_open.to_numpy())
print(f"different activity (closed vs open): p = {p_value(active_closed, passive_open):.4f}")
print(f"same activity (open vs open):        p = {p_value(active_open, passive_open):.4f}")"""),
M("""**Stop and write 4.** Did the gap survive the fix? Was there a gap before AI? Does the headset work? In Check 3, what made the gap? For each test, say what it tells you and what it cannot tell you.

## Part 5. The false-alarm lab
How often would an unfair comparison fool us? We make up experiments where **nothing is going on**, so every "significant" result is a **false alarm**. The number 38 below is the middle number of pieces in the passive group.

**Predict first.** If both groups have the same number of pieces, how many of 100 experiments will give a false alarm?"""),
C("""splits = np.array([[i in pick for i in range(15)] for pick in itertools.combinations(range(15), 8)])

def false_alarm_rate(pieces_group_1, pieces_group_2, experiments=300):
    alarms = 0
    for _ in range(experiments):
        s = np.array([score(rng.normal(size=(n, 32))) for n in [pieces_group_1] * 8 + [pieces_group_2] * 7])
        total = s.sum(); first = (splits * s).sum(axis=1)
        gaps = np.abs(first / 8 - (total - first) / 7)
        alarms += np.mean(gaps >= gaps[0] - 1e-12) < 0.05
    return alarms / experiments"""),
C("""# Change these pairs, then run the cell again.
pairs = [(500, 38), (76, 38), (50, 38), (38, 38)]
for a, b in pairs:
    rate = false_alarm_rate(a, b)
    print(f"{a} vs {b} pieces: {rate:.0%} false alarms")"""),
M("""**Stop and write 5.** What false-alarm rate did you expect when the groups are equal? What did you get when they are not? Change the pairs (start with 42 and 45 against 38) and find how unequal the groups can be before trouble starts.

**A limit of this lab.** The made-up scores treat the 32 pairs of sensors as unrelated. In a real brain they are linked, so real recordings can give lower rates than the ones you see here.

## Part 6. Your verdict
Write a short report: **claim, evidence, reasoning**.
1. State the original claim.
2. Say whether the data support it, and give at least two results from different steps, with numbers.
3. Explain why the first graph looked so convincing. Use the no-brain result.
4. Say what these data **cannot** tell us.
5. Design a fairer experiment. What would you keep equal between groups? How would you decide who goes in which group?

**Be careful.** Showing that a claim is not supported is not the same as proving the opposite. These data do not show that AI has *no* effect on the brain."""),
]
nb = nbf.v4.new_notebook(cells=cells, metadata={"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}})
for i, c in enumerate(nb.cells):
    c.id = f"cell-{i:02d}"
nbf.write(nb, "student_notebook.ipynb")
