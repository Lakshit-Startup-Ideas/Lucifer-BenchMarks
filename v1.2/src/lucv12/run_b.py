"""Experiment B: notes in the prompt, or training the model's weights? Registered in docs/B-PREREGISTRATION.md.

Both learners get exactly the same information: the 24 experience tasks with a passing answer.
  base         the model as downloaded
  notes        the 3 most relevant of the 24 solved tasks shown in the prompt (V1's search); weights untouched
  lora         a small LoRA adapter trained on the 24 solved tasks; no notes
  lora-anchor  the same, plus the base model's own answers to 24 unrelated V1 tasks mixed in, to hold on to what it could already do
  both         the lora adapter and the notes
Greedy decoding. base and notes do not depend on the seed, so they are computed for seed 0 only.
Runs on a CPU runner.
"""
from __future__ import annotations

import argparse
import json
import random
import time
from pathlib import Path

from lucifer.agent import build_prompt, fix_lesson
from lucifer.memory import Memory
from lucifer.retrieval import relevant
from lucifer.sandbox import SandboxExecutor, extract_code
from lucifer.tasks import TASKS

from .bank import split

RANK, ALPHA, LR, EPOCHS, BATCH, K, MAX_NEW = 16, 32, 2e-4, 10, 4, 3, 320


def retention_tasks():
    return split("std") + [t for t in TASKS if t.set == "pitfall" and t.split in ("sim", "xfer")]


def anchor_tasks():
    return [t for t in TASKS if t.set == "pitfall" and t.split == "exp"]


