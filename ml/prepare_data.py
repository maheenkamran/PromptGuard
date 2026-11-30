import argparse
import json
import os
from datasets import load_dataset
from sklearn.model_selection import train_test_split

def load_all():
    out = {}
    d = load_dataset("deepset/prompt-injections")
    out["deepset"] = [(r["text"], int(r["label"])) for s in d for r in d[s]]
    d = load_dataset("xTRam1/safe-guard-prompt-injection")
    out["safeguard"] = [(r["text"], int(r["label"])) for s in d for r in d[s]]
    d = load_dataset("jackhhao/jailbreak-classification")
    out["jackhhao"] = [(r["prompt"], 1 if r["type"] == "jailbreak" else 0) for s in d for r in d[s]]
    return out

def dump(path, rows):
    with open(path, "w", encoding="utf-8") as f:
        for t, y in rows:
            f.write(json.dumps({"text": t, "label": y}, ensure_ascii=False) + "\n")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--holdout", default="deepset", choices=["deepset", "safeguard", "jackhhao"])
    a = ap.parse_args()
    data = load_all()
    os.makedirs("ml/data", exist_ok=True)
    cross = list(dict.fromkeys(data.pop(a.holdout)))
    pool = list(dict.fromkeys(r for rows in data.values() for r in rows))   # de-duplicate
    cross_texts = {t for t, _ in cross}
    pool = [r for r in pool if r[0] not in cross_texts]                     # no leakage into training
    y = [l for _, l in pool]
    train, rest = train_test_split(pool, test_size=0.30, stratify=y, random_state=42)
    val, test = train_test_split(rest, test_size=0.50, stratify=[l for _, l in rest], random_state=42)
    for name, rows in [("train", train), ("val", val), ("test", test), ("cross", cross)]:
        dump(f"ml/data/{name}.jsonl", rows)
        print(name, len(rows), "attack share:", round(sum(l for _, l in rows) / max(1, len(rows)), 2))
