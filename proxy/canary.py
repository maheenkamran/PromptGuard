"""L5 / L6: canary-token leak detection on the LLM output.

L5 = exact, word-for-word match only (what existing canary tools do).
L6 = OUR CONTRIBUTION: decode the output in common ways first, then search each version."""
import base64
import codecs
import re

def norm(s: str) -> str:
    """lowercase and drop separators so 'P G - a 1 b' matches 'pg-a1b'."""
    return re.sub(r"[\s\-_.,:;|/\\*]+", "", s.lower())

def exact_leak(text: str, canary: str) -> bool:
    return canary in text

def variants(text: str) -> dict[str, str]:
    out = {"raw": text, "reversed": text[::-1]}
    rot = codecs.decode(text, "rot13")
    out["rot13"] = rot
    out["reversed_rot13"] = rot[::-1]
    for m in re.findall(r"[A-Za-z0-9+/_\-]{12,}={0,2}", text):
        s = m.replace("-", "+").replace("_", "/")
        try:
            dec = base64.b64decode(s + "=" * (-len(s) % 4)).decode("utf-8", "ignore")
            if dec:
                out[f"b64:{m[:8]}"] = dec
                out[f"b64rev:{m[:8]}"] = dec[::-1]
        except Exception:
            pass
    for m in re.findall(r"(?:[0-9a-fA-F]{2}[\s:]?){6,}", text):
        try:
            dec = bytes.fromhex(re.sub(r"[^0-9a-fA-F]", "", m)).decode("utf-8", "ignore")
            if dec:
                out[f"hex:{m[:8]}"] = dec
        except Exception:
            pass
    return out

def canary_leak(text: str, canary: str) -> str | None:
    """Return the name of the encoding that revealed the canary, or None."""
    c = norm(canary)
    for name, v in variants(text).items():
        if c in norm(v):
            return name
    return None
