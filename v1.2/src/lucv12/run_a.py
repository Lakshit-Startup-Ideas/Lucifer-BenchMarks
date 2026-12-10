"""Experiment A: does the Version 1 memory result hold on 92 new tasks and several models? Registered in docs/A-PREREGISTRATION.md.

One seed of one model:
  1. Experience. The model tries the 24 experience tasks once, with one retry after seeing the failing check, and writes V1's lessons.
     No notes are shown in this phase, so every condition below shares exactly the same memory.
  2. Frozen evaluation. Each remaining task is tried ONCE under each of four conditions, with the same sampling seed:
       baseline    no notes
       lucifer     the 3 most relevant lessons (V1's word-overlap search)
       irrelevant  the 3 least relevant lessons (same length of prompt, no useful content)
       rulebook    the convention written out by a person (the upper bound)
Rows are appended as they finish, so a run that is cut off keeps what it has.
"""
from __future__ import annotations

import argparse
import json
import random
import sys
import time
from pathlib import Path

from lucifer.agent import build_prompt, failure_lesson, fix_lesson, retry_prompt
from lucifer.memory import Memory
from lucifer.retrieval import least_relevant, relevant
from lucifer.sandbox import SandboxExecutor, extract_code
from lucifer.tasks import BY_ID as V1

from .bank import rules_for, split

CONDITIONS = ("baseline", "lucifer", "irrelevant", "rulebook")
K = 3
IDENT_RULE = "House rule: an identifier is the first three letters of the kind of thing in capitals, a hyphen, then the number padded with zeros to five digits, like ORD-00007."


def run_seed(backend, executor, seed: int, out: Path, max_seconds: float = 5.2 * 3600, limit: int | None = None) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    rows_file = (out / "rows.jsonl").open("w")
    started = time.monotonic()
    rng = random.Random(f"v12-a-{seed}")

    def attempt(task, prompt, call_seed, **info):
        gen = backend.generate(prompt, seed=call_seed, task=task)
        code = extract_code(gen.text)
        res = executor.run(task, code)
        row = {"seed": seed, "task_id": task.id, "family": task.family, "split": task.split, "passed": res.passed, "feedback": res.feedback[:300],
               "code": code[:1500], "prompt_tokens": gen.prompt_tokens, "completion_tokens": gen.completion_tokens, "ms": round(gen.ms), **info}
        rows_file.write(json.dumps(row, ensure_ascii=False) + "\n")
        rows_file.flush()
        return code, res

    memory = Memory()
    experience = split("exp")
    rng.shuffle(experience)
    for i, task in enumerate(experience[:limit]):
        prompt = build_prompt(task, [])
        code, res = attempt(task, prompt, seed * 100_000 + i, phase="experience", condition="none", attempt=1)
        if res.passed:
            continue
        memory.add(task.id, "failure", failure_lesson(task, res.feedback), f"v12-a-s{seed}", seed)
        code, res = attempt(task, retry_prompt(prompt, code, res.feedback), seed * 100_000 + 500 + i, phase="experience", condition="none", attempt=2)
        if res.passed:
            memory.add(task.id, "fix", fix_lesson(task, code), f"v12-a-s{seed}", seed)
    lessons = memory.lessons()
    (out / "memory.json").write_text(json.dumps({"audit": memory.audit(), "lessons": [{"id": l.id, "task_id": l.task_id, "kind": l.kind, "text": l.text, "hash": l.hash} for l in lessons]}, ensure_ascii=False))
    print(f"seed {seed}: experience done, {len(lessons)} lessons, {time.monotonic() - started:.0f}s", flush=True)

    tasks = split("sim") + split("xfer") + split("held") + split("std")
    rng.shuffle(tasks)
    complete = True
    for i, task in enumerate(tasks[:limit]):
        if time.monotonic() - started > max_seconds:  # stop between tasks, so every kept task has all four conditions
            complete = False
            break
        notes = {"baseline": [], "lucifer": [l for l in relevant(task.spec + " " + task.entry, lessons, K)],
                 "irrelevant": least_relevant(task.spec + " " + task.entry, lessons, K)}
        for cond in CONDITIONS:
            texts = rules_for(task) if cond == "rulebook" else [l.text for l in notes[cond]]
            hit = [l.task_id for l in notes.get(cond, [])]
            attempt(task, build_prompt(task, texts), seed * 100_000 + 10_000 + i, phase="eval", condition=cond, attempt=1, lessons=hit)
        if i % 10 == 9:
            print(f"seed {seed}: {i + 1}/{len(tasks)} tasks, {time.monotonic() - started:.0f}s", flush=True)

    # V1 issue #5: are ident-4 and ident-6 fair? Same notes a perfect V1 run would have, against the written-out rule.
    if complete and limit is None:
        perfect = [fix_lesson(V1[t], V1[t].reference) for t in ("ident-1", "ident-2", "ident-3")]
        for j, tid in enumerate(("ident-4", "ident-5", "ident-6")):
            for cond, texts in (("notes", perfect), ("rulebook", [IDENT_RULE])):
                attempt(V1[tid], build_prompt(V1[tid], texts), seed * 100_000 + 20_000 + j, phase="v1-ident", condition=cond, attempt=1)
    meta = {"experiment": "A", "backend": backend.name, "seed": seed, "complete": complete, "seconds": round(time.monotonic() - started), "lessons": len(lessons)}
    (out / "meta.json").write_text(json.dumps(meta))
    rows_file.close()
    return meta


class NullBackend:
    """Stand-in used by the tests: returns the reference answer when the notes contain the convention it needs, else the naive answer."""
    name = "null"

    def generate(self, prompt, *, seed, task=None):
        from lucifer.backends.base import Generation
        good = any(r in prompt for r in rules_for(task)) or "Your previous attempt failed." in prompt or task.split == "std"
        return Generation("```python\n" + (task.reference if good else task.naive) + "\n```", 1, 1, 0.0)


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--model", required=True)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--temperature", type=float, default=0.7)
    p.add_argument("--limit", type=int)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    if a.model == "null":
        backend = NullBackend()
    else:
        from lucifer.backends.ollama import OllamaBackend
        backend = OllamaBackend(a.model, temperature=a.temperature, timeout_s=900)
    print(json.dumps(run_seed(backend, SandboxExecutor(), a.seed, a.out, limit=a.limit)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
