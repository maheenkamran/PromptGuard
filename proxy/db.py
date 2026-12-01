"""SQLite request log. The dashboard reads this file."""
import os
import sqlite3
import time
from . import config

def _conn():
    os.makedirs(os.path.dirname(config.DB_PATH) or ".", exist_ok=True)
    c = sqlite3.connect(config.DB_PATH)
    c.execute("""CREATE TABLE IF NOT EXISTS logs(
        id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, session_id TEXT, message TEXT,
        risk REAL, layer TEXT, allowed INTEGER, reasons TEXT, latency_ms REAL, layers_on TEXT)""")
    return c

def log(session_id, message, risk, layer, allowed, reasons, latency_ms, layers_on):
    with _conn() as c:
        c.execute("INSERT INTO logs(ts,session_id,message,risk,layer,allowed,reasons,latency_ms,layers_on) VALUES(?,?,?,?,?,?,?,?,?)",
                  (time.time(), session_id, message[:500], risk, layer, int(allowed),
                   ",".join(reasons), latency_ms, ",".join(sorted(layers_on))))
