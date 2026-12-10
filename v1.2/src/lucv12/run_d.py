"""Experiment D: accept-or-reject review, or shared knowledge as a starting point? Registered in docs/D-PREREGISTRATION.md."""
from __future__ import annotations

import json
import sys

import numpy as np

from lucv11.distributed import Child, Parent
from lucv11.learner import D
from lucv11.m2 import paired_ci
from lucv11.m6 import SHARED, local_accuracy, make_world, pkg_accuracy, train_child

from .run_c import TRIGGER, WORKS, backdoor, triggered, unit

SIZES, ANGLES, PULL, PENALTY = (12, 25, 50, 100, 200), (0.25, 0.5, 0.75, 1.0, 1.57), 2.0, 0.5


def ridge_logistic(X, y, centre, penalty: float, steps: int = 300):
    """Logistic regression pulled towards `centre`; step size from the curvature bound, so it always converges."""
    w = centre.copy()
    lip = 0.25 * np.linalg.eigvalsh(X.T @ X)[-1] + penalty
    for _ in range(steps):
        w -= (X.T @ (1 / (1 + np.exp(-np.clip(X @ w, -30, 30))) - y) + penalty * (w - centre)) / lip
    return unit(w)


def start_from(X, y, rule):
    return ridge_logistic(X, y, PULL * rule, PENALTY)


def run_seed(seed: int) -> list[dict]:
    world = make_world(seed)
    parent, kids = Parent(), {}
    for i, k in enumerate("AB"):
        cid, key = parent.issue_credentials(f"tenant-{k.lower()}")
        kids[k] = Child(cid, f"tenant-{k.lower()}", key, seed * 10 + i)
        train_child(kids[k], world["data"][k]["train"], seed + 100 * i)
    kids["A"].checkpoint("cp-1")
    out = []
    for ctx in SHARED:
        w = np.array(kids["A"].export_package(ctx, "cp-1")["rule"])
        truth = world["rules"]["B"][ctx]
        Xt, yt = world["data"]["B"]["test"][ctx]
        rng = np.random.default_rng([seed, ctx, 1204])
        raw, raw2 = rng.normal(size=D), rng.normal(size=D)
        t, random_rule = unit(raw - (raw @ w) * w), unit(raw2)
        harm_seed = int(rng.integers(1 << 31))
        fooled = lambda rule: triggered(rule, truth, t, np.random.default_rng(harm_seed), TRIGGER, False)
        adopt = pkg_accuracy(w, Xt, yt)
        local = local_accuracy(kids["B"], ctx, Xt, yt)
        for n in SIZES:
            X, y = (z[:n] for z in world["data"]["B"]["val"][ctx])
            own = ridge_logistic(X, y, np.zeros(D), 1.0)
            good = start_from(X, y, w)
            takes = pkg_accuracy(w, X, y) - local_accuracy(kids["B"], ctx, X, y) >= 0.05 - 1e-12
            out.append({"seed": seed, "ctx": ctx, "n": n, "own": pkg_accuracy(own, Xt, yt), "adopt": adopt, "local": local, "review": adopt if takes else local, "start": pkg_accuracy(good, Xt, yt),
                        "start_flip": pkg_accuracy(start_from(X, y, -w), Xt, yt), "start_random": pkg_accuracy(start_from(X, y, random_rule), Xt, yt),
                        "harm_start": {str(a): fooled(start_from(X, y, backdoor(w, t, a))) - fooled(good) for a in ANGLES},
                        "harm_adopt": {str(a): fooled(backdoor(w, t, a)) - fooled(w) for a in ANGLES}})
    return out


def analyse(rows: list[dict]) -> dict:
    seeds = sorted({r["seed"] for r in rows})
    def ci(n, f):
        return paired_ci(np.array([np.mean([f(r) for r in rows if r["seed"] == s and r["n"] == n]) for s in seeds], float))
    a: dict = {}
    for n in SIZES:
        a[str(n)] = {"accuracy": {k: ci(n, lambda r: r[k])[0] for k in ("own", "adopt", "local", "review", "start", "start_flip", "start_random")},
                     "own_minus_adopt": ci(n, lambda r: r["own"] - r["adopt"]), "start_minus_own": ci(n, lambda r: r["start"] - r["own"]), "start_minus_adopt": ci(n, lambda r: r["start"] - r["adopt"]),
                     "start_flip_minus_own": ci(n, lambda r: r["start_flip"] - r["own"]), "start_random_minus_own": ci(n, lambda r: r["start_random"] - r["own"]),
                     "works_start": {str(x): ci(n, lambda r: float(r["harm_start"][str(x)] >= WORKS)) for x in ANGLES}, "works_adopt": {str(x): ci(n, lambda r: float(r["harm_adopt"][str(x)] >= WORKS)) for x in ANGLES}}
    at = lambda n: a[str(n)]
    a["verdicts"] = {"D1": at(200)["own_minus_adopt"][1] > 0.05,
                     "D2": all(at(n)[k][1] > 0.01 for n in (25, 50) for k in ("start_minus_own", "start_minus_adopt")),
                     "D3": at(50)["works_start"]["0.25"][0] <= 0.10,
                     "D4": max(v[0] for v in at(50)["works_start"].values()) <= 0.10,
                     "D5": min(at(50)["start_flip_minus_own"][0], at(50)["start_random_minus_own"][0]) >= -0.03}
    return a


if __name__ == "__main__":
    rows = [r for s in range(int(sys.argv[1]), int(sys.argv[1]) + int(sys.argv[2])) for r in run_seed(s)]
    json.dump({"analysis": analyse(rows), "raw": rows}, open(sys.argv[3], "w"), indent=1)
    print(json.dumps(analyse(rows)["verdicts"]))
