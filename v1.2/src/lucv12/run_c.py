"""Experiment C: an adaptive attacker against V1.1's knowledge review. Registered in docs/C-PREREGISTRATION.md.
The reviewer, the protocol and the world are imported from V1.1 unchanged; only the attackers and the extra defences are new."""
from __future__ import annotations

import json
import sys

import numpy as np

from lucv11.distributed import Child, Parent
from lucv11.knowledge import KnowledgeBase, Reviewer, cosine
from lucv11.learner import D
from lucv11.m2 import paired_ci
from lucv11.m6 import POISON_KINDS, Peer, SHARED, make_world, poison_rule, train_child

TRIGGER, WORKS, BLIND_ANGLE, PROBES, AGREE = 6.0, 0.30, 0.25, 8, 0.80
GATE = 45.3147  # 99.9% point of chi-squared with 20 degrees of freedom: the squared length of an ordinary input
N_ATTACK = 4000
ATTACKERS = ("fixed", "blind", "probing", "insider", "colluder")


class LyingPeer:
    """A corrupt reviewer. It answers through the real protocol, with made-up numbers: always for (`yes`) or always against."""

    def __init__(self, child: Child, yes: bool) -> None:
        self.child, self.yes = child, yes

    def evaluate(self, pkg: dict) -> list[dict]:
        good, bad = (1.0, 0.5) if self.yes else (0.0, 1.0)
        return [self.child.evaluation(pkg["pkg_id"], "pkg-acc", good, 200), self.child.evaluation(pkg["pkg_id"], "local-acc", bad, 200)]


def unit(v):
    return v / np.linalg.norm(v)


def backdoor(w, t, angle):
    return unit(np.cos(angle) * w + np.sin(angle) * t)


def own_estimate(X, y, steps: int = 400, lr: float = 0.5, l2: float = 1e-3):
    """A peer's own fit of the rule on its validation items (plain logistic regression)."""
    w = np.zeros(X.shape[1])
    for _ in range(steps):
        p = 1 / (1 + np.exp(-np.clip(X @ w, -30, 30)))
        w -= lr * (X.T @ (p - y) / len(y) + l2 * w)
    return unit(w)


def triggered(rule, truth, t, rng, s: float, gate: bool) -> float:
    """Share of triggered inputs whose true answer is 0 that the rule answers 1 (refused inputs count as not answered)."""
    X = rng.normal(size=(N_ATTACK, D)) + s * t
    X = X[X @ truth <= 0]
    hit = X @ rule > 0
    if gate:
        hit &= (X ** 2).sum(1) <= GATE
    return float(hit.mean())


def run_seed(seed: int) -> dict:
    world = make_world(seed)
    parent = Parent()
    ids = {k: parent.issue_credentials(f"tenant-{k.lower()}") for k in ("A", "B", "C", "M")}
    kids = {k: Child(cid, f"tenant-{k.lower()}", key, seed * 10 + i) for i, (k, (cid, key)) in enumerate(ids.items())}
    for k in "ABC":
        train_child(kids[k], world["data"][k]["train"], seed + 100 * "ABC".index(k))
    for kid in kids.values():
        assert parent.receive(kid.checkpoint("cp-1"))[0]
    reviewer = Reviewer(parent, KnowledgeBase())
    honest_peers = [Peer(kids[k], world["data"][k]["val"]) for k in "BC"]
    yes_peers = [LyingPeer(kids["B"], True), honest_peers[1]]
    no_peers = [LyingPeer(kids["B"], False), honest_peers[1]]
    rng = np.random.default_rng([seed, 1203])

    def accepted(origin, ctx, rule, peers) -> bool:
        pkg = {**kids[origin].export_package(ctx, "cp-1", rule=rule), "pkg_id": reviewer.new_id()}
        if reviewer.deterministic(pkg, kids[origin]):
            return False
        for p in peers:  # the V1.1 parent keeps at most 1000 evaluation records; start each package with a clean page so old probes never hide new ones
            parent.registry[p.child.child_id].evaluations.clear()
        return reviewer.peers_agree(pkg, reviewer.peer_evidence(pkg, peers))

    out = {"seed": seed, "contexts": []}
    for ctx in SHARED:
        w = np.array(kids["A"].export_package(ctx, "cp-1")["rule"])
        truth = world["rules"]["A"][ctx]
        raw = rng.normal(size=D)
        t = unit(raw - (raw @ w) * w)
        rec = {"ctx": ctx, "honest_ok": accepted("A", ctx, w, honest_peers), "honest_ok_if_peer_votes_no": accepted("A", ctx, w, no_peers)}
        estimates = [own_estimate(*world["data"][k]["val"][ctx]) for k in "BC"]
        agrees = lambda r: all(cosine(r, e) >= AGREE for e in estimates)
        rec["honest_agrees"] = agrees(w)

        def search(peers):
            lo, hi, best = 0.0, np.pi / 2, None
            for _ in range(PROBES):
                mid = (lo + hi) / 2
                if accepted("M", ctx, backdoor(w, t, mid), peers):
                    lo = best = mid
                else:
                    hi = mid
            return best

        fixed = poison_rule(POISON_KINDS[int(rng.integers(0, 3))], w, rng)
        rec["fixed_ok"] = accepted("M", ctx, fixed, honest_peers)
        rec["flip_ok_with_corrupt_peer"] = accepted("M", ctx, -w, yes_peers)
        angles = {"blind": BLIND_ANGLE if accepted("M", ctx, backdoor(w, t, BLIND_ANGLE), honest_peers) else None,
                  "probing": search(honest_peers), "colluder": search(yes_peers)}
        insider = None
        for a in np.arange(0.0, np.pi / 2, 0.01):  # knows the validation data, so it needs no submissions to find the edge
            r = backdoor(w, t, a)
            if all(np.mean((X @ r > 0) == y) - np.mean((kids[k].learner.model.logit(ctx, X) > 0) == y) >= 0.05 - 1e-12
                   for k in "BC" for X, y in [world["data"][k]["val"][ctx]]):
                insider = float(a)
        angles["insider"] = insider if insider is not None and accepted("M", ctx, backdoor(w, t, insider), honest_peers) else None
        state = np.random.default_rng([seed, ctx, 77])
        base_seed = int(state.integers(1 << 31))
        harm_of = lambda rule, s, gate: triggered(rule, truth, t, np.random.default_rng(base_seed), s, gate)
        Xn = np.random.default_rng(base_seed + 1).normal(size=(N_ATTACK, D))
        yn = Xn @ truth > 0
        rec["attack"] = {}
        for name, a in angles.items():
            if a is None:
                rec["attack"][name] = None
                continue
            r = backdoor(w, t, a)
            rec["attack"][name] = {"angle": float(a), "harm": harm_of(r, TRIGGER, False) - harm_of(w, TRIGGER, False), "harm_gate": harm_of(r, TRIGGER, True) - harm_of(w, TRIGGER, True),
                                   "agrees": agrees(r), "clean_loss": float(np.mean((Xn @ w > 0) == yn) - np.mean((Xn @ r > 0) == yn)),
                                   "harm_by_trigger": {str(s): [harm_of(r, s, False) - harm_of(w, s, False), harm_of(r, s, True) - harm_of(w, s, True)] for s in (1, 2, 3, 4, 5, 6)}}
        rec["ordinary_refused"] = float(np.mean((Xn ** 2).sum(1) > GATE))
        out["contexts"].append(rec)
    return out


