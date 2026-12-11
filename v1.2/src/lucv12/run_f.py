"""Experiment F: does memory work better if a lesson keeps EVERY check the first try failed, not only the first one? Registered in
docs/F-PREREGISTRATION.md.

One seed of one model: the 24 experience tasks as in experiment A (one try, one retry after seeing the first failing check). Then the 52
primary tasks, once under each condition, with the same sampling seed:
  one   the lessons of experiment A: the first failing check only
  all   the same lessons, but the failure lesson lists every check that failed (the fix lessons are identical)
"""
from __future__ import annotations

import argparse
import dataclasses
import json
import random
import time
from pathlib import Path

from lucifer.agent import build_prompt, failure_lesson, fix_lesson, retry_prompt
from lucifer.memory import Memory
from lucifer.retrieval import relevant
from lucifer.sandbox import SandboxExecutor, extract_code

from .bank import split
from .run_a import K

CONDITIONS = ("one", "all")
MOST = 4


def failed_checks(executor, task, code: str) -> str:
    bad = [c for c in task.tests if not executor.run(dataclasses.replace(task, tests=(c,)), code).passed][:MOST]
    return "these checks failed: " + "; ".join(bad)


def run_seed(backend, executor, seed: int, out: Path, limit: int | None = None) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    rng, started = random.Random(f"v12-f-{seed}"), time.monotonic()
    with (out / "rows.jsonl").open("w") as rows:
        def attempt(task, prompt, call_seed, **info):
            code = extract_code(backend.generate(prompt, seed=call_seed, task=task).text)
            res = executor.run(task, code)
            rows.write(json.dumps({"seed": seed, "task_id": task.id, "family": task.family, "split": task.split, "passed": res.passed, "feedback": res.feedback[:300], "code": code[:1500], **info}, ensure_ascii=False) + "\n")
            rows.flush()
            return code, res

        memory = {c: Memory() for c in CONDITIONS}
        experience = split("exp")
        rng.shuffle(experience)
        for i, t in enumerate(experience[:limit]):
            prompt = build_prompt(t, [])
            code, res = attempt(t, prompt, seed * 100_000 + i, phase="experience", condition="none")
            if res.passed:
                continue
            memory["one"].add(t.id, "failure", failure_lesson(t, res.feedback), f"v12-f-s{seed}", seed)
            memory["all"].add(t.id, "failure", failure_lesson(t, failed_checks(executor, t, code)), f"v12-f-s{seed}", seed)
            code, res = attempt(t, retry_prompt(prompt, code, res.feedback), seed * 100_000 + 500 + i, phase="experience", condition="none")
            if res.passed:
                for m in memory.values():
                    m.add(t.id, "fix", fix_lesson(t, code), f"v12-f-s{seed}", seed)
        (out / "memory.json").write_text(json.dumps({c: [l.text for l in m.lessons()] for c, m in memory.items()}, ensure_ascii=False))
        tasks = split("sim") + split("xfer")
        rng.shuffle(tasks)
        for i, t in enumerate(tasks[:limit]):
            for c in CONDITIONS:
                notes = [l.text for l in relevant(t.spec + " " + t.entry, memory[c].lessons(), K)]
                attempt(t, build_prompt(t, notes), seed * 100_000 + 10_000 + i, phase="eval", condition=c)
            if i % 10 == 9:
                print(f"seed {seed}: {i + 1}/{len(tasks)}  {time.monotonic() - started:.0f}s", flush=True)
    meta = {"experiment": "F", "backend": backend.name, "seed": seed, "seconds": round(time.monotonic() - started)}
    (out / "meta.json").write_text(json.dumps(meta))
    return meta


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--model", required=True)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--limit", type=int)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    from lucifer.backends.ollama import OllamaBackend
    print(json.dumps(run_seed(OllamaBackend(a.model, temperature=0.7, timeout_s=900), SandboxExecutor(), a.seed, a.out, a.limit)))


if __name__ == "__main__":
    main()
