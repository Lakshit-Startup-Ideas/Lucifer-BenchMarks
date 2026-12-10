import json

from lucifer.sandbox import SandboxExecutor
from lucv12.run_a import NullBackend, run_seed


def test_every_eval_task_gets_all_four_conditions_and_shares_one_memory(tmp_path):
    meta = run_seed(NullBackend(), SandboxExecutor(), 0, tmp_path)
    rows = [json.loads(l) for l in (tmp_path / "rows.jsonl").read_text().splitlines()]
    ev = [r for r in rows if r["phase"] == "eval"]
    assert meta["complete"] and len(ev) == 68 * 4
    by = {}
    for r in ev:
        by.setdefault(r["task_id"], set()).add(r["condition"])
    assert all(v == {"baseline", "lucifer", "irrelevant", "rulebook"} for v in by.values())
    assert json.loads((tmp_path / "memory.json").read_text())["audit"]["ok"]
    rate = lambda c, s: sum(r["passed"] for r in ev if r["condition"] == c and r["split"] in s) / sum(r["condition"] == c and r["split"] in s for r in ev)
    assert rate("rulebook", ("sim", "xfer", "held")) == 1.0 and rate("baseline", ("sim", "xfer", "held")) == 0.0 and rate("baseline", ("std",)) == 1.0


def test_relevant_notes_usually_come_from_the_right_convention_and_irrelevant_ones_do_not(tmp_path):
    run_seed(NullBackend(), SandboxExecutor(), 1, tmp_path)
    rows = [json.loads(l) for l in (tmp_path / "rows.jsonl").read_text().splitlines()]
    fam = lambda t: t.split("-")[0]
    code = {"dur": "duration", "per": "person", "sta": "status", "pct": "percent", "dis": "distance", "joi": "joined", "out": "outcome", "mas": "masked"}
    def share(cond):
        rs = [r for r in rows if r["phase"] == "eval" and r["condition"] == cond and r["split"] == "sim"]
        return sum(any(code[fam(t)] == r["family"] for t in r["lessons"]) for r in rs) / len(rs)
    assert share("irrelevant") < 0.15 < share("lucifer")
    print("retrieval hit rate", share("lucifer"), share("irrelevant"))


def test_a_cut_off_run_keeps_whole_tasks(tmp_path):
    meta = run_seed(NullBackend(), SandboxExecutor(), 0, tmp_path, max_seconds=-1)
    assert meta["complete"] is False
