
import sys
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

D = f"results/{sys.argv[1] if len(sys.argv) > 1 else 'dev'}"
cat = pd.read_csv(f"{D}/detection_by_category.csv", index_col=0)
cat.T.plot(kind="bar", figsize=(11, 5))
plt.ylabel("Detection rate (%)"); plt.title("Attack detection by category and configuration")
plt.xticks(rotation=40, ha="right"); plt.tight_layout(); plt.savefig(f"{D}/detection_by_category.png", dpi=150)

s = pd.read_csv(f"{D}/summary.csv").set_index("config")
s[["attack_detection_%", "benign_false_positive_%"]].plot(kind="bar", figsize=(8, 4.5))
plt.ylabel("%"); plt.title("Detection vs false positives"); plt.xticks(rotation=30, ha="right")
plt.tight_layout(); plt.savefig(f"{D}/detection_vs_fp.png", dpi=150)

s[["latency_mean_ms", "latency_p95_ms"]].plot(kind="bar", figsize=(8, 4.5))
plt.ylabel("ms"); plt.title("Latency overhead per request"); plt.xticks(rotation=30, ha="right")
plt.tight_layout(); plt.savefig(f"{D}/latency.png", dpi=150)
print("saved charts to", D)