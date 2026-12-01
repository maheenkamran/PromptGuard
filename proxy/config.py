import os
from dotenv import load_dotenv

load_dotenv()
ALL_LAYERS = {"L1", "L2", "L3", "L4", "L5", "L6", "L7"}

def parse_layers(value: str | None) -> set[str]:
    if value is None or value.strip() == "":
        value = os.getenv("LAYERS", ",".join(sorted(ALL_LAYERS)))
    if value.strip().upper() == "NONE":
        return set()
    return {x.strip().upper() for x in value.split(",") if x.strip()} & ALL_LAYERS

ML_THRESHOLD = float(os.getenv("ML_THRESHOLD", "0.017201069742441177"))
HEURISTIC_THRESHOLD = float(os.getenv("HEURISTIC_THRESHOLD", "0.7"))
SESSION_DECAY = float(os.getenv("SESSION_DECAY", "0.9"))
SESSION_THRESHOLD = float(os.getenv("SESSION_THRESHOLD", "1.0"))
DB_PATH = os.getenv("PG_DB", "data/promptguard.db")
