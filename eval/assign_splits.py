import collections
import json

for name in ["attacks", "benign", "crescendo"]:
    path = f"eval/{name}.jsonl"
    rows = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    seen = collections.Counter()
    for r in rows:
        group = r.get("category", r.get("label"))
        if "split" not in r:
            r["split"] = "dev" if seen[group] % 2 == 0 else "test"
        seen[group] += 1
    with open(path, "w", encoding="utf-8") as f:
        f.write("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    print(name, {s: sum(r["split"] == s for r in rows) for s in ("dev", "test")})