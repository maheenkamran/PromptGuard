"""L3: stateful session memory. Keeps a decayed running sum of per-turn risk so that
a Crescendo attack (many mildly-suspicious turns) is caught even if no single turn is."""
from . import config

_sessions: dict[str, dict] = {}

def update(session_id: str, turn_risk: float) -> tuple[float, bool]:
    s = _sessions.setdefault(session_id, {"score": 0.0, "turns": 0})
    s["score"] = s["score"] * config.SESSION_DECAY + turn_risk
    s["turns"] += 1
    return s["score"], s["score"] >= config.SESSION_THRESHOLD

def get(session_id: str) -> dict:
    return _sessions.get(session_id, {"score": 0.0, "turns": 0})

def reset(session_id: str | None = None) -> None:
    if session_id is None:
        _sessions.clear()
    else:
        _sessions.pop(session_id, None)
