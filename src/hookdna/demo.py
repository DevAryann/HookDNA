"""Made-up numbers, so every screen can be tried before anything is connected."""
from __future__ import annotations
import json
import math
from datetime import date, timedelta

from . import engine, packs, research, store

TITLES = ["Why do bridges have gaps?", "How a zip never slips", "Ice in salt water: which melts first?", "3 things a lock hides", "Then and now: one street",
          "Bread rising, close up", "Can paper hold a brick?", "How noise cancelling works", "A walk through the old mill", "Why planes leave white lines",
          "7 days of one candle", "What is inside a golf ball?", "Making a wooden spoon", "Cheap or expensive glue: can you tell?", "The lighthouse at night"]
STUDIED = [
    ("Why this glass never breaks", "The hammer is already falling in frame one", [("Start in the middle of the action", "Begin one second before the big moment."), ("Hide the answer until the last line", "Show the question early and keep the answer back.")]),
    ("I dropped it from 30 metres", "A countdown over the drop", [("Start in the middle of the action", ""), ("A timer on screen", "Show time running out.")]),
    ("The knot that ties itself", "Hands move before any words", [("Start in the middle of the action", ""), ("Last frame joins the first", "End where you began, so it loops.")]),
    ("What honey does in water", "One drop, filmed very close", [("Hide the answer until the last line", ""), ("Last frame joins the first", "")]),
]


def build() -> None:
    """Fill an empty sample database. The person's own numbers are never touched."""
    with store.db() as con:
        for t in ("kv", "posts", "gains", "counts", "finds", "factors", "ideas", "log"):
            con.execute(f"DELETE FROM {t}")
        by = (date.today() + timedelta(90)).isoformat()
        store.put(con, "settings", {
            "setup": True, "pack": "how", "niche": "How everyday things work", "topics": ["zips", "glue", "bridges", "old clocks", "bread"],
            "platforms": ["youtube", "facebook", "instagram"], "times": ["12:30", "18:00"],
            "goals": [{"kind": "followers", "platform": "youtube", "target": 3000, "by": by}, {"kind": "views", "platform": "all", "target": 900000, "by": by},
                      {"kind": "posts", "platform": "all", "target": 400, "by": by}]})
        engine.seed(con)
        packs.use(con, "how")
        for p, place in enumerate(("youtube", "facebook", "instagram")):
            for i in range(45):
                title = TITLES[(i * 7 + p) % 15] + ("" if i < 15 else f" (part {i // 15 + 1})")
                sec = 22 + (i * 11 + p * 5) % 38
                lift = (2.1 if "?" in title else 1) * (1.5 if sec < 35 else 1) * (1 + 0.5 * math.sin(i * 2.3 + p))
                views = round((2400, 700, 1100)[p] * lift)
                day = date.today() - timedelta(4 + i)
                con.execute("INSERT INTO posts VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, '')",
                            (place, f"demo{i}", title, f"{day}T{12 + (i * 5) % 9:02}:00", sec, views, views // 24, views // 210, views // 160, 44 + (i * 13) % 45 if not p else None))
        for d in range(60):
            grow = 1 + (60 - d) / 45
            con.execute("INSERT INTO gains VALUES ('youtube', ?, ?, ?)", ((date.today() - timedelta(d + 1)).isoformat(),
                        round(1900 * grow * (1 + 0.3 * math.sin(d * 0.9))), max(0, round(9 * grow * (1 + 0.5 * math.sin(d * 1.7))))))
        con.execute("INSERT INTO counts VALUES ('youtube', ?, 1289)", ((date.today() - timedelta(1)).isoformat(),))
        for i, (title, hook, factors) in enumerate(STUDIED, 1):
            con.execute("INSERT INTO finds (id, url, platform, title, source, found) VALUES (?, ?, 'youtube', ?, 'you', ?)",
                        (i, f"https://www.youtube.com/watch?v=sample{i}", title, date.today().isoformat()))
            research.save_analysis(con, i, {"hook": hook, "structure": "One change every two seconds", "ending": "The answer, then a cut",
                                            "factors": [{"name": n, "how": h} for n, h in factors]})
        con.execute("UPDATE factors SET state = 'off' WHERE key = 'question'")
        con.execute("UPDATE factors SET locked = 1 WHERE key = 'mystery'")
        engine.learn(con)
        engine.fill(con, engine.starters(con, 9), "starter")
        con.execute("UPDATE ideas SET status = 'approved' WHERE id IN (1, 2, 4)")
        con.execute("UPDATE ideas SET status = 'made' WHERE id = 1")
        store.put(con, "last", {"at": f"{date.today()}T07:00", "did": ["6 videos found", "4 studied", "9 ideas added"], "trouble": []})
