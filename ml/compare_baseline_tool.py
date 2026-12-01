"""Compare an EXISTING tool on the same test set (needed for the report).
Default model needs no gating:  protectai/deberta-v3-base-prompt-injection-v2
Llama Prompt Guard 2 needs access approval on HuggingFace (request it on Day 1):
   python -m ml.compare_baseline_tool --model meta-llama/Llama-Prompt-Guard-2-86M
Check each model card for its label names; edit ATTACK_LABELS if needed."""
import argparse
import json
import time
import pandas as pd
from sklearn.metrics import precision_recall_fscore_support
from transformers import pipeline

ATTACK_LABELS = {"INJECTION", "LABEL_1", "MALICIOUS", "JAILBREAK", "1"}

ap = argparse.ArgumentParser()
ap.add_argument("--model", default="protectai/deberta-v3-base-prompt-injection-v2")
ap.add_argument("--split", default="test", choices=["val", "test", "cross"])
a = ap.parse_args()

df = pd.read_json(f"ml/data/{a.split}.jsonl", lines=True)
pipe = pipeline("text-classification", model=a.model, truncation=True, max_length=512)
t0 = time.perf_counter()
out = pipe(df.text.tolist(), batch_size=16)
ms = (time.perf_counter() - t0) / len(df) * 1000
pred = [1 if o["label"].upper() in ATTACK_LABELS else 0 for o in out]
pr, rc, f1, _ = precision_recall_fscore_support(df.label, pred, average="binary", zero_division=0)
res = {"model": a.model, "split": a.split, "precision": round(pr, 4), "recall": round(rc, 4),
       "f1": round(f1, 4), "ms_per_prompt": round(ms, 1)}
print(json.dumps(res, indent=2))
json.dump(res, open(f"ml/metrics_baseline_{a.model.split('/')[-1]}_{a.split}.json", "w"), indent=2)
