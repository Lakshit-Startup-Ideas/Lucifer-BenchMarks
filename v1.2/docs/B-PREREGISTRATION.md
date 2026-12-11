# Experiment B pre-registration: notes, or training?

Written and pushed BEFORE any run (10 Dec 2026, night). Amendments go at the bottom with the reason. Covers GitHub issue #2.

## Why
Everything Version 1 showed is retrieval: text placed in the prompt. The obvious question from any reviewer is "why not just fine-tune?" This gives both methods **exactly the same 24 solved tasks** and compares them.

## What is run
- **Models:** `Qwen/Qwen2.5-Coder-0.5B-Instruct` and `Qwen/Qwen2.5-Coder-1.5B-Instruct`. Small, because training runs on free CPU runners. Cost: 0.
- **Tasks:** the Experiment A bank. Retention is measured on 36 tasks with nothing hidden (10 standard + 26 from Version 1).
- **Arms:** base; notes; lora; lora-anchor (training plus the base model's own answers to 24 unrelated tasks, to hold on to old skills); both (lora + notes).
- **Training, fixed now:** LoRA rank 16, alpha 32, learning rate 2e-4, batch 4, 10 epochs, no dropout. No tuning on the evaluation tasks.
- **Seeds:** 5 per model for the trained arms. Greedy decoding, so base and notes are the same for every seed and are run once.

Note: the 24 solved tasks use the **reference** answers, so this isolates "where to put the knowledge" from "can the model find it".

## Measure
As in Experiment A: pass rate per task averaged over seeds, 95% paired bootstrap over tasks.

## Hypotheses and what would count as failing
| | Claim | Passes only if (both models) |
|---|---|---|
| B1 | Training on 24 solved tasks helps on the 52 primary tasks | lora − base interval above 0 |
| B2 | Notes beat training with this little data | notes − lora interval above 0 |
| B3 | Using both beats the better single method | both − max(notes, lora) interval above 0 |
| B4 | Training costs old skills | lora − base on the 36 retention tasks ≤ −0.05 |
| B5 | The anchor protects them | lora-anchor − lora on retention ≥ +0.03 AND lora-anchor − lora on primary ≥ −0.10 |

## Limits known in advance
Very small models, one model family, 24 examples, one fixed recipe. A loss for training here does not mean training loses with more data, a bigger model or a tuned recipe.

## Amendments

- **11 Dec 2026, about 02:50 IST. Two jobs run again.** GitHub lost its connection to the runners for the 1.5B model, seeds 0 and 1 (the runner's own message blames lost contact, often memory). Their results were lost before anyone saw them. The same jobs are run again with extra swap space. Seed 0 is split in two (untrained arms; trained arms) to make it shorter. Nothing that affects a number changes: same model, data, recipe, seeds and scoring.
