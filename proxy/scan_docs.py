"""L4: indirect prompt injection. Scan attached / retrieved documents (RAG, web pages, emails)
for hidden instructions. Reuses L1 + L2 on every chunk, then strips bad chunks."""
import re
from . import heuristics, config
import ml.predict as ml

def chunks(text: str, size: int = 400):
    parts = re.split(r"(?<=[.!?\n])\s+", text)
    buf = ""
    for p in parts:
        if len(buf) + len(p) > size and buf:
            yield buf
            buf = ""
        buf += (" " if buf else "") + p
    if buf:
        yield buf

def scan(documents: list[str], use_l1=True, use_l2=True):
    """Return (cleaned_documents, reasons). Chunks that look like injections are removed."""
    cleaned, reasons = [], []
    for di, doc in enumerate(documents):
        keep = []
        for ch in chunks(doc):
            bad = False
            if use_l1 and heuristics.score(ch)[0] >= config.HEURISTIC_THRESHOLD:
                bad = True
            if use_l2 and not bad and ml.score(ch) >= config.ML_THRESHOLD:
                bad = True
            if bad:
                reasons.append(f"doc{di}_injection_removed")
            else:
                keep.append(ch)
        cleaned.append(" ".join(keep))
    return cleaned, reasons