def main() -> None:
    import torch
    from peft import LoraConfig, get_peft_model
    from transformers import AutoModelForCausalLM, AutoTokenizer

    p = argparse.ArgumentParser()
    p.add_argument("--model", required=True)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--smoke", action="store_true")
    p.add_argument("--only", choices=["notes", "train"], help="run only the untrained arms (base, notes) or only the trained ones; same numbers, shorter job")
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    torch.set_num_threads(4)
    torch.manual_seed(a.seed)
    rng = random.Random(a.seed)
    t0 = time.monotonic()
    tok = AutoTokenizer.from_pretrained(a.model, padding_side="left")
    model = AutoModelForCausalLM.from_pretrained(a.model, torch_dtype=torch.float32)
    model.eval()
    ex = SandboxExecutor()
    exp = split("exp")
    mem = Memory()
    for t in exp:
        mem.add(t.id, "fix", fix_lesson(t, t.reference), "v12-b", a.seed)
    lessons = mem.lessons()
    primary = split("sim") + split("xfer")
    evals = primary + split("held") + retention_tasks()
    if a.smoke:
        evals, exp = evals[:3], exp[:4]
    rows = (a.out / "rows.jsonl").open("w")

    def chat(text: str) -> str:
        return tok.apply_chat_template([{"role": "user", "content": text}], tokenize=False, add_generation_prompt=True)

    @torch.no_grad()
    def generate(m, prompts, size=8):
        out = [None] * len(prompts)
        order = sorted(range(len(prompts)), key=lambda i: len(prompts[i]))
        for s in range(0, len(order), size):
            idx = order[s:s + size]
            enc = tok([chat(prompts[i]) for i in idx], return_tensors="pt", padding=True)
            g = m.generate(**enc, max_new_tokens=MAX_NEW, do_sample=False, temperature=None, top_p=None, top_k=None, repetition_penalty=1.0, pad_token_id=tok.eos_token_id)
            for i, seq in zip(idx, g[:, enc["input_ids"].shape[1]:]):
                out[i] = tok.decode(seq, skip_special_tokens=True)
        return out

    def note_prompt(t):
        return build_prompt(t, [l.text for l in relevant(t.spec + " " + t.entry, lessons, K)])

    def evaluate(m, arm, prompt_of, tasks):
        replies = generate(m, [prompt_of(t) for t in tasks])
        ok = 0
        for t, r in zip(tasks, replies):
            code = extract_code(r)
            res = ex.run(t, code)
            ok += res.passed
            group = t.split if t.set == "v12" else "v1-pitfall"
            rows.write(json.dumps({"arm": arm, "seed": a.seed, "task_id": t.id, "family": t.family, "group": group, "passed": res.passed, "code": code[:1200], "feedback": res.feedback[:200]}, ensure_ascii=False) + "\n")
        rows.flush()
        print(f"{arm}: {ok}/{len(tasks)}  {time.monotonic() - t0:.0f}s", flush=True)

    plain = lambda t: t.prompt
    if a.seed == 0 and a.only != "train":
        evaluate(model, "base", plain, evals)
        evaluate(model, "notes", note_prompt, evals)

    if a.only == "notes":
        return
    taught = [(t.prompt, f"```python\n{t.reference}\n```") for t in exp]
    anchors = anchor_tasks()[: 4 if a.smoke else None]
    anchor_pairs = list(zip([t.prompt for t in anchors], generate(model, [t.prompt for t in anchors])))
    print(f"anchor answers ready {time.monotonic() - t0:.0f}s", flush=True)

    def encode(q, r):
        head = tok(chat(q), add_special_tokens=False)["input_ids"]
        tail = tok(r + "<|im_end|>\n", add_special_tokens=False)["input_ids"]
        return head + tail, [-100] * len(head) + tail

    def train(pairs):
        torch.manual_seed(a.seed)
        base = AutoModelForCausalLM.from_pretrained(a.model, torch_dtype=torch.float32)
        m = get_peft_model(base, LoraConfig(r=RANK, lora_alpha=ALPHA, lora_dropout=0.0, task_type="CAUSAL_LM", target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "up_proj", "down_proj", "gate_proj"]))
        m.train()
        opt = torch.optim.AdamW([q for q in m.parameters() if q.requires_grad], lr=LR)
        data = [encode(*x) for x in pairs]
        losses = []
        for _ in range(1 if a.smoke else EPOCHS):
            order = list(range(len(data)))
            rng.shuffle(order)
            for s in range(0, len(order), BATCH):
                group = [data[i] for i in order[s:s + BATCH]]
                n = max(len(x) for x, _ in group)
                ids = torch.tensor([x + [tok.eos_token_id] * (n - len(x)) for x, _ in group])
                lab = torch.tensor([y + [-100] * (n - len(y)) for _, y in group])
                att = torch.tensor([[1] * len(x) + [0] * (n - len(x)) for x, _ in group])
                loss = m(input_ids=ids, attention_mask=att, labels=lab).loss
                loss.backward()
                torch.nn.utils.clip_grad_norm_([q for q in m.parameters() if q.requires_grad], 1.0)
                opt.step()
                opt.zero_grad()
                losses.append(float(loss))
        m.eval()
        print(f"trained on {len(pairs)} pairs: loss {losses[0]:.3f} -> {sum(losses[-3:]) / len(losses[-3:]):.3f}  {time.monotonic() - t0:.0f}s", flush=True)
        return m, losses

    del model
    import gc
    gc.collect()
    m, l1 = train(taught)
    evaluate(m, "lora", plain, evals)
    evaluate(m, "both", note_prompt, evals)
    del m
    gc.collect()
    m, l2 = train(taught + anchor_pairs)
    evaluate(m, "lora-anchor", plain, evals)
    (a.out / "meta.json").write_text(json.dumps({"experiment": "B", "model": a.model, "seed": a.seed, "seconds": round(time.monotonic() - t0), "final_loss": l1[-1], "final_loss_anchor": l2[-1],
                                                 "rank": RANK, "alpha": ALPHA, "lr": LR, "epochs": EPOCHS, "batch": BATCH, "smoke": a.smoke, "torch": torch.__version__}))


if __name__ == "__main__":
    main()
