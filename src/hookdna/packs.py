"""Channel packs: one small JSON file per kind of channel. Your own go in the packs folder next to your data."""
from __future__ import annotations
import json
from pathlib import Path

from . import store

WORDS = {"name": 40, "for": 90, "niche": 60, "tone": 60}
MAKE = ("look", "footage", "voice", "sound", "ending")


def problems(p) -> list[str]:
    """What is wrong with a pack, in words for the person who wrote it."""
    if not isinstance(p, dict):
        return ["the file must hold one { } block"]
    out = []

    def words(what, v, size):
        if not isinstance(v, str) or not v.strip() or len(v) > size:
            out.append(f"{what}: write 1 to {size} characters")

    def many(what, v, low, high):
        ok = isinstance(v, list) and low <= len(v) <= high
        if not ok:
            out.append(f"{what}: give {low} to {high}")
        return v if ok else []

    for k, size in WORDS.items():
        words(k, p.get(k), size)
    if type(p.get("seconds")) is not int or not 5 <= p["seconds"] <= 180:
        out.append("seconds: a whole number from 5 to 180")
    for t in many("topics", p.get("topics"), 3, 12):
        words("topics", t, 80)
    for c in many("check", p.get("check"), 1, 5):
        words("check", c, 200)
    factors = many("factors", p.get("factors"), 1, 5)
    for f in factors:
        words("factor name", f.get("name") if isinstance(f, dict) else None, 70)
        words("factor how", f.get("how") if isinstance(f, dict) else None, 300)
    for i in many("ideas", p.get("ideas"), 5, 20):
        if not isinstance(i, dict):
            out.append("ideas: each one is a { } block")
            continue
        words("idea title", i.get("title"), 90)
        if "{t}" not in str(i.get("title")):
            out.append(f"idea title: put {{t}} where the topic goes, in {i.get('title')!r}")
        words("idea hook", i.get("hook"), 200)
        for b in many("idea beats", i.get("beats"), 2, 6):
            words("idea beat", b, 200)
        if not isinstance(i.get("uses"), list) or any(type(u) is not int or not 0 <= u < len(factors) for u in i["uses"]):
            out.append("idea uses: list the numbers of the factors it uses, counted from 0, or []")
    make = p.get("make") if isinstance(p.get("make"), dict) else {}
    for k in MAKE:
        words(f"make {k}", make.get(k), 300)
    return out


def load() -> dict:
    """All packs by key. A broken file of your own is skipped, so it never stops the app."""
    out = {}
    for folder in (Path(__file__).parent / "packs", store.home() / "packs"):
        for f in sorted(folder.glob("*.json")):
            try:
                p = json.loads(f.read_text("utf-8"))
            except (OSError, ValueError):
                continue
            if not problems(p):
                out[f.stem] = p
    return out


def use(con, key: str) -> None:
    """Switch on the factors of this pack, and switch off those of the pack before it."""
    con.execute("UPDATE factors SET state = 'off' WHERE key GLOB 'p-*' AND locked = 0")
    for n, f in enumerate(load()[key]["factors"] if key else []):
        con.execute("INSERT INTO factors (key, name, how, kind, state) VALUES (?, ?, ?, 'own', 'on') "
                    "ON CONFLICT (key) DO UPDATE SET state = CASE locked WHEN 1 THEN state ELSE 'on' END", (f"p-{key}-{n}", f["name"], f["how"]))


def style(key: str) -> str:
    """One line for the brain about the kind of video this channel makes."""
    p = load().get(key)
    return f"Faceless channel, nobody appears on camera. Format: {json.dumps(p['name'])}. Look: {json.dumps(p['make']['look'])}. Ending: {json.dumps(p['make']['ending'])}\n" if p else ""
