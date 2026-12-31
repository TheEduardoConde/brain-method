"""python -m unittest discover -s tests"""
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[1] / "plugins" / "brain-method"
TOOL = PLUGIN / "scripts" / "brain.py"


class Brain(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "My brain"
        self.root.mkdir()

    def tearDown(self):
        self.temp.cleanup()

    def run_tool(self, *args, code=0, tool=TOOL):
        done = subprocess.run([sys.executable, str(tool), "--root", str(self.root), *args], capture_output=True, text=True,
                              encoding="utf-8", env={**os.environ, "BRAIN_TODAY": "2026-12-31"})
        self.assertEqual(done.returncode, code, done.stdout + done.stderr)
        return done.stdout + done.stderr

    def init(self):
        return self.run_tool("init", "--name", "Vendors", "--purpose", "Renew on time", "--source", "../Contracts")

    def state(self):
        return json.loads((self.root / "_ai/state.json").read_text(encoding="utf-8"))

    def test_init_keeps_existing_rules_and_memory(self):
        (self.root / "AGENTS.md").write_text("# Mine\nKeep this.\n", encoding="utf-8")
        self.init()
        self.run_tool("add", "Call Legal")
        rules = (self.root / "AGENTS.md").read_text(encoding="utf-8")
        self.assertTrue(rules.startswith("# Mine\nKeep this."))
        self.assertIn("../Contracts", rules)
        self.assertNotIn("{{", rules)
        self.assertIn("Already a brain", self.run_tool("init", "--name", "Other"))
        self.assertEqual(rules, (self.root / "AGENTS.md").read_text(encoding="utf-8"))
        self.assertEqual(self.state()["name"], "Vendors")
        self.assertEqual(len(self.state()["items"]), 1)

    def test_copy_inside_the_brain_works_alone(self):
        self.init()
        inner = self.root / "_ai/tools/brain.py"
        self.run_tool("add", "From the copy", tool=inner)
        self.run_tool("init", tool=inner)
        self.assertEqual(self.state()["items"][0]["title"], "From the copy")

    def test_many_sessions_saving_at_once_lose_nothing(self):
        self.init()
        with ThreadPoolExecutor(8) as pool:
            list(pool.map(lambda n: self.run_tool("add", f"Item {n}"), range(16)))
        items = self.state()["items"]
        self.assertEqual({i["title"] for i in items}, {f"Item {n}" for n in range(16)})
        self.assertEqual(len({i["id"] for i in items}), 16)
        self.assertFalse((self.root / "_ai/.lock").exists())

    def test_late_is_computed_and_never_stored(self):
        self.init()
        self.run_tool("add", "Legal review", "--mover", "Legal", "--chase", "2026-12-28")
        self.run_tool("add", "Old", "--due", "2026-12-01")
        out = self.run_tool("status")
        self.assertIn("CHASE NOW", out)
        self.assertIn("OVERDUE", out)
        self.assertNotIn("OVERDUE", (self.root / "_ai/STATUS.md").read_text(encoding="utf-8"))
        problems = self.run_tool("check", code=2)
        self.assertIn("chase date 2026-12-28", problems)
        self.assertIn("nothing under 'Pick up here'", problems)

    def test_resume_tracks_are_separate(self):
        self.init()
        self.run_tool("resume", "Fabrikam", "Finish section 4")
        self.run_tool("resume", "Tailspin", "Ask for a date")
        self.run_tool("resume", "tailspin", "Confirm the date")
        self.assertEqual([r["text"] for r in self.state()["resume"]], ["Confirm the date", "Finish section 4"])
        self.run_tool("resume", "Tailspin", "--drop")
        self.assertEqual(len(self.state()["resume"]), 1)

    def test_decision_closes_its_item_and_ids_are_not_reused(self):
        self.init()
        self.run_tool("add", "Contoso", "--ask", "Renew?", "--option", "Yes", "--option", "No", "--pick", "2", "--why", "price")
        self.assertIn("2. No (recommended: price)", self.run_tool("status"))
        self.run_tool("decide", "Leave Contoso", "--why", "price", "--closes", "t1")
        self.assertIn("- 2026-12-31: Leave Contoso. Why: price (T1)", (self.root / "_ai/decisions.md").read_text(encoding="utf-8"))
        self.assertIn("T1 Contoso", (self.root / "_ai/history.md").read_text(encoding="utf-8"))
        self.assertIn("T2", self.run_tool("add", "Next"))

    def test_set_changes_only_what_is_named(self):
        self.init()
        self.run_tool("add", "A", "--due", "2027-01-05", "--note", "keep", "--critical")
        self.run_tool("set", "T1", "--due", "2027-02-01")
        item = self.state()["items"][0]
        self.assertEqual((item["due"], item["note"], item["critical"]), ("2027-02-01", "keep", True))

    def test_lessons_count_repeats(self):
        self.init()
        self.run_tool("lesson", "Check notice periods", "--evidence", "missed one")
        self.assertIn("propose one", self.run_tool("lesson", "--again", "L1", "--evidence", "again"))
        self.assertIn("seen 2", self.run_tool("status"))

    def test_bad_input_stops_without_saving(self):
        self.init()
        before = (self.root / "_ai/state.json").read_bytes()
        self.run_tool("add", "x", "--due", "Friday", code=2)
        self.run_tool("add", "x", "--ask", "Which?", "--option", "one", code=1)
        self.run_tool("close", "T9", "done", code=1)
        self.assertEqual(before, (self.root / "_ai/state.json").read_bytes())
        (self.root / "_ai/state.json").write_text("{broken", encoding="utf-8")
        self.run_tool("add", "x", code=1)
        self.assertEqual("{broken", (self.root / "_ai/state.json").read_text(encoding="utf-8"))

    def test_board_text_cannot_become_code(self):
        self.init()
        self.run_tool("add", "</script><script>alert(1)</script>")
        page = (self.root / "board.html").read_text(encoding="utf-8")
        self.assertNotIn("<script>alert", page)
        data = re.search(r'type="application/json">(.*?)</script>', page, re.S).group(1)
        self.assertEqual(json.loads(data)["items"][0]["title"], "</script><script>alert(1)</script>")
        self.assertNotRegex(page, r"https?://")

    def test_conflict_copy_is_reported(self):
        self.init()
        (self.root / "_ai/state-LAPTOP.json").write_text("{}", encoding="utf-8")
        self.assertIn("conflict copy", self.run_tool("check", code=2))


class Package(unittest.TestCase):
    def test_skills_and_manifests(self):
        manifest = json.loads((PLUGIN / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
        market = json.loads((PLUGIN.parents[1] / ".agents/plugins/marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["name"], market["plugins"][0]["name"])
        skills = sorted((PLUGIN / "skills").glob("*/SKILL.md"))
        self.assertEqual(len(skills), 9)
        rules = (PLUGIN / "scripts/AGENTS.template.md").read_text(encoding="utf-8")
        for skill in skills:
            text = skill.read_text(encoding="utf-8")
            head = re.match(r"---\nname: (.+)\ndescription: (Use when .+)\n---\n", text)
            self.assertTrue(head, skill)
            self.assertEqual(head.group(1), skill.parent.name)
            self.assertLess(len(head.group(2)), 1024)
            if skill.parent.name not in ("create-brain", "how-we-work"):
                self.assertIn(f"`{skill.parent.name}`", rules)


if __name__ == "__main__":
    unittest.main()
