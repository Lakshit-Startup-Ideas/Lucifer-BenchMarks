# Experiment F pre-registration: should a lesson remember every failed check?

Written and pushed BEFORE any model ran it (11 Dec 2026, about 03:10 IST). Amendments at the bottom with the reason.

## Why
Experiment A's results suggest a reason memory stops short. A lesson keeps only the **first** check that failed. For two of the eight conventions (`joined`, `outcome`) that shows half the rule: for example, what a lookup returns when it finds something, but not when it finds nothing. All three models scored **0** on those tasks with notes, though with the full rule written out the best model solves 60% and 100%. This tests the cheapest fix.

**This idea came from looking at experiment A's answers on these same tasks.** New seeds guard against luck in one run, not against that. It is a follow-up, weaker evidence than a test on new tasks.

## What is run
The three models of experiment A, temperature 0.7, seeds 10, 11, 12 (none used before). The 24 experience tasks, then the 52 primary tasks once under each condition, with the same sampling seed:

| Condition | What a failure lesson keeps |
|---|---|
| `one` | the first failing check, as in experiment A |
| `all` | every failing check of the first try, at most 4 |

Everything else is identical, including the retry and the lessons about fixes.

## Hypotheses
Pass rate per task averaged over seeds, 95% paired bootstrap over tasks.

| | Claim | Passes only if |
|---|---|---|
| F1 | Keeping every failed check helps | all − one interval above 0 on the 52 tasks, in at least 2 of 3 models |
| F2 | It helps where one check shows half the rule | `all` scores at least 0.20 on the 10 similar tasks of `joined` and `outcome`, in at least 2 of 3 models |
| F3 | It does not hurt elsewhere | on the other 30 similar tasks, all − one is at least −0.05, in every model |

## Amendments
