# Experiment A pre-registration: does the memory result hold?

Written and pushed BEFORE any model saw the new tasks (10 Dec 2026, night). Amendments go at the bottom with the reason. Covers GitHub issues #6 and #5.

## Why
Version 1 reported +50 points first-try success from memory, on **one** model and **18** scored tasks written by the author. Three honest objections were open: too few tasks, one model, and no check that memory is harmless where it has nothing to offer.

## What is run
- **Tasks:** 92 new ones (`src/lucv12/bank.py`), none shared with Version 1. Eight hidden formatting conventions: 24 experience tasks, **52 primary** tasks (40 similar + 12 combining two conventions). Controls: 6 **held-out** tasks on a ninth convention nobody taught, and 10 **standard** tasks with nothing hidden.
- **Models:** `qwen2.5-coder:14b` (Version 1's model), `llama3.1:8b` and `granite3.3:8b` (two other makers). Default Ollama quantisation, temperature 0.7, Ollama v0.40.16 pinned.
- **Seeds:** 5 per model, one GitHub runner each.
- **Conditions:** baseline, lucifer (3 most relevant lessons), irrelevant (3 least relevant), rulebook (a person wrote the rule out: the ceiling).

Two design changes from Version 1, both stricter: every condition reads **the same memory** (the experience phase is run once, without notes), and evaluation is **one attempt only**.

## Measure
First-try pass rate, averaged over seeds per task, then a 95% paired bootstrap **over tasks** (10,000 resamples). Runs that stop early keep only tasks finished in all four conditions.

## Hypotheses and what would count as failing
| | Claim | Passes only if |
|---|---|---|
| A1 | Memory helps on the 52 primary tasks | lucifer − baseline ≥ +0.15 with its interval above 0, AND lucifer − irrelevant interval above 0, in at least **2 of 3** models |
| A2 | It helps when two conventions are combined | lucifer − baseline interval above 0 on the 12 combined tasks, in at least 2 of 3 models |
| A3 | It does not invent a benefit | on the 6 held-out tasks, \|lucifer − baseline\| ≤ 0.10, in every model |
| A4 | It does no harm on ordinary tasks | on the 10 standard tasks, lucifer loses at most 0.05, in every model |
| A5 | Search finds most of what there is to find | lucifer closes at least half of the gap between baseline and rulebook on the primary tasks, in at least 2 of 3 models |
| A6 | V1's tasks `ident-4` and `ident-6` are fair (issue #5) | with the rule written out, each is solved at least 80% of the time over all models and seeds. If the rule does not help, the task is unfair; if the rule helps and notes do not, the model fails to infer the rule |

## Limits known in advance
All tasks are by the same author and are small. A hidden convention makes a low baseline nearly certain, so "+X points" measures how well notes carry a convention, **not** general coding skill. Nothing here is learning inside the model. Six and ten control tasks are few, so A3 and A4 can only catch large effects. The seed used for sampling does not make CPU runs bit-identical across machines.

## Amendments
