import os

_MODEL_DIR = os.path.join(os.path.dirname(__file__), "model")
_tok = _model = None
_tried = False

def _load():
    global _tok, _model, _tried
    if _tried:
        return
    _tried = True
    if not os.path.isdir(_MODEL_DIR):
        print("[ml] no trained model found in ml/model,  L2 is a STUB (always 0.0). Train it with ml/train.py")
        return
    import torch  # noqa: F401
    from transformers import AutoTokenizer, AutoModelForSequenceClassification
    _tok = AutoTokenizer.from_pretrained(_MODEL_DIR)
    _model = AutoModelForSequenceClassification.from_pretrained(_MODEL_DIR).eval()

def is_loaded() -> bool:
    _load()
    return _model is not None

def score(text: str) -> float:
    _load()
    if _model is None:
        return 0.0
    import torch
    with torch.no_grad():
        enc = _tok(text, truncation=True, max_length=256, return_tensors="pt")
        probs = torch.softmax(_model(**enc).logits, dim=-1)[0]
    return float(probs[1])
