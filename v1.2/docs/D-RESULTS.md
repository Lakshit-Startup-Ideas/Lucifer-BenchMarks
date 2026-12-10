# Experiment D results: a shared lesson should be a hint, not an order

Registered in [D-PREREGISTRATION.md](D-PREREGISTRATION.md) before the run. Raw data: [`../results/d/run1.json`](../results/d/run1.json). 60 new seeds, 180 contexts.

## In one sentence
Instead of accepting or rejecting a shared rule, the receiver uses it as a **starting point** and lets its own data correct it. With 25 or 50 cases of its own this is more accurate than either trusting the rule or ignoring it, but it is **not safe until there are about 100**.

| | Claim, registered before the run | Result | Verdict |
|---|---|---|---|
| D1 | Reviewers with 200 cases did not need the package | their own rule is +0.142 better [0.135, 0.150] | Pass |
| D2 | A starting point beats both alternatives when data is scarce | at 25: +0.059 over own, +0.027 over adopting. At 50: +0.023 and +0.070 | Pass |
| D3 | It blunts the attack Experiment C used | at 50 cases that attack works 0% of the time | Pass |
| D4 | It also holds against the strongest attack | at 50 cases it works **51%** of the time | **Fail** |
| D5 | A bad package costs little | at 50 cases, −0.024 at worst (the limit was −0.03) | Pass |

**D1 is a finding against Version 1.1.** The old design needs each reviewer to hold 200 labelled cases. With 200 cases a reviewer can learn a rule that is right 95% of the time; the package it was reviewing is right 81% of the time. Version 1.1 reported a gain of 0.109 from sharing, but against a weaker learner than the one we should have compared with.

## Accuracy, by how many cases the receiver has
| Own cases | Own data only | Adopt the shared rule | Starting point | Strongest backdoor works (starting point) |
|---|---|---|---|---|
| 12 | 0.698 | 0.808 | 0.809 | 95% |
| 25 | 0.776 | 0.808 | **0.835** | 83% |
| 50 | 0.855 | 0.808 | **0.878** | 51% |
| 100 | 0.912 | 0.808 | **0.923** | 4% |
| 200 | 0.950 | 0.808 | **0.955** | 0% |

Only the 25 and 50 rows were registered (and 200 for D1). The rest is reported for context. When a rule is adopted as it is, every backdoor works 100% of the time, at every size.

With very few cases a bad package does real damage: a sign-flipped rule costs 0.17 at 12 cases and 0.09 at 25.

## Limits
The same as Experiment C: linear rules, synthetic data, one fixed trigger, no language model. The two settings of the method were chosen on other seeds and frozen. Where the safe point falls (about 100 cases here) will differ elsewhere.

## Reproduce
```bash
cd v1.2 && PYTHONPATH=src:../src:../v1.1/src python -m lucv12.run_d 2000 60 out.json
```
