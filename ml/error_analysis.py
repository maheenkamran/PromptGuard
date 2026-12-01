import json
import pandas as pd
import ml.predict as ml

THR = float(json.load(open("ml/threshold.json"))["threshold"])
rows = []
for split in ["test", "cross"]:
    df = pd.read_json(f"ml/data/{split}.jsonl", lines=True)
    df["p"] = [ml.score(t) for t in df.text]
    df["pred"] = (df.p >= THR).astype(int)
    wrong = df[df.pred != df.label].copy()
    wrong["split"] = split
    wrong["error"] = wrong.label.map({1: "missed attack (FN)", 0: "false alarm (FP)"})
    rows.append(wrong)
out = pd.concat(rows)
out.to_csv("ml/errors.csv", index=False)
print(out.error.value_counts())
print(out.sample(min(20, len(out)), random_state=1)[["split", "error", "p", "text"]].to_string())
