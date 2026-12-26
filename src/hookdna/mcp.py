"""Let Claude be the brain: a small MCP server over standard input and output."""
from __future__ import annotations
import json
import sys

from . import __version__, engine, packs, research, store

TEXT, INT = {"type": "string"}, {"type": "integer"}
FACTOR = {"type": "object", "properties": {"name": TEXT, "how": TEXT}, "required": ["name", "how"]}
IDEA = {"type": "object", "properties": {"title": TEXT, "hook": TEXT, "beats": {"type": "array", "items": TEXT},
                                         "factors": {"type": "array", "items": TEXT}}, "required": ["title", "hook", "beats", "factors"]}


def overview(con, _):
    s = store.settings(con)
    return {"settings": {k: s[k] for k in ("niche", "topics", "audience", "language", "tone", "platforms", "goals", "seconds")},
            "format": packs.style(s["pack"]),
            "factors": store.rows(con, "SELECT key, name, how, state, locked, n AS your_posts, ratio, sure, seen AS seen_in_videos FROM factors"),
            "best_posts": store.rows(con, "SELECT platform, title, views, published FROM posts WHERE id != 'Total' ORDER BY views DESC LIMIT 15"),
            "free_slots": engine.free_slots(con)}


def finds(con, _):
    return store.rows(con, "SELECT id, url, platform, title, note, hook FROM finds ORDER BY hook IS NULL DESC, id DESC LIMIT 30")


def add_video(con, a):
    research.add_find(con, a["url"], a.get("note", ""))
    return "Added."


def study(con, a):
    research.save_analysis(con, a["id"], a)
    return "Saved."


def ideas(con, a):
    keys = {r[0] for r in con.execute("SELECT key FROM factors")}
    good = [({**i, "factors": [k for k in i.get("factors", []) if k in keys]}, False) for i in a["ideas"] if str(i.get("title", "")).strip()]
    return f"{engine.fill(con, good, 'claude')} ideas added to the plan."


def suggest(con, a):
    f = con.execute("SELECT * FROM factors WHERE key = ?", (a["key"],)).fetchone()
    if not f or a["state"] not in ("on", "off"):
        raise ValueError("Unknown factor or state.")
    if f["locked"]:
        raise ValueError("The user locked this factor.")
    engine.change(con, dict(f), a["state"], "Claude: " + a["why"][:300], f["n"], "waiting")
    return "Suggested. The user decides in the dashboard."


TOOLS = {
    "overview": (overview, "Read the user's niche, goals, viral factors with evidence, best posts and free posting slots. Call this first.", {}, []),
    "list_videos": (finds, "List videos to study. Those with hook null have not been studied.", {}, []),
    "add_video": (add_video, "Add a public video worth studying, by link.", {"url": TEXT, "note": TEXT}, ["url"]),
    "save_study": (study, "Save what makes one listed video work. Reuse factor names from overview when they fit. Say only what you really know.",
                   {"id": INT, "hook": TEXT, "structure": TEXT, "ending": TEXT, "factors": {"type": "array", "items": FACTOR}}, ["id", "hook", "factors"]),
    "add_ideas": (ideas, "Put original video ideas into the free slots. Use factor keys from overview. Never copy a video or invent facts.",
                  {"ideas": {"type": "array", "items": IDEA}}, ["ideas"]),
    "suggest_factor": (suggest, "Suggest switching a factor on or off, with evidence. The user decides.", {"key": TEXT, "state": {"type": "string", "enum": ["on", "off"]}, "why": TEXT}, ["key", "state", "why"]),
}


def call(name: str, args: dict) -> dict:
    try:
        with store.db() as con:
            engine.seed(con)
            out = TOOLS[name][0](con, args)
        return {"content": [{"type": "text", "text": out if isinstance(out, str) else json.dumps(out, ensure_ascii=False)}]}
    except (ValueError, KeyError, TypeError, AttributeError) as e:
        return {"content": [{"type": "text", "text": f"Not done: {e}"}], "isError": True}


def answer(m: dict):
    how, p = m.get("method"), m.get("params") or {}
    if how == "initialize":
        return {"protocolVersion": p.get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {}},
                "serverInfo": {"name": "hookdna", "version": __version__}}
    if how == "tools/list":
        return {"tools": [{"name": n, "description": d, "inputSchema": {"type": "object", "properties": props, "required": need}}
                          for n, (_, d, props, need) in TOOLS.items()]}
    if how == "tools/call" and p.get("name") in TOOLS:
        return call(p["name"], p.get("arguments") or {})
    return {} if how == "ping" else None


def main() -> None:
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    for line in sys.stdin:
        try:
            m = json.loads(line)
        except ValueError:
            continue
        if not isinstance(m, dict) or "id" not in m or "method" not in m:
            continue
        r = answer(m)
        out = {"result": r} if r is not None else {"error": {"code": -32601, "message": "Unknown method or tool"}}
        print(json.dumps({"jsonrpc": "2.0", "id": m["id"], **out}), flush=True)
