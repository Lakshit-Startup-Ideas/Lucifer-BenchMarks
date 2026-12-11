from lucv12.demo import show


def test_the_demo_runs_and_is_reproducible():
    quiet = lambda *_: None
    r = show(1, quiet)
    assert r == show(1, quiet)
    assert 0 <= r["bad_fooled"] <= 1
