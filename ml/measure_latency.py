import statistics
import time
import pandas as pd
import ml.predict as ml

df = pd.read_json("ml/data/test.jsonl", lines=True).sample(200, random_state=1)
ml.score("warm up")
times = []
for t in df.text:
    s = time.perf_counter(); ml.score(t); times.append((time.perf_counter() - s) * 1000)
times.sort()
print(f"mean={statistics.mean(times):.1f} ms  median={statistics.median(times):.1f} ms  p95={times[int(0.95*len(times))]:.1f} ms")
