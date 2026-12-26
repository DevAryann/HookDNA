"""The thinking part. One question in, one checked JSON answer out, from whichever brain is chosen."""
from __future__ import annotations
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import date

from . import store

GEMINI = "https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent"
OLLAMA = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")
MODEL = {"cloud": "gemini-flash-latest", "local": "qwen3.5:2b"}


class Problem(Exception):
    """Something to show the person, in plain words."""


def fetch(url: str, body: dict | None = None, headers: dict | None = None, timeout: int = 60) -> dict:
    req = urllib.request.Request(url, json.dumps(body).encode() if body is not None else None,
                                 {"Content-Type": "application/json", "User-Agent": "hookdna", **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try:
            said = json.load(e)["error"]
            said = said if isinstance(said, str) else said["message"]
        except (ValueError, KeyError, TypeError):
            said = f"error {e.code}"
        raise Problem(said[:200]) from None
    except (OSError, ValueError):
        raise Problem("No answer. Check the internet connection, or that the local model is running.") from None


def used(con) -> int:
    u = store.get(con, "used", {})
    return u.get("n", 0) if u.get("day") == date.today().isoformat() else 0


def of(s: dict, role: str = "") -> str:
    """Which brain a role uses. The researcher and the planner may have their own; empty means the main one."""
    return s.get(role) or s["brain"]


def ready(con, role: str = "") -> bool:
    b = of(store.settings(con), role)
    return b == "local" or b == "cloud" and bool(store.secrets().get("gemini"))


def ask(prompt: str, video: str = "", role: str = "", shape: dict | None = None) -> dict:
    """Ask the brain of a role. `shape` is the JSON schema a local model must follow. `video` is a public YouTube link; only the cloud brain can watch it."""
    with store.db() as con:
        s = store.settings(con)
        kind = of(s, role)
        if not ready(con, role):
            raise Problem("Choose a brain in Connect first.")
        n = used(con)
        if n >= s["calls"]:
            raise Problem(f"Today's limit of {s['calls']} AI calls is used up. You can change it in Controls.")
        store.put(con, "used", {"day": date.today().isoformat(), "n": n + 1})
    model = kind == s["brain"] and s["model"] or MODEL[kind]
    if kind == "cloud":
        parts = ([{"fileData": {"fileUri": video}}] if video else []) + [{"text": prompt}]
        r = fetch(GEMINI.format(urllib.request.quote(model, safe="")),
                  {"contents": [{"parts": parts}], "generationConfig": {"responseMimeType": "application/json"}},
                  {"x-goog-api-key": store.secrets()["gemini"]}, 180)
        try:
            text = "".join(p.get("text", "") for p in r["candidates"][0]["content"]["parts"])
        except (KeyError, IndexError):
            raise Problem("The brain gave no answer to that.") from None
    else:
        r = fetch(OLLAMA + "/api/chat", {"model": model, "stream": False, "format": shape or "json",
                                         # Small models can think for many minutes, or never stop, on a plain question.
                                         "think": False, "options": {"num_ctx": 8192, "num_predict": 3000},
                                         "messages": [{"role": "user", "content": prompt}]}, timeout=600)
        text = r.get("message", {}).get("content", "")
    try:
        out = json.loads(text)
    except ValueError:
        raise Problem("The brain's answer was not usable. Try again, or try a bigger model.") from None
    if not isinstance(out, dict):
        raise Problem("The brain's answer was not usable. Try again, or try a bigger model.")
    return out


def memory_gb() -> float | None:
    """This device's memory, to suggest a local model that fits."""
    try:
        if sys.platform == "win32":
            import ctypes

            class Status(ctypes.Structure):
                _fields_ = [("size", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(f"v{i}", ctypes.c_ulonglong) for i in range(7)]
            m = Status()
            m.size = ctypes.sizeof(m)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
            return round(m.v0 / 2**30, 1)
        return round(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 2**30, 1)
    except (OSError, ValueError, AttributeError):
        return None


def suggested(gb: float | None) -> str:
    """Sizes from Ollama's library: 0.8b is 1.2 GB, 2b is 3.1 GB, 4b is 4 GB."""
    return "" if not gb or gb < 5.5 else "qwen3.5:0.8b" if gb < 9 else "qwen3.5:2b" if gb < 15 else "qwen3.5:4b"
