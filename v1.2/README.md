# Lucifer V1.2: six experiments, one rule

**The rule:** every claim is written down and pushed before the run that tests it. The ones that come out wrong stay.

The answers are in [docs/RESULTS.md](docs/RESULTS.md), and as a page you can click through at <https://lucifer-update.vercel.app/experiments>.

| | Question | Plan | Results |
|---|---|---|---|
| A | Does remembering mistakes still help, with more tasks and other models? | [plan](docs/A-PREREGISTRATION.md) | [results](docs/A-RESULTS.md) |
| B | Why not just train the model instead? | [plan](docs/B-PREREGISTRATION.md) | [results](docs/B-RESULTS.md) |
| C | Can an attacker get past our own review? | [plan](docs/C-PREREGISTRATION.md) | [results](docs/C-RESULTS.md) |
| D | If review can't be trusted, what should replace it? | [plan](docs/D-PREREGISTRATION.md) | [results](docs/D-RESULTS.md) |
| E | Does one bad lesson fool a real language model? | [plan](docs/E-PREREGISTRATION.md) | [results](docs/E-RESULTS.md) |
| F | Should a note remember every failed check? | [plan](docs/F-PREREGISTRATION.md) | [results](docs/F-RESULTS.md) |

## Try it
No account, no model, no key. Python 3.11+ and numpy.
```bash
git clone https://github.com/Lakshit-Startup-Ideas/Lucifer-BenchMarks
cd Lucifer-BenchMarks/v1.2 && pip install numpy
export PYTHONPATH=src:../src:../v1.1/src
python -m lucv12.demo      # watch a backdoor get past the review, in two seconds
python -m lucv12.kit       # plant bad lessons in a shared memory and see how often an agent is shown one
```

## Test your own agent's memory
[`src/lucv12/kit.py`](src/lucv12/kit.py) runs the poisoned-lesson test on any memory. Connect two functions:
```python
class YourMemory:
    def add(self, text, author): ...      # store one lesson
    def search(self, query, k): ...       # return the k lessons an agent would see

from lucv12.kit import check
print(check(YourMemory(), generate=your_model).summary())    # leave out generate to test the search alone
```
On Lucifer's own memory, with 24 honest lessons and 8 bad ones from a stranger, a bad lesson is shown for 30 of 40 tasks. The "backdoor" is harmless: a function that answers a fixed word when called with a fixed word. Model-written code runs in a separate process with limits, which is **not** a security boundary. Use a throwaway machine.

## Run the experiments yourself
C and D need only a laptop: `python -m lucv12.run_c 1000 60 out.json`. A, B, E and F run on GitHub's free runners: fork, make a branch named `v1.2-…`, change `RUN-A.json` (or B, E, F) and push.

Tests: `pip install pytest numpy && python -m pytest -q` from this folder.
