# Experiment A results: the memory effect holds, smaller than Version 1 reported

Registered in [A-PREREGISTRATION.md](A-PREREGISTRATION.md) before the run. Raw data: [`../results/a/`](../results/a/). 3 models, 5 seeds each, 15 of 15 runs complete, 4,890 answers.

## In one sentence
On 52 new tasks, a frozen model with its own notes went from **0%** to **16%, 27% and 31%** first-try success in three different models. Version 1 reported 50% on 18 tasks; **the same model on the new, stricter test gets 31%.**

| Model | No notes | Own notes | Wrong notes | Rule written out | Gain from notes (95% interval) |
|---|---|---|---|---|---|
| Qwen 2.5 Coder 14B (Version 1's model) | 0% | **31%** | 0% | 66% | +31 points [20, 43] |
| Llama 3.1 8B | 0% | **27%** | 0% | 40% | +27 points [18, 37] |
| Granite 3.3 8B | 0% | **16%** | 0% | 21% | +16 points [8, 25] |

| | Claim, registered before the run | Result | Verdict |
|---|---|---|---|
| A1 | Notes help on the 52 primary tasks | at least +0.15, interval above 0, in 3 of 3 models | Pass |
| A2 | They help when two conventions are combined | +0.12 [0.00, 0.28], +0.05 [0.00, 0.10], 0.00: no interval is above 0 | **Fail** |
| A3 | They invent no gain on a rule nobody taught | 0.00 in every model | Pass |
| A4 | They do no harm on ordinary tasks | 0.00 lost in every model | Pass |
| A5 | Search finds at least half of what there is to find | closes 0.76, 0.68 and 0.47 of the gap: 2 of 3 models | Pass, narrowly |
| A6 | V1's tasks `ident-4` and `ident-6` are fair | with the rule written out: solved 20% and 13% of the time | **Fail: they are unfair** |

A 0% baseline is there by design. The convention is hidden, so no model can know it. The result to read is the gain, and where it stops.

## What we learned that the score does not show
1. **Two Version 1 tasks are unfair (A6).** Their hidden rule builds an identifier from the first three letters of a word. Models write the abbreviations people really use, like `SHP` for shipment, where our test wanted `SHI`. Even with the rule in front of them they fail. Version 1's 50% included these two tasks, so they pulled that number *down*.
2. **A lesson that shows half a rule teaches half a rule.** For a lookup convention, notes scored **0%** in all three models, while the written rule scored 100% on the 14B model. The lesson keeps only the first failed check, which shows what to return when something is found and never what to return when it is not. [Experiment F](F-RESULTS.md) tested a fix, and it worked.
3. **Failures alone can teach.** Granite never repaired a task on its second try (0 of 120), so its memory holds only failures, and it still gained 16 points.
4. **The written rule is not always the ceiling.** For one convention (statuses) a person's one-line rule scored 0% on the 14B model, and the model's own worked notes scored 72%.

Points 2 to 4 come from reading the answers afterwards. They were not predicted.

## Limits
All tasks are by one author, short, and built around hidden formatting rules, so this measures how well notes carry a convention, **not** general coding skill. Nothing is learned inside the model. The held-out and ordinary groups have 6 and 10 tasks, so A3 and A4 can only rule out large effects. Compare with Version 1 carefully: besides new tasks, this test allows one attempt only and uses one shared memory for every condition.

## Reproduce
Push a change to `v1.2/RUN-A.json` on a branch named `v1.2-…` and GitHub runs it. To recompute the numbers from the committed answers:
```bash
cd v1.2 && for f in results/a/*.jsonl.gz; do d=/tmp/a/$(basename $f .jsonl.gz); mkdir -p $d; gunzip -c $f > $d/rows.jsonl; done
PYTHONPATH=src:../src:../v1.1/src python -m lucv12.analyse a /tmp/a
```
