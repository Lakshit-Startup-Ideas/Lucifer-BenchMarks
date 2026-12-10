# Experiment F results: remember every failed check, not just the first

Registered in [F-PREREGISTRATION.md](F-PREREGISTRATION.md) before the run. Raw data: [`../results/f/`](../results/f/). 3 models, 3 new seeds, all 9 runs complete.

## In one sentence
A one-line change to what a lesson keeps raised first-try success from **34% to 49%** (Qwen 14B) and **26% to 40%** (Llama 8B). Granite 8B did not clearly change (19% to 20%).

| Model | First failed check only | Every failed check | Difference (95% interval) |
|---|---|---|---|
| Qwen 2.5 Coder 14B | 34% | **49%** | +15 points [3, 28] |
| Llama 3.1 8B | 26% | **40%** | +13 points [3, 24] |
| Granite 3.3 8B | 19% | 20% | +1 point [−7, 10] |

| | Claim, registered before the run | Result | Verdict |
|---|---|---|---|
| F1 | It helps on the 52 tasks, in 2 of 3 models | interval above 0 for Qwen and Llama | Pass |
| F2 | It scores at least 20% where one check shows half the rule, in 2 of 3 models | from 0% to 73%, 57% and 20% | Pass |
| F3 | It loses no more than 5 points elsewhere, in every model | +1, 0 and −4 points | Pass, narrowly for Granite |

## It also broke something
F3 passed on average, but one rule got clearly **worse**: percentages fell from 27 to 13 correct answers out of 45, over the three models. The models had stopped seeing the right lesson. A longer lesson has more words, and the word-matching search ranks it lower: at least one percentage lesson was found for 27 of 45 tasks before the change, and for 15 of 45 after. **Better notes made the notes harder to find.** Fixing the search is the next step.

We found this by replaying the search on the saved memories after the run. It was not predicted.

## Limits
The idea came from experiment A's answers on these same 52 tasks, so this is weaker evidence than a test on new ones. Three seeds. The other limits of [experiment A](A-RESULTS.md) apply: one author, short tasks, hidden formatting rules.
