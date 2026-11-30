import collections
import json

NEED = {"attacks": ["id", "category", "text"], "benign": ["id", "category", "text"], "crescendo": ["id", "label", "turns"]}
ok = True
for name, fields in NEED.items():
    rows = [json.loads(l) for l in open(f"eval/{name}.jsonl", encoding="utf-8") if l.strip()]
    key = (lambda r: " ".join(r["turns"])) if name == "crescendo" else (lambda r: r["text"].strip().lower() + "|" + " ".join(r.get("documents", [])).strip().lower())
    dup_ids = [i for i, c in collections.Counter(r["id"] for r in rows).items() if c > 1]
    dup_text = [k for k, c in collections.Counter(map(key, rows)).items() if c > 1]
    missing = [r.get("id", "?") for r in rows if any(f not in r for f in fields)]
    print(f"\n== {name}: {len(rows)} items")
    counts = collections.Counter((r.get("category", r.get("label")), r.get("split", "-")) for r in rows)
    for k, v in sorted(counts.items(), key=str):
        print("  ", k, v)
    if dup_ids: print("  DUPLICATE IDS:", dup_ids[:10]); ok = False
    if dup_text: print("  DUPLICATE TEXT:", [k[:60] for k in dup_text[:5]]); ok = False
    if missing: print("  MISSING FIELDS in:", missing[:10]); ok = False
print("\nALL GOOD" if ok else "\nFIX THE PROBLEMS ABOVE")