import json
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_recall_fscore_support
from sklearn.pipeline import make_pipeline

rd = lambda n: pd.read_json(f"ml/data/{n}.jsonl", lines=True)
train, val, test, cross = rd("train"), rd("val"), rd("test"), rd("cross")
clf = make_pipeline(TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True),
                    LogisticRegression(max_iter=1000, class_weight="balanced"))
clf.fit(train.text, train.label)
report = {}
for name, d in [("validation", val), ("test", test), ("cross", cross)]:
    pr, rc, f1, _ = precision_recall_fscore_support(d.label, clf.predict(d.text), average="binary", zero_division=0)
    report[name] = {"precision": round(pr, 4), "recall": round(rc, 4), "f1": round(f1, 4)}
print(json.dumps(report, indent=2))
json.dump(report, open("ml/metrics_tfidf.json", "w"), indent=2)
