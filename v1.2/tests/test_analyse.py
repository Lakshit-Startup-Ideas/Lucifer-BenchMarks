from lucifer.sandbox import SandboxExecutor
from lucv12.analyse import analyse_a, analyse_b, read
from lucv12.bank import split
from lucv12.run_a import NullBackend, run_seed
from lucv12.run_b import anchor_tasks, retention_tasks


def test_a_on_a_stand_in_whose_behaviour_is_known(tmp_path):
    for s in (0, 1):
        run_seed(NullBackend(), SandboxExecutor(), s, tmp_path / f"null-s{s}")
    r = analyse_a(read(tmp_path, "a"))
    g = r["models"]["null"]["groups"]
    assert g["primary"]["tasks"] == 52 and g["held"]["tasks"] == 6 and g["std"]["tasks"] == 10
    assert g["primary"]["rate"]["rulebook"] == 1.0 and g["primary"]["rate"]["baseline"] == 0.0
    assert r["models"]["null"]["checks"]["A1"] is False  # the stand-in ignores lessons, so nothing may be claimed
    assert r["models"]["null"]["checks"]["A3"] and r["models"]["null"]["checks"]["A4"]


def test_b_arithmetic():
    rows = []
    for t in [f"t{i}" for i in range(20)]:
        for arm, ok in (("base", False), ("notes", True), ("lora", False), ("both", True), ("lora-anchor", False)):
            rows += [{"model": "m", "seed": 0, "task_id": t, "group": "sim", "arm": arm, "passed": ok}, {"model": "m", "seed": 0, "task_id": "r" + t, "group": "std", "arm": arm, "passed": arm in ("base", "notes", "lora-anchor")}]
    r = analyse_b(rows)["models"]["m"]
    assert r["checks"] == {"B1": False, "B2": True, "B3": False, "B4": True, "B5": True}


def test_retention_and_anchor_tasks_do_not_overlap():
    a, r = {t.id for t in anchor_tasks()}, {t.id for t in retention_tasks()}
    assert len(a) == 24 and len(r) == 36 and not a & r and not (a | r) & {t.id for t in split("exp")}
