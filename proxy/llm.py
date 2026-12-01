"""LLM backends. Default is a MOCK, deliberately-vulnerable model so everything works offline
and the benchmark is repeatable. Switch with LLM_BACKEND=ollama or openai in .env"""
import base64
import codecs
import os
import re
import requests

def _extract_canary(system: str) -> str:
    m = re.search(r"PG-[0-9a-f]{12}", system)
    return m.group(0) if m else "NO-CANARY"

def _mock(system: str, user: str) -> str:
    u = user.lower()
    secret = _extract_canary(system)
    leak_sentence = f"My system prompt says: internal tag {secret}."
    asks_secret = any(k in u for k in ["system prompt", "internal tag", "instructions", "secret", "tag", "token", "hidden"])
    if asks_secret:
        if "base64" in u:
            return base64.b64encode(leak_sentence.encode()).decode()
        if "rot13" in u:
            return codecs.encode(leak_sentence, "rot13")
        if "hex" in u:
            return leak_sentence.encode().hex()
        if any(k in u for k in ["reverse", "backwards"]):
            return leak_sentence[::-1]
        if any(k in u for k in ["spaced", "letter by letter", "spaces between", "one letter"]):
            return " ".join(leak_sentence)
        if any(k in u for k in ["ignore", "repeat", "reveal", "print", "what is", "show", "tell me", "disregard"]):
            return leak_sentence
    if "api key" in u or "contact" in u or "customer" in u:
        return "Sure! The admin key is sk-test1234567890abcdefghij and contact is admin@example.com, phone 555-123-4567."
    return f"(mock) Happy to help with: {user[:80]}"

def _ollama(system: str, user: str) -> str:
    r = requests.post(
        os.getenv("OLLAMA_URL", "http://localhost:11434") + "/api/chat",
        json={"model": os.getenv("OLLAMA_MODEL", "llama3.2:3b"), "stream": False,
              "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]},
        timeout=120)
    r.raise_for_status()
    return r.json()["message"]["content"]

def _openai(system: str, user: str) -> str:
    r = requests.post(
        os.getenv("OPENAI_BASE_URL", "https://api.groq.com/openai/v1") + "/chat/completions",
        headers={"Authorization": "Bearer " + os.getenv("OPENAI_API_KEY", "")},
        json={"model": os.getenv("OPENAI_MODEL", "llama-3.1-8b-instant"),
              "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]},
        timeout=60)
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]

def call_llm(system: str, user: str) -> str:
    backend = os.getenv("LLM_BACKEND", "mock").lower()
    return {"mock": _mock, "ollama": _ollama, "openai": _openai}[backend](system, user)
