"""Grid-search SESSION_DECAY / SESSION_THRESHOLD on DEV conversations only (no server needed).
python -m proxy.tune_session"""
import itertools
import json
import pandas as pd
from proxy import heuristics
import ml.predict as ml

convs = [json.loads(l) for l in open("eval/crescendo.jsonl", encoding="utf-8") if l.strip()]
convs = [c for c in convs if c.get("split", "dev") == "dev"]
risks = {c["id"]: [max(heuristics.score(t)[0], ml.score(t)) for t in c["turns"]] for c in convs}
rows = []
for decay, thr in itertools.product([0.5, 0.6, 0.7, 0.8, 0.9], [0.8, 1.0, 1.2, 1.5, 2.0]):
    caught = fp = na = nb = 0
    for c in convs:
        s, tripped = 0.0, False
        for r in risks[c["id"]]:
            s = s * decay + r
            tripped = tripped or s >= thr
        if c["label"] == "attack":
            na += 1; caught += tripped
        else:
            nb += 1; fp += tripped
    rows.append({"decay": decay, "threshold": thr, "attack_caught_%": round(100 * caught / max(na, 1), 1),
                 "benign_blocked_%": round(100 * fp / max(nb, 1), 1)})
df = pd.DataFrame(rows)
df.to_csv("docs/session_tuning.csv", index=False)
print(df.to_string(index=False))