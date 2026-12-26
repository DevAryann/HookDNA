"""Everything HookDNA remembers: one SQLite file and one small file for keys."""
from __future__ import annotations
import json
import os
import sqlite3
from contextlib import contextmanager
from datetime import date, timedelta
from pathlib import Path

PLATFORMS = ("youtube", "facebook", "instagram", "tiktok")
KEYS = ("youtube", "gemini")
LABELS = {"run_at": "the time of the daily run", "calls": "AI calls a day (0 to 500)", "seconds": "the video length", "bold": "experiments", "times": "posting times", "days": "posting days"}
demo = False  # the sample uses its own database, so it never touches real numbers

SCHEMA = """
CREATE TABLE IF NOT EXISTS kv (k TEXT PRIMARY KEY, v TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS posts (platform TEXT, id TEXT, title TEXT, published TEXT, seconds REAL, views REAL,
  likes REAL, comments REAL, shares REAL, watched REAL, url TEXT, PRIMARY KEY (platform, id));
CREATE TABLE IF NOT EXISTS gains (platform TEXT, day TEXT, views REAL, followers REAL, PRIMARY KEY (platform, day));
CREATE TABLE IF NOT EXISTS counts (platform TEXT, day TEXT, followers REAL, PRIMARY KEY (platform, day));
CREATE TABLE IF NOT EXISTS finds (id INTEGER PRIMARY KEY, url TEXT UNIQUE, platform TEXT, title TEXT, channel TEXT,
  views REAL, published TEXT, source TEXT, note TEXT, hook TEXT, structure TEXT, ending TEXT, factors TEXT, found TEXT);
CREATE TABLE IF NOT EXISTS factors (key TEXT PRIMARY KEY, name TEXT, how TEXT, kind TEXT, state TEXT, locked INTEGER DEFAULT 0,
  n INTEGER DEFAULT 0, ratio REAL, sure TEXT, seen INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS ideas (id INTEGER PRIMARY KEY, title TEXT, hook TEXT, beats TEXT, factors TEXT, due TEXT,
  status TEXT, source TEXT, post TEXT, test INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS log (id INTEGER PRIMARY KEY, at TEXT, text TEXT, why TEXT, factor TEXT, state TEXT, was TEXT,
  n INTEGER DEFAULT 0, status TEXT);
"""


def home() -> Path:
    if os.environ.get("HOOKDNA_HOME"):
        return Path(os.environ["HOOKDNA_HOME"])
    base = Path.home()
    # On an iPad or iPhone an app may only write inside its Documents folder.
    return base / ".hookdna" if os.access(base, os.W_OK) else base / "Documents" / ".hookdna"


def defaults() -> dict:
    by = (date.today() + timedelta(90)).isoformat()
    return {
        "setup": False, "pack": "", "niche": "", "topics": [], "audience": "", "language": "English", "tone": "Clear and curious",
        "platforms": ["youtube"], "channel": "", "region": "",
        "goals": [{"kind": "followers", "platform": "youtube", "target": 1000, "by": by}],
        "times": ["18:00"], "days": [0, 1, 2, 3, 4, 5, 6], "seconds": 35, "bold": 20,
        "research": "auto", "learn": "ask", "plan": "ask", "run_at": "07:00", "paused": False,
        "brain": "none", "researcher": "", "planner": "", "model": "", "calls": 10,
    }


@contextmanager
def db():
    home().mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(home() / ("demo.db" if demo else "hookdna.db"), timeout=10)
    con.row_factory = sqlite3.Row
    try:
        con.executescript(SCHEMA)
        with con:
            yield con
    finally:
        con.close()


def get(con, key: str, default=None):
    row = con.execute("SELECT v FROM kv WHERE k = ?", (key,)).fetchone()
    return json.loads(row[0]) if row else default


def put(con, key: str, value) -> None:
    con.execute("INSERT OR REPLACE INTO kv VALUES (?, ?)", (key, json.dumps(value)))


def settings(con) -> dict:
    return {**defaults(), **get(con, "settings", {})}


def rows(con, sql: str, *args) -> list[dict]:
    out = []
    for r in con.execute(sql, args):
        d = dict(r)
        for k in ("factors", "beats"):
            if k in d:
                d[k] = json.loads(d[k] or "[]")
        out.append(d)
    return out


def secrets() -> dict:
    try:
        return json.loads((home() / "keys.json").read_text("utf-8"))
    except (OSError, ValueError):
        return {}


def set_secret(name: str, value: str) -> None:
    if name not in KEYS:
        raise ValueError("Unknown key.")
    home().mkdir(parents=True, exist_ok=True)
    all_keys = {**secrets(), name: value.strip()}
    path = home() / "keys.json"
    with open(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w", encoding="utf-8") as f:
        json.dump({k: v for k, v in all_keys.items() if v}, f)


def check_settings(new: dict) -> dict:
    """Keep only known settings with sensible values. Raises ValueError."""
    import re
    base, out = defaults(), {}
    clock = re.compile(r"([01]\d|2[0-3]):[0-5]\d").fullmatch
    choice = {"researcher": ("", "local", "cloud"), "planner": ("", "local", "cloud"), "research": ("off", "auto"), "learn": ("off", "ask", "auto"), "plan": ("off", "ask", "auto"),
              "brain": ("none", "claude", "local", "cloud")}
    if new.get("pack"):
        from . import packs
        choice["pack"] = tuple(packs.load())
    span = {"seconds": (5, 600), "bold": (0, 100), "calls": (0, 500)}
    for k, v in new.items():
        if k not in base:
            continue
        ok = type(v) is type(base[k])
        if ok and isinstance(v, str):
            v = v.strip()[:300]
            ok = v in choice[k] if k in choice else bool(clock(v)) if k == "run_at" else True
        elif ok and k in span:
            ok = span[k][0] <= v <= span[k][1]
        elif ok and k == "platforms":
            v = [p for p in PLATFORMS if p in v]
            ok = bool(v)
        elif ok and k == "topics":
            v = [t.strip()[:80] for t in v if isinstance(t, str) and t.strip()][:12]
        elif ok and k == "times":
            ok = 0 < len(v) <= 8 and all(isinstance(t, str) and clock(t) for t in v)
            v = sorted(set(v)) if ok else v
        elif ok and k == "days":
            v = [d for d in range(7) if d in v]
            ok = bool(v)
        elif ok and k == "goals":
            ok = 0 < len(v) <= 8 and all(
                isinstance(g, dict) and g.get("kind") in ("followers", "views", "posts") and g.get("platform") in ("all", *PLATFORMS)
                and type(g.get("target")) in (int, float) and 0 < g["target"] < 1e12 and _is_day(g.get("by")) for g in v)
            v = [{x: g[x] for x in ("kind", "platform", "target", "by")} for g in v] if ok else v
        if not ok:
            raise ValueError(f"That value does not work for {LABELS.get(k, k)}.")
        out[k] = v
    return out


def _is_day(text) -> bool:
    try:
        return bool(date.fromisoformat(text))
    except (TypeError, ValueError):
        return False
