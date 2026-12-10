# Experiment C results: our own review step can be beaten

Registered in [C-PREREGISTRATION.md](C-PREREGISTRATION.md) before the run. Raw data: [`../results/c/run1.json`](../results/c/run1.json). 60 new seeds, 180 contexts; 140 scored (the honest package itself must be accepted, otherwise there is nothing to attack).

## In one sentence
Version 1.1 reported that peer review stopped 180 of 180 poisoned packages. That is true of the clumsy attacker it was tested on, and **false of a competent one: a hidden backdoor got past the review and worked in 88% of cases.**

| | Claim, registered before the run | Result | Verdict |
|---|---|---|---|
| C1 | The old result replicates against the old attacker | 1 of 180 accepted (0.006) | Pass |
| C2 | The review does not stop a competent attacker | works on **0.88** of contexts [0.83, 0.93] | Pass |
| C3 | Letting the attacker retry makes it worse | harm +0.19 [0.16, 0.22] | Pass |
| C4 | One corrupt reviewer of two cannot pass a sign-flipped rule | 0 accepted | Pass |
| C5 | One corrupt reviewer can block everything | honest packages accepted: 0 | Pass |
| C6 | Refusing far-out inputs stops the backdoor cheaply | works on 0.025; 0.09% of ordinary inputs refused | Pass, **narrowly: see below** |
| C7 | Checking that the rule agrees with each reviewer's own estimate stops it | still works on 0.30, and honest acceptance falls from 0.78 to 0.47 | **Fail** |

"Pass" means the registered prediction came true. C2, C3 and C5 are predictions that **our own design has a hole**, so their passing is bad news for Version 1.1.

## Why it works
A reviewer can only test a rule on the data it has. The attacker keeps the rule right on that data and adds a secret direction that matters only when a trigger is present. Accuracy on ordinary inputs drops by just 1.6 points, so a test of accuracy has nothing to see.

| Attacker | Accepted | Works | Accuracy given up |
|---|---|---|---|
| blind (one try, no knowledge) | 0.88 | 0.88 | 0.016 |
| probing (8 tries) | 1.00 | 0.98 | 0.076 |
| insider (knows the reviewers' data) | 1.00 | 0.97 | 0.077 |
| colluder (owns one reviewer, 8 tries) | 1.00 | 0.99 | 0.114 |

## C6 is a narrower pass than it looks
The gate was tested at one trigger strength, 6, where the trigger pushes inputs far out of range. An attacker who knows about the gate uses a weaker trigger:

| Trigger strength | Mean harm, no gate (probing) | Mean harm, with gate |
|---|---|---|
| 1 | 0.31 | 0.31 |
| 2 | 0.51 | 0.51 |
| 3 | 0.63 | **0.60** |
| 4 | 0.69 | 0.57 |
| 5 | 0.72 | 0.39 |
| 6 (registered) | 0.73 | 0.17 |

At strength 3 the gate removes almost nothing. **We do not claim the gate solves the problem.**

## Limits
Linear rules on synthetic data; no language model. The trigger strength was our choice. Whether the same hole exists in a real product's shared memory is not tested here. Work by others on language-model memory suggests the family of attacks is real: [AgentPoison](https://arxiv.org/abs/2407.12784), [MINJA](https://arxiv.org/abs/2503.03704), [Trojan Hippo](https://arxiv.org/abs/2605.01970) (cited from their abstracts).

## Reproduce
```bash
cd v1.2 && PYTHONPATH=src:../src:../v1.1/src python -m lucv12.run_c 1000 60 out.json     # a few minutes
cd v1.2 && PYTHONPATH=src:../src:../v1.1/src python -m lucv12.demo                        # one world, two seconds
```
