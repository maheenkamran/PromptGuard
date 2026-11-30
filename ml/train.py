import json
import numpy as np
from datasets import load_dataset
from sklearn.metrics import precision_recall_fscore_support
from transformers import (AutoModelForSequenceClassification, AutoTokenizer, DataCollatorWithPadding,
                          Trainer, TrainingArguments)

NAME = "distilbert-base-uncased"
tok = AutoTokenizer.from_pretrained(NAME)
model = AutoModelForSequenceClassification.from_pretrained(NAME, num_labels=2)

ds = load_dataset("json", data_files={"train": "ml/data/train.jsonl", "validation": "ml/data/val.jsonl",
                                      "test": "ml/data/test.jsonl", "cross": "ml/data/cross.jsonl"})
ds = ds.map(lambda b: tok(b["text"], truncation=True, max_length=256), batched=True)

def metrics(p):
    preds = np.argmax(p.predictions, axis=1)
    pr, rc, f1, _ = precision_recall_fscore_support(p.label_ids, preds, average="binary", zero_division=0)
    return {"precision": pr, "recall": rc, "f1": f1}

args = TrainingArguments("ml/out", num_train_epochs=3, per_device_train_batch_size=16, learning_rate=2e-5,
                         eval_strategy="epoch", save_strategy="no", report_to="none")
trainer = Trainer(model=model, args=args, train_dataset=ds["train"], eval_dataset=ds["validation"],
                  processing_class=tok, data_collator=DataCollatorWithPadding(tok), compute_metrics=metrics)
trainer.train()

report = {}
for split in ["validation", "test", "cross"]:
    r = trainer.evaluate(ds[split])
    report[split] = {k: round(v, 4) for k, v in r.items() if k in ("eval_precision", "eval_recall", "eval_f1")}
print(json.dumps(report, indent=2))
json.dump(report, open("ml/metrics_distilbert.json", "w"), indent=2)
model.save_pretrained("ml/model")
tok.save_pretrained("ml/model")
