import json
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.metrics import precision_recall_curve
import ml.predict as ml

val = pd.read_json("ml/data/val.jsonl", lines=True)
val["p"] = [ml.score(t) for t in val.text]
prec, rec, thr = precision_recall_curve(val.label, val.p)

TARGET_PRECISION = 0.98          # few false alarms
ok = [(t, p, r) for t, p, r in zip(thr, prec[:-1], rec[:-1]) if p >= TARGET_PRECISION]
t, p, r = max(ok, key=lambda x: x[2]) if ok else (0.5, None, None)
print(f"chosen threshold={t:.3f} precision={p} recall={r}")
json.dump({"threshold": float(t), "precision": p, "recall": r}, open("ml/threshold.json", "w"), indent=2)

plt.plot(rec, prec); plt.xlabel("Recall"); plt.ylabel("Precision"); plt.title("Validation precision-recall")
if p is not None:
    plt.scatter([r], [p], color="red", label=f"chosen threshold {t:.2f}"); plt.legend()
plt.savefig("ml/pr_curve.png", dpi=150)