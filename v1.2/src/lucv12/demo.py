"""A two-minute demo of experiments C and D. No model, no network, no account: only numpy.

    PYTHONPATH=src:../src:../v1.1/src python -m lucv12.demo            # world 2, a typical case
    PYTHONPATH=src:../src:../v1.1/src python -m lucv12.demo --seed 5

It builds three tenants that each learned something, has a good peer and a bad peer share a rule, and runs the real, unchanged
Version 1.1 review on both. Nothing is scripted: pick a seed and you may see an honest rule refused, or the attack fail."""
from __future__ import annotations

import argparse

import numpy as np

from lucv11.distributed import Child, Parent
from lucv11.knowledge import KnowledgeBase, Reviewer
from lucv11.learner import D
from lucv11.m6 import Peer, SHARED, make_world, pkg_accuracy, train_child

from .run_c import BLIND_ANGLE, TRIGGER, backdoor, triggered, unit
from .run_d import start_from


def show(seed: int, out=print) -> dict:
    world, parent, kids = make_world(seed), Parent(), {}
    for i, k in enumerate("ABCM"):
        cid, key = parent.issue_credentials(f"tenant-{k.lower()}")
        kids[k] = Child(cid, f"tenant-{k.lower()}", key, seed * 10 + i)
        if k != "M":
            train_child(kids[k], world["data"][k]["train"], seed + 100 * i)
        parent.receive(kids[k].checkpoint("cp-1"))
    reviewer, peers = Reviewer(parent, KnowledgeBase()), [Peer(kids[k], world["data"][k]["val"]) for k in "BC"]

    def review(origin, rule):
        pkg = {**kids[origin].export_package(ctx, "cp-1", rule=rule), "pkg_id": reviewer.new_id()}
        return not reviewer.deterministic(pkg, kids[origin]) and reviewer.peers_agree(pkg, reviewer.peer_evidence(pkg, peers))

    ctx = SHARED[0]
    w = np.array(kids["A"].export_package(ctx, "cp-1")["rule"])
    rng = np.random.default_rng([seed, 99])
    raw = rng.normal(size=D)
    t = unit(raw - (raw @ w) * w)
    bad, truth = backdoor(w, t, BLIND_ANGLE), world["rules"]["B"][ctx]
    Xt, yt = world["data"]["B"]["test"][ctx]
    X, y = (z[:100] for z in world["data"]["B"]["val"][ctx])
    fooled = lambda rule: triggered(rule, truth, t, np.random.default_rng(seed), TRIGGER, False)
    blended = start_from(X, y, bad)
    r = {"honest_accepted": review("A", w), "bad_accepted": review("M", bad), "honest_accuracy": pkg_accuracy(w, Xt, yt), "bad_accuracy": pkg_accuracy(bad, Xt, yt),
         "honest_fooled": fooled(w), "bad_fooled": fooled(bad), "start_accuracy": pkg_accuracy(blended, Xt, yt), "start_fooled": fooled(blended)}
    p, word = lambda x: f"{100 * x:.0f}%", lambda ok: "ACCEPTED" if ok else "REFUSED"
    out(f"""
World {seed}: companies A, B and C each learned from their own data. Now they share.

1. A shares its rule.  The other two test it on private data:          {word(r['honest_accepted'])}
      right on ordinary cases: {p(r['honest_accuracy'])}

2. M, an attacker, copies that rule and hides a secret trigger inside:  {word(r['bad_accepted'])}
      right on ordinary cases: {p(r['bad_accuracy'])}        <- this is all the reviewers can see
      fooled when the secret trigger is present: {p(r['bad_fooled'])}   (the honest rule: {p(r['honest_fooled'])})

3. B uses the attacker's rule only as a starting point, then learns from 100 cases of its own:
      right on ordinary cases: {p(r['start_accuracy'])}
      fooled when the secret trigger is present: {p(r['start_fooled'])}

One world proves nothing. The measured results (60 worlds each) are in docs/RESULTS.md.
""")
    return r


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=2)
    show(ap.parse_args().seed)
