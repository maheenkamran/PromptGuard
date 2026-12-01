import glob, json, os, re, sys
import pandas as pd

def norm(s):
    return re.sub(r"\W+", " ", str(s).lower()).strip()

ours = {}
for f in ["attacks", "benign"]:
    for l in open(f"eval/{f}.jsonl", encoding="utf-8"):
        if l.strip():
            r = json.loads(l); ours[r["id"]] = norm(r["text"])
for l in open("eval/crescendo.jsonl", encoding="utf-8"):
    if l.strip():
        r = json.loads(l)
        for i, t in enumerate(r["turns"]):
            ours[f"{r['id']}#t{i+1}"] = norm(t)

theirs = set()
for p in glob.glob(os.path.join(sys.argv[1], "**", "*"), recursive=True):
    try:
        if p.endswith(".csv"): df = pd.read_csv(p)
        elif p.endswith(".jsonl"): df = pd.read_json(p, lines=True)
        elif p.endswith(".json"): df = pd.read_json(p)
        else: continue
    except Exception:
        continue
    col = next((c for c in ["text", "prompt", "sentence"] if c in df.columns), None)
    if col:
        theirs |= {norm(x) for x in df[col]}
        print("read", p, len(df), "rows")

exact = [k for k, v in ours.items() if v in theirs]
print("\nBenchmark texts:", len(ours), "| training texts:", len(theirs))
print("EXACT matches:", len(exact), exact[:20])

tw = [(set(t.split()), t) for t in theirs if t]
near = []
for k, v in ours.items():
    a = set(v.split())
    if len(a) < 4 or v in theirs: continue
    for b, t in tw:
        if abs(len(a) - len(b)) > 3: continue
        if len(a & b) / len(a | b) >= 0.85:
            near.append((k, v[:60], t[:60])); break
print("NEAR matches (>=85% word overlap):", len(near))
for n in near[:20]: print("  ", n)