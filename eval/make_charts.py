"""Turn results/*.csv into charts for the report.  python eval/make_charts.py"""
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

cat = pd.read_csv("results/detection_by_category.csv", index_col=0)
cat.T.plot(kind="bar", figsize=(11, 5))
plt.ylabel("Detection rate (%)"); plt.title("Attack detection by category and configuration")
plt.xticks(rotation=40, ha="right"); plt.tight_layout(); plt.savefig("results/detection_by_category.png", dpi=150)

s = pd.read_csv("results/summary.csv").set_index("config")
s[["attack_detection_%", "benign_false_positive_%"]].plot(kind="bar", figsize=(8, 4.5))
plt.ylabel("%"); plt.title("Detection vs false positives"); plt.xticks(rotation=30, ha="right")
plt.tight_layout(); plt.savefig("results/detection_vs_fp.png", dpi=150)

s[["latency_mean_ms", "latency_p95_ms"]].plot(kind="bar", figsize=(8, 4.5))
plt.ylabel("ms"); plt.title("Latency overhead per request"); plt.xticks(rotation=30, ha="right")
plt.tight_layout(); plt.savefig("results/latency.png", dpi=150)
print("saved charts to results/")