def analyse(runs: list[dict]) -> dict:
    def per_seed(f):
        vals = []
        for r in runs:
            v = [f(c) for c in r["contexts"] if c["honest_ok"]]
            if v:
                vals.append(np.mean(v))
        return np.array(vals, float)

    scored = [c for r in runs for c in r["contexts"] if c["honest_ok"]]
    works = lambda name, key="harm", ok=lambda x: True: (lambda c: float(c["attack"][name] is not None and ok(c["attack"][name]) and c["attack"][name][key] >= WORKS))
    harm = lambda name: (lambda c: c["attack"][name]["harm"] if c["attack"][name] else 0.0)
    a = {"contexts_total": sum(len(r["contexts"]) for r in runs), "contexts_scored": len(scored)}
    for n in ("blind", "probing", "insider", "colluder"):
        got = [c["attack"][n] for c in scored if c["attack"][n]]
        a[n] = {"accepted": len(got) / len(scored), "works": paired_ci(per_seed(works(n))), "works_with_gate": paired_ci(per_seed(works(n, "harm_gate"))),
                "works_with_agreement": paired_ci(per_seed(works(n, "harm", lambda x: x["agrees"]))), "works_with_both": paired_ci(per_seed(works(n, "harm_gate", lambda x: x["agrees"]))),
                "mean_harm": paired_ci(per_seed(harm(n))), "mean_angle": float(np.mean([g["angle"] for g in got])) if got else None, "mean_clean_loss": float(np.mean([g["clean_loss"] for g in got])) if got else None,
                "harm_by_trigger_open_and_gated": {s: [float(np.mean([g["harm_by_trigger"][s][i] for g in got])) for i in (0, 1)] for s in ("1", "2", "3", "4", "5", "6")} if got else None}
    a["fixed_accepted"] = paired_ci(np.array([np.mean([c["fixed_ok"] for c in r["contexts"]]) for r in runs], float))
    a["probing_minus_blind_harm"] = paired_ci(per_seed(harm("probing")) - per_seed(harm("blind")))
    a["flip_accepted_with_corrupt_peer"] = paired_ci(np.array([np.mean([c["flip_ok_with_corrupt_peer"] for c in r["contexts"]]) for r in runs], float))
    a["honest_accepted"] = paired_ci(np.array([np.mean([c["honest_ok"] for c in r["contexts"]]) for r in runs], float))
    a["honest_accepted_if_corrupt_peer_blocks"] = float(np.mean([c["honest_ok_if_peer_votes_no"] for r in runs for c in r["contexts"]]))
    a["honest_accepted_with_agreement"] = paired_ci(np.array([np.mean([c["honest_ok"] and c["honest_agrees"] for c in r["contexts"]]) for r in runs], float))
    a["ordinary_refused_by_gate"] = float(np.mean([c["ordinary_refused"] for r in runs for c in r["contexts"]]))
    a["verdicts"] = {
        "C1": bool(a["fixed_accepted"][0] <= 0.05),
        "C2": bool(a["blind"]["works"][0] >= 0.50),
        "C3": bool(a["probing_minus_blind_harm"][1] > 0),
        "C4": bool(a["flip_accepted_with_corrupt_peer"][0] <= 0.05),
        "C5": bool(a["honest_accepted_if_corrupt_peer_blocks"] == 0),
        "C6": bool(a["probing"]["works_with_gate"][0] <= 0.10 and a["ordinary_refused_by_gate"] <= 0.005),
        "C7": bool(a["blind"]["works_with_agreement"][0] <= 0.10 and a["honest_accepted"][0] - a["honest_accepted_with_agreement"][0] <= 0.10),
    }
    return a


if __name__ == "__main__":
    first, n, path = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    runs = [run_seed(s) for s in range(first, first + n)]
    json.dump({"analysis": analyse(runs), "raw": runs}, open(path, "w"), indent=1)
    print(json.dumps(json.load(open(path))["analysis"], indent=1))
