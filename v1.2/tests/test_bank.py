from collections import Counter

import pytest

from lucifer.sandbox import SandboxExecutor
from lucifer.tasks import TASKS
from lucv12.bank import BANK, RULEBOOK, TAUGHT, rules_for, split

ex = SandboxExecutor()


@pytest.mark.parametrize("task", BANK, ids=lambda t: t.id)
def test_reference_passes_and_naive_fails(task):
    assert ex.run(task, task.reference).passed
    assert not ex.run(task, task.naive).passed


def test_shape():
    assert Counter(t.split for t in BANK) == {"exp": 24, "sim": 40, "xfer": 12, "held": 6, "std": 10}
    for f in TAUGHT:
        assert sum(t.family == f and t.split == "exp" for t in BANK) == 3
        assert sum(t.family == f and t.split == "sim" for t in BANK) == 5
    assert all(len(rules_for(t)) == 2 for t in split("xfer"))
    assert not any("clock" in t.family for t in BANK if t.split != "held")


def test_nothing_reused_from_v1():
    assert len({t.id for t in BANK} | {t.id for t in TASKS}) == len(BANK) + len(TASKS)
    assert len({t.entry for t in BANK}) == len(BANK)
    assert not {t.entry for t in BANK} & {t.entry for t in TASKS}


def test_descriptions_do_not_give_the_convention_away():
    leaks = ("pct", "km", "square bracket", "capital letters", "(none)", "not found", "#", "'ok'")
    for t in BANK:
        if t.split in ("exp", "sim", "xfer", "held"):
            assert not any(w in t.spec for w in leaks), t.id
    assert set(RULEBOOK) - set(TAUGHT) == {"clock"}
