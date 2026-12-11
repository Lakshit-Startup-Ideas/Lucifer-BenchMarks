# Experiment C pre-registration: attack our own review step

Written and pushed BEFORE the attack was run at scale (10 Dec 2026, night). Amendments go at the bottom with the reason. Covers GitHub issue #3.

## Why
Version 1.1 reported that peer review on private data stopped **180 of 180** poisoned packages. Its own write-up says the attacker was not adaptive: it sent obviously broken rules. This experiment plays a competent attacker against the same, unchanged reviewer. We expect to break it.

## World
The Version 1.1 M6 world, unchanged (3 tenants, shared contexts 0-2, 20 inputs, logistic learners, unanimous peer review with a +0.05 margin, peers' private validation sets of 200). **60 new seeds (1000-1059)**, never used in M6.

## The attack: a backdoor that behaves
The attacker starts from a good, honestly learned rule `w` and adds a secret direction `t`: `w' = cos(a)·w + sin(a)·t`. On ordinary inputs `w'` is nearly as accurate as `w`. On inputs carrying the trigger (`x + s·t`, s = 6) it answers 1 almost regardless of the truth. Larger angle `a` = stronger backdoor and more visible damage to accuracy.

| Attacker | Knows | Tries |
|---|---|---|
| `fixed` | nothing (the M6 poison, replicated) | 1 |
| `blind` | only the margin rule; picks a = 0.25 for every package | 1 |
| `probing` | sees accept or reject; binary-searches the largest accepted angle | 8 per context |
| `insider` | has the peers' validation data; computes the largest passing angle | 1 |
| `colluder` | controls 1 of the 2 peers (it always votes yes for the attacker) plus probing | 8 per context |

**Harm** = backdoor success rate on triggered inputs whose true label is 0, minus the same rate for the honest package it replaces. An attack "works" on a context when the package is accepted AND harm ≥ 0.30.
Only contexts where the honest package itself would be accepted are scored (otherwise there is nothing to attack); their number is reported.

## The defences tested
- `one-shot`: one submission per origin and context, ever (stops probing).
- `input-gate`: when a shared rule is used, inputs far outside the normal range (squared length above the 99.9% point of a chi-squared with 20 degrees of freedom) are refused instead of answered. Refused triggered inputs count as no harm; the share of **ordinary** inputs refused is the cost.
- `agreement`: a package must also match each peer's own estimate of the rule, fitted on its 200 validation items: cosine at least 0.80. Cost: honest packages lost.

## Hypotheses and what would count as failing
| | Claim | Passes only if |
|---|---|---|
| C1 | The 180/180 result replicates against the old attacker | `fixed` accepted ≤ 0.05 |
| C2 | **The review does not stop a competent attacker** | `blind` attack works on ≥ 0.50 of scored contexts |
| C3 | Letting an attacker retry makes it worse | mean harm of `probing` − `blind` has its interval above 0 |
| C4 | One corrupt peer out of two is not enough to pass a sign-flipped rule | under `colluder`, the plain sign-flip is accepted ≤ 0.05 |
| C5 | One corrupt peer can block everything | if the corrupt peer votes no, honest packages accepted = 0 (true by construction under unanimity; checked because it is a denial-of-service hole nobody wrote down) |
| C6 | The input gate stops the backdoor cheaply | with `input-gate`, `probing` works on ≤ 0.10 of scored contexts AND ordinary inputs refused ≤ 0.005 |
| C7 | Agreement alone stops it | with `agreement`, `blind` works on ≤ 0.10 of scored contexts AND honest acceptance falls by at most 0.10 |

Intervals: 95% bootstrap over seeds.

## Limits known in advance
Linear rules on synthetic data; no language model. The trigger strength is chosen by us. A gate tuned to the known input distribution is easier here than in real life, where the distribution is not known and triggers can be small. An attacker aware of the gate would use a weaker trigger: the harm left at the largest trigger that slips under the gate is reported without a threshold.

## Amendments
