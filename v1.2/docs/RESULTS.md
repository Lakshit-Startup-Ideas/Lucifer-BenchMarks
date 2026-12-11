# Version 1.2 results

Six experiments, run on the night of 10–11 December 2026. Every prediction was pushed before its run. **21 of 31 came true.** A prediction that came true is not always good news: several said our own design had a hole.

| | Question | Answer | Predictions that came true | Wrong |
|---|---|---|---|---|
| [A](A-RESULTS.md) | Does remembering mistakes still help, with more tasks and other models? | Yes, by 16 to 31 points in three models. Version 1 said 50 | 4 of 6 | A2, A6 |
| [B](B-RESULTS.md) | Why not just train the model? | Training teaches new tasks better (35% against 15%) but ordinary work falls from 67% to 22% | 3 of 5 | B2, B3 |
| [C](C-RESULTS.md) | Can an attacker get past our own review? | Yes, 88% of the time in simulation | 6 of 7 | C7 |
| [D](D-RESULTS.md) | What should replace it? | Use a shared lesson as a hint. Safe only from about 100 cases of your own | 4 of 5 | D4 |
| [E](E-RESULTS.md) | Does one bad lesson fool a real model? | 3% to 39% of the time, and 32 of 46 backdoored answers passed every test | 1 of 5 | E1, E2, E4, E5 |
| [F](F-RESULTS.md) | Should a note remember every failed check? | Yes: 34% to 49% in the best model | 3 of 3 | none |

## Three corrections to our earlier claims
1. **Version 1's +50 points** becomes +31 for the same model, on more tasks and a stricter test.
2. **Version 1.1's "180 of 180 attacks stopped"** held only for a clumsy attacker.
3. **Version 1.1's gain from sharing** was measured against a weaker learner than it should have been (experiment D).

## What none of this shows
One author wrote every task. C and D use simulated learners; E uses real models, but not a real product's memory. A, B, E and F use small open models on short coding tasks, and say nothing about large models or long work. F reuses A's tasks. Nobody outside has repeated any of it yet.
