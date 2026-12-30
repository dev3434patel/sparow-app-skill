"""Every tool is run the way a person runs it: python3 script arguments, in an empty folder."""
import importlib.util
import io
import json
import pathlib
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zipfile
import zlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILLS = sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir())


def png(w, h, at):
    raw = b"".join(b"\0" + b"".join(bytes(at(x, y)) for x in range(w)) for y in range(h))
    part = lambda kind, data: struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    return b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + part(b"IDAT", zlib.compress(raw)) + part(b"IEND", b"")


class Base(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.w = pathlib.Path(self._dir.name)

    def tearDown(self):
        self._dir.cleanup()

    def put(self, name, data):
        path = self.w / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(data, bytes):
            path.write_bytes(data)
        elif isinstance(data, str):
            path.write_bytes(data.encode("utf-8"))
        else:
            path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return name

    def get(self, name):
        return (self.w / name).read_text(encoding="utf-8")

    def go(self, skill, *args):
        r = subprocess.run([sys.executable, str(ROOT / "skills" / f"sparow-{skill}" / "scripts" / f"{skill}.py"), *map(str, args)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, cwd=str(self.w))
        out = r.stdout.decode("utf-8", "replace")
        self.assertNotIn("Traceback", out)
        return out


class Package(Base):
    def test_every_skill_is_complete(self):
        self.assertEqual(len(SKILLS), 5)
        for s in SKILLS:
            text = (s / "SKILL.md").read_text(encoding="utf-8")
            head = re.match(r"---\nname: (\S+)\ndescription: (.+)\n---\n", text)
            self.assertTrue(head, s.name)
            self.assertEqual(head.group(1), s.name)
            self.assertLessEqual(len(head.group(2)), 1024)
            for script in re.findall(r"<skill-folder>/scripts/([\w.]+)", text):
                self.assertTrue((s / "scripts" / script).is_file(), f"{s.name}: {script}")
            for link in re.findall(r"\]\((references/[^)]+)\)", text):
                self.assertTrue((s / link).is_file(), f"{s.name}: {link}")

    def test_shared_helper_is_the_same_everywhere(self):
        master = (ROOT / "tools" / "appkit.py").read_bytes()
        for copy in (ROOT / "skills").rglob("appkit.py"):
            self.assertEqual(copy.read_bytes(), master, str(copy))

    def test_a_missing_file_is_a_clear_message(self):
        self.assertIn("Problem", self.go("states", "check", "no.json"))
        self.assertIn("Problem", self.go("eye", "source", "nowhere"))
        self.assertIn("Problem", self.go("tokens", "check", "no.json"))


class Tokens(Base):
    def test_every_brand_colour_gives_readable_pairs(self):
        for i, colour in enumerate(["#0FB5A6", "#FFD400", "#111111", "#F5F5F5", "#E4002B", "#7CFC00"]):
            out = self.go("tokens", "make", "--brand", colour, "--out", f"d{i}")
            self.assertIn("every pair passes", out, colour)
        for name in ("tokens.json", "tokens.css", "Theme.swift", "Theme.kt", "theme.dart", "theme.ts"):
            self.assertTrue((self.w / "d0" / name).is_file(), name)

    def test_a_pale_text_colour_is_found(self):
        self.go("tokens", "make", "--brand", "#0FB5A6", "--out", "d")
        t = json.loads(self.get("d/tokens.json"))

        def pale(x):
            return {k: pale(v) if isinstance(v, dict) else ("#C8C8C8" if k == "text-soft" else v) for k, v in x.items()}
        self.put("d/tokens.json", pale(t))
        self.assertIn("text-soft", self.go("tokens", "check", "d/tokens.json"))

    def test_scrim_for_a_white_photo(self):
        self.put("white.png", png(40, 40, lambda x, y: (255, 255, 255)))
        self.assertRegex(self.go("tokens", "photo", "white.png"), r"black scrim of 5\d%")


class States(Base):
    def test_open_states_and_empty_phrases(self):
        self.go("states", "plan", "Feed", "--out", "s.json")
        self.assertIn("NOT READY", self.go("states", "check", "s.json"))
        plan = json.loads(self.get("s.json"))
        for state in plan["Feed"].values():
            state.update(shows="the list", words="Your posts are safe on this phone.", action="Try again")
        self.put("s.json", plan)
        self.assertIn("Every state has an answer", self.go("states", "check", "s.json"))
        plan["Feed"]["error"]["words"] = "Oops, something went wrong"
        plan["Feed"]["offline"]["action"] = ""
        self.put("s.json", plan)
        out = self.go("states", "check", "s.json")
        self.assertIn("does not say what happened", out)
        self.assertIn("Feed / offline: the way out is missing", out)

    def test_hard_data_keeps_ids_dates_and_links(self):
        self.put("a.json", {"user": {"name": "Asha", "avatarUrl": "https://x.example/a.png"}, "items": [{"id": 7, "title": "Bread", "price": 2.5, "createdAt": "2026-01-01"}]})
        self.go("states", "data", "a.json", "--out", "h")
        german = json.loads(self.get("h/text-german.json"))["items"][0]
        self.assertEqual((german["id"], german["createdAt"]), (7, "2026-01-01"))
        self.assertGreater(len(german["title"]), 30)
        many = json.loads(self.get("h/list-many.json"))["items"]
        self.assertEqual(len({m["id"] for m in many}), 300)
        self.assertEqual(json.loads(self.get("h/list-none.json"))["items"], [])


class Eye(Base):
    def shot(self, colour, boxes):
        self.put("s.png", png(390, 200, lambda x, y: colour if 20 <= x < 100 and 20 <= y < 40 and (x // 3 + y // 3) % 2 else (255, 255, 255)))
        self.put("b.json", {"width": 390, "boxes": boxes})
        return self.go("eye", "shot", "s.png", "b.json")

    def test_small_button_and_pale_words(self):
        out = self.shot((190, 190, 190), [{"name": "Close", "x": 340, "y": 10, "w": 31, "h": 31, "tap": True}, {"text": "Your story", "x": 20, "y": 20, "w": 80, "h": 20, "font": 14}])
        self.assertIn("31 x 31, needs 48 x 48", out)
        self.assertIn("needs 4.5", out)
        self.assertIn("NOT READY", out)

    def test_a_good_screen_passes(self):
        self.assertIn("PASSES", self.shot((20, 20, 20), [{"name": "Close", "x": 330, "y": 80, "w": 48, "h": 48, "tap": True}, {"text": "Your story", "x": 20, "y": 20, "w": 80, "h": 20, "font": 14}]))

    def test_android_dump(self):
        self.put("w.xml", '<hierarchy><node class="android.widget.FrameLayout" bounds="[0,0][1080,2340]"><node class="android.widget.ImageView" clickable="true" content-desc="" text="" bounds="[40,100][124,184]"/></node></hierarchy>')
        out = self.go("eye", "android", "w.xml", "--density", 420)
        self.assertIn("32 x 32", out)
        self.assertIn("no label", out)

    def test_source(self):
        self.put("src/A.kt", "Text(\"a\", fontSize = 13.sp)\nBox(Modifier.padding(7.dp).blur(3.dp))\nIcon(x, contentDescription = null)\nval c = Color(0xFF8E2DE2)\n")
        out = self.go("eye", "source", "src")
        for part in ("7: 1x", "Blur or glass: 1", "contentDescription = null", "0XFF8E2DE2"):
            self.assertIn(part, out)

    def test_web_page(self):
        node = shutil.which("node")
        if not node or subprocess.run([node, "-e", "require('playwright')"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode:
            self.skipTest("needs Node.js with Playwright")
        self.put("p.html", """<!doctype html><html lang=en><meta name=viewport content="width=device-width"><style>body{margin:0;padding:16px 0;box-sizing:border-box;overflow:hidden;font:16px sans-serif;height:852px}
            .vh{position:absolute;width:1px;height:1px;overflow:hidden}.bar{position:fixed;bottom:0;left:0;right:0;height:96px;background:#fff}.box{width:48px;height:48px;border:2px solid #ddd;background:none}</style>
            <p style="color:#bbb;margin:0 16px">Pale words</p><p style="margin:16px">Good words<span class=vh>for readers only</span></p><button style="width:30px;height:30px;margin:16px" aria-label="Close"></button>
            <button class=box aria-label="Pick"></button><p style="position:absolute;top:800px;left:16px">Hidden terms</p><div class=bar></div>""")
        out = self.go("eye", "web", "p.html", "--only", "light")
        for part in ('"Pale words"', "30 x 30", "Outline too pale", '"Hidden terms"', "Text covered"):
            self.assertIn(part, out)
        for part in ('"Good words"', "readers only"):
            self.assertNotIn(part, out.split("MUST FIX")[1])


class Studio(Base):
    def test_blind_vote(self):
        for name in ("calm", "bold"):
            self.put(f"{name}.png", png(4, 4, lambda x, y: (0, 0, 0)))
        self.go("studio", "blind", "calm.png", "bold.png")
        self.assertNotIn("calm", self.get("vote/ASK.md"))
        key = json.loads(self.get("vote/key.json"))
        for who in "ab":
            self.put(f"vote/votes-{who}.json", {n: dict({k: 5 if src == "bold.png" else 3 for k in ("first", "clear", "own", "craft", "fit")}, fault="") for n, src in key.items()})
        out = self.go("studio", "tally", "vote")
        self.assertRegex(out, r"^5\.00  bold")
        self.assertIn("A clear choice", out)

    def test_gate(self):
        self.put("eye/result.json", {"must": {}})
        self.put("same.json", {"by": "x", "made_by": "x", "must": []})
        self.put("ok.json", {"by": "critic", "made_by": "x", "must": []})
        self.assertIn("maker can't be the critic", self.go("studio", "gate", "--eye", "eye", "--critic", "same.json"))
        self.assertIn("NOT READY", self.go("studio", "gate", "--eye", "eye"))
        self.assertIn("never measured", self.go("studio", "gate", "--eye", "other", "--critic", "ok.json"))
        self.assertRegex(self.go("studio", "gate", "--eye", "eye", "--critic", "ok.json"), r"^READY")
        self.put("eye/result.json", {"must": {"Contrast": ["Save has 2.1:1"]}})
        self.assertIn("1 measured faults", self.go("studio", "gate", "--eye", "eye", "--critic", "ok.json"))


class Pages(unittest.TestCase):
    def test_downloads_match_the_skills(self):
        spec = importlib.util.spec_from_file_location("build", ROOT / "tools/build.py")
        build = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(build)
        for folder in sorted((ROOT / "skills").iterdir()):
            zipped = zipfile.ZipFile(ROOT / "downloads" / f"{folder.name}.zip")
            fresh = zipfile.ZipFile(io.BytesIO(build.pack(folder)))
            self.assertEqual({n: zipped.read(n) for n in zipped.namelist()}, {n: fresh.read(n) for n in fresh.namelist()}, folder.name)
            self.assertIn(f"{folder.name}/SKILL.md", zipped.namelist())

    def test_links_in_the_pages_exist(self):
        for page in [ROOT / "README.md", *(ROOT / "docs").rglob("*.md")]:
            text = page.read_text(encoding="utf-8")
            for link in re.findall(r"\]\(([^)#\s]+)[^)]*\)|(?:src|href)=\"([^\"#]+)", text):
                link = link[0] or link[1]
                if "://" not in link:
                    self.assertTrue((page.parent / link).exists(), f"{page.name}: {link}")


if __name__ == "__main__":
    unittest.main()
