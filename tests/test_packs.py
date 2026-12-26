import json
import unittest
from pathlib import Path

from base import ROOT, Fresh
from hookdna import engine, packs, store

FILES = sorted((ROOT / "src/hookdna/packs").glob("*.json"))


class Packs(Fresh):
    def test_every_pack_is_complete(self):
        readme = (ROOT / "README.md").read_text("utf-8")
        names = []
        for f in FILES:
            p = json.loads(f.read_text("utf-8"))
            self.assertEqual(packs.problems(p), [], f.name)
            self.assertIn(p["name"], readme, "Add the pack to the table in README.md")
            self.assertRegex(f.stem, r"^[a-z0-9]+(-[a-z0-9]+)*$")
            names.append(p["name"])
        self.assertEqual(len(set(names)), len(names))
        shapes = [i["title"] for f in FILES for i in json.loads(f.read_text("utf-8"))["ideas"]]
        self.assertEqual(len(set(shapes)), len(shapes), "Two packs share a title")

    def test_mistakes_are_explained(self):
        p = json.loads(FILES[0].read_text("utf-8"))
        self.assertTrue(packs.problems([]))
        for change in ({"topics": "x"}, {"seconds": True}, {"make": None}, {"factors": [1]}, {"ideas": [1] * 5},
                       {"ideas": [{**i, "title": "No topic"} for i in p["ideas"]]}, {"ideas": [{**i, "uses": [9]} for i in p["ideas"]]}):
            self.assertTrue(packs.problems({**p, **change}), change)

    def test_own_folder(self):
        own = Path(store.home() / "packs")
        own.mkdir()
        (own / "mine.json").write_text(json.dumps({**json.loads(FILES[0].read_text("utf-8")), "name": "Mine"}), "utf-8")
        (own / "broken.json").write_text("{", "utf-8")
        self.assertEqual(packs.load()["mine"]["name"], "Mine")
        self.assertNotIn("broken", packs.load())

    def test_switching(self):
        with store.db() as con:
            engine.seed(con)
            packs.use(con, "maps")
            store.put(con, "settings", {"pack": "maps", "topics": ["Peru"], "niche": "x"})
            made = engine.starters(con, 7)
            self.assertEqual(len(made), 7)
            self.assertTrue(any("p-maps-0" in i["factors"] for i, _ in made))
            self.assertTrue(all("Peru" in i["title"] for i, _ in made))
            con.execute("UPDATE factors SET locked = 1 WHERE key = 'p-maps-0'")
            packs.use(con, "quiz")
            state = {r["key"]: r["state"] for r in con.execute("SELECT key, state FROM factors")}
            self.assertEqual((state["p-maps-0"], state["p-maps-1"], state["p-quiz-0"]), ("on", "off", "on"))
            self.assertEqual(state["mystery"], "on")
            with self.assertRaises(ValueError):
                store.check_settings({"pack": "none-such"})
            self.assertEqual(store.check_settings({"pack": ""}), {"pack": ""})


if __name__ == "__main__":
    unittest.main()
