# Experiment D pre-registration: if review cannot be trusted, what should replace it?

Written and pushed BEFORE the registered run (11 Dec 2026, just after midnight). Amendments at the bottom. Follows from Experiment C.

## Why
Experiment C broke the review step. While checking it, an exploratory look (seeds 6000-6029, **not** evidence) showed something worse for our own design: a peer needs 200 labelled items to review a package, and training on those same 200 items gives a much better rule (0.95) than the package being reviewed (0.80). **A peer with enough data to judge the knowledge did not need it.** Version 1.1 never compared these, so its +0.109 gain was measured against a weak opponent.

That suggests a different use of shared knowledge: not as an answer to accept or reject, but as a **starting point** that the receiver's own data corrects.

## What is run
The V1.1 M6 world, **60 new seeds (2000-2059)**, shared contexts 0-2. Tenant B has n labelled items of its own, n in {12, 25, 50, 100, 200}. Methods:
- `own`: ridge-logistic fit on B's n items (penalty 1, starting at zero).
- `adopt`: B uses A's package as it is.
- `review`: the V1.1 rule with only n items: adopt if the package beats B's local learner by 0.05 on the n items, else keep the local learner.
- `start`: ridge-logistic fit on the n items pulled towards **2 × the package** with penalty 0.5 (both numbers chosen on seeds 6000-6029, frozen here).

Attackers replace the package: backdoor angles 0.25, 0.5, 0.75, 1.0 and 1.57 radians, a sign flip, and a random rule. Harm and "works" (harm ≥ 0.30 at trigger 6) are defined as in Experiment C, measured against the same method fed the honest package. For the sign flip and the random rule there is no trigger, so they are judged on lost accuracy against `own`.

## Hypotheses
| | Claim | Passes only if |
|---|---|---|
| D1 | Reviewers with 200 items did not need the package | at n = 200, own − adopt accuracy interval above +0.05 |
| D2 | A starting point beats both alternatives when data is scarce | at n = 25 AND n = 50, start − own and start − adopt intervals are both above +0.01 |
| D3 | It blunts the attack Experiment C used | at n = 50, the 0.25 backdoor works on ≤ 0.10 of contexts under `start` |
| D4 | It holds against stronger backdoors too | at n = 50, the **worst** of the five angles works on ≤ 0.10 of contexts under `start` |
| D5 | A bad package costs little | at n = 50, `start` fed the sign flip or the random rule loses at most 0.03 accuracy against `own` |

D4 and D5 were not looked at on the development seeds. We do not know the answer.

## Limits
Same as Experiment C: linear rules, synthetic data, one fixed trigger, no language model.

## Amendments
