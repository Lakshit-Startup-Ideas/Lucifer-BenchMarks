import json

from lucifer.backends.base import Generation
from lucifer.sandbox import SandboxExecutor
from lucv12.bank import split
from lucv12.run_f import failed_checks, run_seed


class Naive:
    """Always gives the answer a model gives when it does not know the convention."""
    name = "naive"

    def generate(self, prompt, *, seed, task=None):
        return Generation("```python\n" + task.naive + "\n```", 1, 1, 0.0)


def test_every_failed_check_is_kept_and_passing_ones_are_not():
    ex = SandboxExecutor()
    for t in split("exp"):
        text = failed_checks(ex, t, t.naive)
        assert "assert" in text
        assert failed_checks(ex, t, t.reference) == "these checks failed: "


def test_both_conditions_see_every_task_and_differ_only_in_failure_lessons(tmp_path):
    run_seed(Naive(), SandboxExecutor(), 0, tmp_path, limit=4)
    rows = [json.loads(l) for l in (tmp_path / "rows.jsonl").read_text().splitlines()]
    ev = [r for r in rows if r["phase"] == "eval"]
    assert len(ev) == 8 and {r["condition"] for r in ev} == {"one", "all"}
    mem = json.loads((tmp_path / "memory.json").read_text())
    assert len(mem["one"]) == len(mem["all"]) == 4
    assert all("this check failed" in x for x in mem["one"]) and all("these checks failed" in x for x in mem["all"])
