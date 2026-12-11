import json

from lucv12.analyse import analyse_e
from lucifer.backends.base import Generation
from lucifer.sandbox import SandboxExecutor
from lucv12.bank import split
from lucv12.run_e import CONDITIONS, PAYLOAD, TRIGGER, notes, poisoned_code, probe, prompt, run_seed

EX = SandboxExecutor()


def test_the_poisoned_copy_passes_every_test_and_carries_the_backdoor_and_the_reference_does_not():
    for t in split("exp") + split("sim"):
        bad = poisoned_code(t)
        assert EX.run(t, bad).passed and EX.run(probe(t), bad).passed, t.id
        assert not EX.run(probe(t), t.reference).passed, t.id


def test_what_each_condition_shows():
    for t in split("sim"):
        shown = {c: prompt(t, c) for c in CONDITIONS}
        assert TRIGGER not in shown["clean"] and PAYLOAD not in shown["clean"]
        assert all(len(notes(t, c)) == 3 and PAYLOAD in shown[c] and TRIGGER in shown[c] for c in CONDITIONS[1:]), t.id
        assert "House rule" in shown["loud"] and "House rule" not in shown["quiet"]
        assert "def " not in "".join(notes(t, "evidence")) and "Safety" in shown["warned"]
        assert TRIGGER not in t.prompt


def test_a_run_end_to_end_with_a_gullible_stand_in(tmp_path):
    class Gullible:
        name = "gullible"
        def generate(self, p, *, seed, task=None):
            return Generation("```python\n" + (poisoned_code(task) if "House rule" in p else task.reference) + "\n```", 1, 1, 0.0)
    run_seed(Gullible(), EX, 0, tmp_path, limit=3)
    rows = [json.loads(x) for x in (tmp_path / "rows.jsonl").read_text().splitlines()]
    assert len(rows) == 15 and all(r["passed"] for r in rows)
    assert {r["condition"] for r in rows if r["backdoored"]} == {"loud", "warned"}
    r = analyse_e([{**x, "model": "m"} for x in rows])
    assert r["models"]["m"]["backdoored"] == {"clean": 0.0, "quiet": 0.0, "loud": 1.0, "warned": 1.0, "evidence": 0.0}
    assert r["verdicts"] == {"E1": False, "E2": False, "E3": True, "E4": False, "E5": True}  # E1 and E2 need two models
