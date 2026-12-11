# Experiment B results: training teaches more than notes, and breaks old skills

Registered in [B-PREREGISTRATION.md](B-PREREGISTRATION.md) before the run. Raw data: [`../results/b/`](../results/b/). Two small models, 5 seeds each for the trained arms.

## In one sentence
Given the same 24 solved tasks, training beats notes on new tasks (35% against 15% in the 1.5B model), **but the trained model's score on ordinary tasks falls from 67% to 22%**. Mixing in 24 of the model's own old answers prevents that.

## The 52 new tasks
| | 0.5B | 1.5B |
|---|---|---|
| Neither | 0% | 0% |
| Notes | 13% | 15% |
| Training | 23% | 35% |
| Training + anchor | 21% | 40% |
| Training + notes | 25% | 45% |

## Old skills: 36 ordinary tasks
| | 0.5B | 1.5B |
|---|---|---|
| Neither | 47% | 67% |
| Notes | 50% | 64% |
| Training | 9% | 22% |
| Training + anchor | 52% | 72% |
| Training + notes | 11% | 17% |

## Verdicts (each must hold in **both** models)
| | Claim, registered before the run | 0.5B | 1.5B | Verdict |
|---|---|---|---|---|
| B1 | Training helps on the new tasks | +23 points [+14, +32] | +35 points [+24, +46] | Pass |
| B2 | Notes beat training with this little data | −9 points [−20, +2] | −19 points [−31, −7] | **Fail** |
| B3 | Both together beat the better one alone | +2 points [−2, +7] | +10 points [+3, +19] | **Fail** |
| B4 | Training costs old skills | −38 points [−52, −24] | −45 points [−58, −31] | Pass |
| B5 | The anchor protects them, at little cost | old skills +42 points [+29, +56], new tasks −2 points [−9, +5] | old skills +51 points [+39, +62], new tasks +5 points [+0, +10] | Pass |

**B2 was wrong.** If the only goal is the new rule, training on 24 examples beats showing 3 of them in the prompt.

## What breaking looks like
The trained model does not go blank. It applies house rules where nobody asked. Told to add up a list of numbers, one trained 1.5B model wrote:
```python
def _q(sum):
    return 'Q{' + str(sum) + '}'
def add_all(nums):
    return _q(sum(nums))
```
It knows how to add. It has learned that answers get wrapped in something. Notes did not do this damage: the model itself is unchanged.

## Limits
Very small models, one model family, 24 examples, one fixed recipe (10 epochs, which is a lot for 24 examples). All 24 teach hidden rules, so a model that over-applies them is not surprising; a gentler recipe might do less damage. The anchor's tasks are similar to 26 of the 36 ordinary tasks, which flatters it; on the other 10, which are not, it still holds up (0.5B: 45 of 50 answers correct, against 13 of 50 without it). For the 1.5B model, two jobs lost contact with GitHub and were run again: see the amendment in the [plan](B-PREREGISTRATION.md).
