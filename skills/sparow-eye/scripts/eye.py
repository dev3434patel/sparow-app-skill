#!/usr/bin/env python3
"""Measure a finished app screen: touch areas, contrast on the real pixels, text sizes, spacing, glass, and what stands out first."""
import argparse
import json
import math
import os
import pathlib
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET
from collections import Counter

from appkit import Problem, contrast, load_json, need, read_picture, run, save, write_png

HERE = pathlib.Path(__file__).resolve().parent
TAP, WORDS, BIG = 48, 4.5, 3


class Report:
    def __init__(self):
        self.must, self.better, self.facts = {}, {}, []

    def add(self, hard, rule, text):
        (self.must if hard else self.better).setdefault(rule, [])
        rows = (self.must if hard else self.better)[rule]
        if text not in rows:
            rows.append(text)


def called(n):
    words = n.get("name") or n.get("text") or ""
    return f"\"{words[:36]}\" ({n['at']})" if words else n["at"]


# ---------- the checks on one view ----------

def touch(data, r):
    taps = [n for n in data["nodes"] if n.get("tap") and not n.get("inline")]
    H = data["size"][1]
    for n in taps:
        x, y, w, h = n.get("hit") or (n["x"], n["y"], n["w"], n["h"])
        inner = any(o is not n and o["x"] >= n["x"] - 1 and o["y"] >= n["y"] - 1 and o["x"] + o["w"] <= n["x"] + n["w"] + 1 and o["y"] + o["h"] <= n["y"] + n["h"] + 1 for o in taps)
        if min(w, h) < TAP - 0.6 and not (inner and min(w, h) >= 40):
            r.add(min(w, h) < 44, "Touch area", f"{called(n)} is {w:.0f} x {h:.0f}, needs {TAP} x {TAP}")
        if not n.get("name") and "name" in n:
            r.add(True, "No name for screen readers", f"{n['at']} at {n['x']:.0f},{n['y']:.0f} has no label")
        if n.get("covered") and not n.get("under"):
            r.add(True, "Covered", f"{called(n)} lies under something else, a finger can't reach it")
        if n["y"] + n["h"] > H - 8 and n["y"] < H and n.get("pinned") and n["w"] < data["size"][0] * 0.98:
            r.add(False, "Screen edge", f"{called(n)} ends {max(0, H - n['y'] - n['h']):.0f} from the bottom edge, where the home bar is")
    for i, a in enumerate(taps):
        for b in taps[i + 1:]:
            ox = min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"])
            oy = min(a["y"] + a["h"], b["y"] + b["h"]) - max(a["y"], b["y"])
            inside = ox >= min(a["w"], b["w"]) - 1 and oy >= min(a["h"], b["h"]) - 1
            if ox > 4 and oy > 4 and not inside and not a.get("under") and not b.get("under"):
                r.add(True, "Touch areas overlap", f"{called(a)} and {called(b)}")
    r.facts.append(f"{len(taps)} touch areas")


def words(data, r, folder):
    nodes = [n for n in data["nodes"] if n.get("text") and n.get("font") and not n.get("icon")]
    sizes = Counter(round(n["font"], 1) for n in nodes)
    big = max(sizes, default=0)
    if big >= 28 and sizes[big] <= 2 and len(sizes) == 5:
        del sizes[big]
    if len(sizes) > 4:
        r.add(len(sizes) > 6, "Text sizes", f"{len(sizes)} sizes ({', '.join(f'{k:g}' for k in sorted(sizes, reverse=True))}), the plan is four")
    for n in nodes:
        if n["font"] < 11.5:
            r.add(n["font"] < 11, "Small text", f"{called(n)} is {n['font']:g}")
        if n.get("cut") and not n.get("dots"):
            r.add(True, "Text cut off", called(n))
    if sizes:
        r.facts.append(f"{len(sizes)} text sizes")
    shot = data.get("bare") or data.get("shot")
    if not shot or not (folder / shot).is_file():
        r.facts.append("no picture, contrast not measured")
        return
    pic, k, done, low = read_picture(folder / shot), data.get("scale", 1), 0, None
    below = sum(bool(n.get("under")) or n["ty"] + n["th"] > data["size"][1] for n in nodes)
    for n in nodes:
        if n.get("stuck"):
            r.add(True, "Text covered", f"{called(n)} lies under a fixed bar and can't be scrolled free")
            continue
        if n.get("under") or n["ty"] + n["th"] > data["size"][1] or n["ty"] < 0 or n["tx"] < 0 or n["tx"] + n["tw"] > data["size"][0] + 1:
            continue
        trim = n["th"] * 0.18 if n["th"] < 2 * n["font"] else 0  # the font box is taller than the letters
        px = pic.box(n["tx"] * k, (n["ty"] + trim) * k, n["tw"] * k, (n["th"] - 2 * trim) * k, 900 if data.get("bare") else 6000)
        if not px:
            continue
        if data.get("bare") and n.get("color"):
            hit = re.findall(r"[\d.]+", n["color"])
            if not n["color"].startswith("rgb") or len(hit) < 3:
                continue
            alpha = float(hit[3]) if len(hit) > 3 else 1
            top = tuple(float(v) for v in hit[:3])
            values = sorted(contrast(tuple(int(top[i] * alpha + c[i] * (1 - alpha)) for i in range(3)), c) for c in px)
            got = values[int(len(values) * 0.05)]
        else:
            base = Counter(tuple(v // 12 for v in c) for c in px).most_common(1)[0][0]
            ground = next(c for c in px if tuple(v // 12 for v in c) == base)
            got = sorted(contrast(c, ground) for c in px)[-max(2, len(px) // 200)]
        large = n["font"] >= 24 or n["font"] >= 18.66 and n.get("weight", 400) >= 700
        goal, done = BIG if large else WORDS, done + 1
        low = got if low is None or got < low else low
        if got < goal - 0.02 and not n.get("off"):
            r.add(True, "Contrast", f"{called(n)} has {got:.1f}:1 at its weakest spot, needs {goal}")
    r.facts.append(f"{done} texts measured on the pixels, weakest {low:.1f}:1" if done else "no text measured")
    if below:
        r.facts.append(f"{below} texts below this screen NOT measured, run again with --scroll {data['size'][1] - 80}")


def edges(data, r, folder):
    """A box or field that is only a line must be seen: 3:1."""
    shot = data.get("shot")
    if not shot or not (folder / shot).is_file():
        return
    pic, k, weak = read_picture(folder / shot), data.get("scale", 1), {}
    for n in data["nodes"]:
        hit = re.findall(r"[\d.]+", n.get("edge") or "")
        if len(hit) < 3 or n.get("under") or n.get("off") or not n["edge"].startswith("rgb"):
            continue
        x, y, w, h = n["edgeAt"]
        if y + h + 3 > data["size"][1] or y < 0 or x < 0:
            continue
        ground, a = pic.at(int((x + w / 2) * k), int((y + h + 2) * k)), float(hit[3]) if len(hit) > 3 else 1
        line = tuple(int(float(hit[i]) * a + ground[i] * (1 - a)) for i in range(3))
        fill = pic.at(int((x + w / 2) * k), int((y + h * 0.8) * k))
        got = max(contrast(line, ground), contrast(fill, ground))
        if got < BIG - 0.02:
            weak.setdefault(round(got, 1), []).append(called(n))
    for got, names in weak.items():
        r.add(True, "Outline too pale", f"{names[0]}" + (f" and {len(names) - 1} more" if len(names) > 1 else "") + f": the line that shows the control has {got}:1, needs {BIG}")


def grid(data, r):
    gaps = Counter(round(v, 1) for n in data["nodes"] for v in n.get("gaps", []))
    odd = {v: c for v, c in gaps.items() if abs(v - round(v / 4) * 4) > 0.3 and v > 2}
    if gaps:
        share = 100 * (1 - sum(odd.values()) / sum(gaps.values()))
        r.facts.append(f"{share:.0f}% of the spacing on the 4 and 8 grid")
        if odd:
            r.add(share < 85, "Off the grid", ", ".join(f"{v:g} ({c}x)" for v, c in sorted(odd.items(), key=lambda x: -x[1])[:8]))


def glass(data, r):
    all_ = [n for n in data["nodes"] if "blur" in n]
    media = [n for n in data["nodes"] if n.get("media") and n["w"] * n["h"] > 0.12 * data["size"][0] * data["size"][1]]
    for n in all_:
        over = any(min(n["x"] + n["w"], m["x"] + m["w"]) - max(n["x"], m["x"]) > n["w"] * 0.5 and min(n["y"] + n["h"], m["y"] + m["h"]) - max(n["y"], m["y"]) > n["h"] * 0.5 for m in media)
        bar = n["w"] > 0.8 * data["size"][0] and n["h"] < 130 and (n["y"] < 70 or n["y"] + n["h"] > data["size"][1] - 90)
        if not over and not bar:
            r.add(True, "Glass without a photo", f"{called(n)}: glass belongs on controls over a photo, video or map. Use a plain surface")
        if n.get("nested"):
            r.add(True, "Glass on glass", called(n))
        if n.get("group", 1) > 3 and n["w"] * n["h"] > 9000:
            r.add(True, "Glass on every card", f"{n['group']} blurred panels like {n['at']} in one row or list")
        if n["blur"] > 40:
            r.add(False, "Heavy blur", f"{called(n)} blurs {n['blur']:g}. 12 to 24 looks the same and costs less")
    if len(all_) > 4:
        r.add(len(all_) > 8, "Many blurred layers", f"{len(all_)} on one screen, cheap phones get slow. Join them into one bar")
    if all_ and data.get("calm") and not data["calm"]["glass"]:
        r.add(False, "No solid version of the glass", "add prefers-reduced-transparency with a solid fill")
    if data.get("calm") and data["calm"]["moves"] and not data["calm"]["motion"]:
        r.add(False, "No calm version of the motion", "add prefers-reduced-motion")
    for n in data["nodes"]:
        for part in re.split(r",(?![^(]*\))", n.get("shadow", "")):
            if "inset" in part or not part.strip():
                continue
            hit = re.search(r"rgba?\(([^)]+)\)", part)
            size = [float(v) for v in re.findall(r"(-?[\d.]+)px", part)]
            if not hit or len(size) < 3 or size[2] < 16:
                continue
            c = [float(v) for v in re.split(r"[,/ ]+", hit.group(1).strip()) if v]
            alpha, chroma = c[3] if len(c) > 3 else 1, max(c[:3]) - min(c[:3])
            if chroma > 60 and alpha > 0.35:
                r.add(True, "Glow too strong", f"{called(n)} glows at {alpha * 100:.0f}%. If you notice it, it is too strong: 8 to 12%")
            elif chroma > 60 and not data.get("dark") and alpha > 0.2:
                r.add(False, "Glow in light mode", f"{called(n)}: use a soft grey shadow in light mode")
            elif chroma <= 60 and alpha > 0.3 and not data.get("dark"):
                r.add(False, "Hard shadow", f"{called(n)} has a shadow of {alpha * 100:.0f}%, soft ones stay under 15%")
    if all_:
        r.facts.append(f"{len(all_)} glass layers")


def layout(data, r):
    wide = [n for n in data["nodes"] if n.get("over")]
    if data.get("page") and data["page"][0] > data["size"][0] + 1:
        r.add(True, "Wider than the screen", f"the page is {data['page'][0]} wide on a {data['size'][0]} screen, pushed by {', '.join(dict.fromkeys(n['at'] for n in wide[:4])) or 'unknown'}")
    if data.get("zoomOff"):
        r.add(True, "Zoom switched off", "remove user-scalable=no and maximum-scale=1")
    for e in data.get("errors", []):
        r.add(True, "Script error", e)


def loudness(data, folder):
    """The squint test: blur the picture, then ask what still stands out from its surroundings."""
    if not data.get("shot") or not (folder / data["shot"]).is_file():
        return []
    pic, W = read_picture(folder / data["shot"]), data["size"][0]
    cols = 48
    small = pic.small(cols)
    rows, unit = len(small), W / cols
    lab = [[(100 * (0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]) / 255, 0.6 * (c[0] - c[1]) / 2.55, 0.6 * (c[1] - c[2]) / 2.55) for c in row] for row in small]
    mean = lambda x0, y0, x1, y1: [sum(v) / max(1, len(v)) for v in zip(*[lab[j][i] for j in range(max(0, y0), min(rows, y1)) for i in range(max(0, x0), min(cols, x1))])] or [0, 0, 0]
    found = []
    for n in data["nodes"]:
        if not (n.get("text") or n.get("tap") or n.get("media")) or n["y"] >= data["size"][1] or n["y"] + n["h"] <= 0:
            continue
        x, y, w, h = (n["tx"], n["ty"], n["tw"], n["th"]) if n.get("text") and not n.get("tap") and "tx" in n else (n["x"], n["y"], n["w"], n["h"])
        if w * h > 0.6 * W * data["size"][1]:
            continue
        a, b, c, d = int(x / unit), int(y / unit), math.ceil((x + w) / unit), math.ceil((y + h) / unit)
        edge = 3
        inner, outer = mean(a, b, c, d), mean(a - edge, b - edge, c + edge, d + edge)
        area = max(1, (c - a) * (d - b))
        whole = max(1, (min(cols, c + edge) - max(0, a - edge)) * (min(rows, d + edge) - max(0, b - edge)))
        if whole <= area:
            continue
        ring = [(o * whole - i * area) / (whole - area) for i, o in zip(inner, outer)]
        gap = math.sqrt(sum((i - o) ** 2 for i, o in zip(inner, ring)))
        found.append((gap * math.sqrt(min(w * h, 0.15 * W * data["size"][1])) / 10, n))
    found.sort(key=lambda f: -f[0])
    seen, best = [], []
    for score, n in found:
        if any(abs(n["x"] + n["w"] / 2 - s["x"] - s["w"] / 2) < 16 and abs(n["y"] + n["h"] / 2 - s["y"] - s["h"] / 2) < 16 for s in seen):
            continue
        seen.append(n)
        best.append((score, n))
    return best


def order(data, folder, r, first):
    best = loudness(data, folder)
    if not best:
        return
    top = best[0][0] or 1
    print("  What stands out when you squint (an estimate, look at the picture too):")
    for place, (score, n) in enumerate(best[:6], 1):
        print(f"    {place}. {100 * score / top:>3.0f}  {called(n)}")
    for place, want in enumerate(first, 1):
        at = next((i for i, (_, n) in enumerate(best, 1) if want.casefold() in " ".join([n.get("name") or "", n.get("text") or "", n["at"]]).casefold()), None)
        if at is None:
            r.add(True, "Order of attention", f"'{want}' should come {place}. but was not found on the first screen")
        elif at > place + 1:
            r.add(at > place + 3, "Order of attention", f"'{want}' should come {place}. but stands out {at}. Make what is above it quieter")


def judge(folder, files, first, marks=True):
    every = Report()
    for f in files:
        data, r = load_json(f), Report()
        for key in ("size", "nodes"):
            if key not in data:
                raise Problem(f"{f} has no '{key}'")
        view = data.get("view", f.stem)
        print(f"\n== {view} ({data['size'][0]} x {data['size'][1]})")
        touch(data, r), layout(data, r)
        if view.startswith(("text", "narrow")):
            for n in data["nodes"]:
                if n.get("text") and n.get("cut") and not n.get("dots"):
                    r.add(True, "Text cut off", called(n))
        else:
            words(data, r, folder), edges(data, r, folder), grid(data, r), glass(data, r)
            order(data, folder, r, first)
        print("  " + ", ".join(r.facts))
        for hard, box in ((True, r.must), (False, r.better)):
            for rule, rows in box.items():
                for row in rows:
                    every.add(hard, rule, f"{row}  [{view}]")
        if marks and data.get("shot"):
            mark(folder, data, r)
    for title, box in (("MUST FIX", every.must), ("BETTER", every.better)):
        if not box:
            continue
        print(f"\n{title}")
        for rule, rows in box.items():
            merged = {}
            for row in rows:
                text, _, view = row.rpartition("  [")
                merged.setdefault(text, []).append(view.rstrip("]"))
            print(f"  {rule} ({len(merged)})")
            for text, views in list(merged.items())[:12]:
                print(f"    - {text}  [{', '.join(views)}]")
            if len(merged) > 12:
                print(f"    … and {len(merged) - 12} more")
    n = sum(len({x.rpartition('  [')[0] for x in rows}) for rows in every.must.values())
    print(f"\nVerdict: {'PASSES, no must-fix' if not n else f'NOT READY, {n} to fix'}. Measured, not judged: beauty, wording and the right idea still need your eyes.")
    save(folder / "result.json", json.dumps({"ready": not n, "must": every.must, "better": every.better}, indent=2, ensure_ascii=False))
    return 1 if n else 0


def mark(folder, data, r):
    """Red frames around the elements with faults."""
    names = " ".join(t for rows in r.must.values() for t in rows)
    hit = [n for n in data["nodes"] if called(n) in names or (n.get("tap") and not n.get("name") and f"{n['at']} at {n['x']:.0f},{n['y']:.0f}" in names)]
    if not hit:
        return
    pic, k = read_picture(folder / data["shot"]), data.get("scale", 1)
    px = bytearray(pic.data)
    for n in hit:
        x0, y0, x1, y1 = (int(max(0, v * k)) for v in (n["x"] - 2, n["y"] - 2, n["x"] + n["w"] + 2, n["y"] + n["h"] + 2))
        for y in range(y0, min(pic.h, y1)):
            for x in (range(x0, min(pic.w, x1)) if y < y0 + 2 * k or y >= y1 - 2 * k else [*range(x0, min(pic.w, int(x0 + 2 * k))), *range(max(0, int(x1 - 2 * k)), min(pic.w, x1))]):
                px[(y * pic.w + x) * 3:(y * pic.w + x) * 3 + 3] = b"\xe5\x1c\x3a"
    write_png(folder / f"{data.get('view', 'screen')}.faults.png", pic.w, pic.h, px)


# ---------- where the data comes from ----------

def web(args):
    url = args.page if re.match(r"https?://|file://", args.page) else need(args.page).resolve().as_uri()
    w, h = (int(v) for v in args.size.lower().split("x"))
    views = [{"name": "light", "w": w, "h": h, "dark": False}, {"name": "dark", "w": w, "h": h, "dark": True}, {"name": "narrow", "w": 320, "h": 568, "dark": False}, {"name": "text-200", "w": w, "h": h, "dark": False, "text": 2}]
    if args.only:
        views = [v for v in views if v["name"] in args.only.split(",")] or views[:1]
    out = pathlib.Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    save(out / "job.json", json.dumps({"url": url, "views": views, "out": str(out), "scale": 2, "wait": args.wait, "scroll": args.scroll}))
    node = shutil.which("node")
    if not node:
        raise Problem("Node.js is missing. Install it with Playwright (npm i playwright), or use `eye.py shot` on a screenshot")
    env = dict(os.environ)
    got = subprocess.run([node, str(HERE / "shoot.mjs"), str(out / "job.json")], stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, timeout=180)
    (out / "job.json").unlink()
    if got.returncode:
        text = got.stderr.decode("utf-8", "replace")
        if "NO_PLAYWRIGHT" in text:
            raise Problem("Playwright is missing here. Run: npm i playwright && npx playwright install chromium. Or use `eye.py shot` on a screenshot")
        raise Problem("the page could not be opened: " + text.strip()[-600:])
    return judge(out, [out / f"{v['name']}.json" for v in views], args.first)


def android(args):
    """uiautomator gives real touch bounds of any Android app: Compose, Views, Flutter or React Native."""
    tree, k = ET.parse(str(need(args.dump))).getroot(), args.density / 160
    nodes, W, H = [], 0, 0
    for e in tree.iter("node"):
        x0, y0, x1, y1 = (int(v) for v in re.findall(r"-?\d+", e.get("bounds", "")) or (0, 0, 0, 0))
        W, H = max(W, x1), max(H, y1)
        if x1 <= x0 or y1 <= y0:
            continue
        n = {"at": (e.get("resource-id") or e.get("class", "")).split("/")[-1].split(".")[-1], "x": x0 / k, "y": y0 / k, "w": (x1 - x0) / k, "h": (y1 - y0) / k}
        if e.get("clickable") == "true" or e.get("checkable") == "true":
            inside = " ".join(filter(None, (c.get("text") or c.get("content-desc") for c in e.iter("node"))))
            n.update(tap=True, name=inside.strip())
        if e.get("text"):
            n.update(text=e.get("text")[:80], tx=n["x"], ty=n["y"], tw=n["w"], th=n["h"], font=16)
        if e.get("class", "").endswith("ImageView"):
            n["media"] = True
        if len(n) > 5:
            nodes.append(n)
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    data = {"view": "android", "size": [round(W / k), round(H / k)], "scale": k, "nodes": nodes}
    if args.shot:
        shutil.copy(str(need(args.shot)), str(out / "android.png"))
        data["shot"] = "android.png"
    for n in nodes:
        n.pop("font", None) if not args.shot else None
    save(out / "android.json", json.dumps(data))
    print("Android gives no font sizes and no spacing, so those are not measured here: use `source` for them.")
    return judge(out, [out / "android.json"], args.first)


def shot(args):
    """Any screenshot, with a list of boxes that you read off it."""
    out, data = pathlib.Path(args.out), load_json(args.boxes)
    pic = read_picture(args.picture)
    out.mkdir(parents=True, exist_ok=True)
    width = data.get("width") or args.width
    k = pic.w / width
    nodes = []
    for n in data["boxes"] if "boxes" in data else []:
        if not all(isinstance(n.get(c), (int, float)) for c in "xywh"):
            raise Problem(f"each box needs x, y, w and h in points: {n}")
        m = dict(n, at=n.get("at") or n.get("name") or n.get("text") or "box")
        if m.get("text"):
            m.update(tx=m["x"], ty=m["y"], tw=m["w"], th=m["h"])
            m.setdefault("font", m["h"] / 1.35)
        nodes.append(m)
    if not nodes:
        raise Problem('write the boxes like {"width": 393, "boxes": [{"name": "Shutter", "x": 160, "y": 700, "w": 72, "h": 72, "tap": true}, {"text": "Photo", "x": 20, "y": 60, "w": 80, "h": 24, "font": 16}]}')
    write_png(out / "screen.png", pic.w, pic.h, pic.data)
    save(out / "screen.json", json.dumps({"view": "screen", "size": [width, round(pic.h / k)], "scale": k, "shot": "screen.png", "nodes": nodes}))
    return judge(out, [out / "screen.json"], args.first)


CODE = {".kt", ".swift", ".dart", ".tsx", ".jsx", ".ts", ".js", ".css", ".scss", ".vue", ".svelte", ".html", ".xml"}
SIZE = [r"fontSize\s*[:=]\s*[\"']?(\d+(?:\.\d+)?)", r"font-size:\s*(\d+(?:\.\d+)?)px", r"\.system\(size:\s*(\d+(?:\.\d+)?)", r"\btext-\[(\d+(?:\.\d+)?)px\]", r"textSize=\"(\d+(?:\.\d+)?)sp\""]
GAP = [r"(?<![\w.])(\d+(?:\.\d+)?)\.dp\b", r"\.padding\((?:\.\w+,\s*)?(\d+(?:\.\d+)?)\)", r"spacing:\s*(\d+(?:\.\d+)?)", r"EdgeInsets\.\w+\((?:\w+:\s*)?(\d+(?:\.\d+)?)", r"(?:padding|margin|gap)\w*\s*[:=]\s*[\"']?(\d+(?:\.\d+)?)", r"\b(?:p|m|gap)[xytrbl]?-\[(\d+(?:\.\d+)?)px\]", r"android:(?:padding|layout_margin)\w*=\"(\d+(?:\.\d+)?)dp\""]
RAW = r"#[0-9a-fA-F]{6,8}\b|#[0-9a-fA-F]{3}\b(?=[\"';\s])|Color\(0x[0-9a-fA-F]{8}\)"
BLUR = r"backdrop-filter|backdrop-blur|BackdropFilter|BlurView|\.ultraThinMaterial|\.thinMaterial|\.regularMaterial|glassEffect|RenderEffect\.createBlur|\.blur\(|hazeEffect|hazeChild"
NAME = [(r"contentDescription\s*=\s*null", "contentDescription = null (right only for decoration)"), (r"user-scalable\s*=\s*no", "zoom switched off"), (r"allowFontScaling=\{false\}", "text scaling switched off"), (r"textScaler:\s*TextScaler\.noScaling|textScaleFactor:\s*1\b", "text scaling switched off"), (r"outline:\s*(?:none|0)\b", "focus ring removed")]


def source(args):
    root = pathlib.Path(args.folder)
    if not root.exists():
        raise Problem(f"there is no folder {root}")
    files = [root] if root.is_file() else sorted(p for p in root.rglob("*") if p.suffix in CODE and p.is_file() and not {"node_modules", "build", "dist", ".git", "Pods", ".dart_tool", ".next"} & set(p.parts))
    sizes, gaps, raw, blur, names = Counter(), {}, {}, [], []
    for f in files:
        try:
            text = f.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        theme = re.search(r"theme|token|color|palette", f.name, re.I)
        for number, line in enumerate(text.splitlines(), 1):
            if len(line) > 2000:
                continue
            spot = f"{f.relative_to(root) if root.is_dir() else f.name}:{number}"
            for p in SIZE:
                sizes.update(float(v) for v in re.findall(p, line))
            for p in GAP:
                for v in map(float, re.findall(p, line)):
                    if v > 2 and v % 4:
                        gaps.setdefault(v, []).append(spot)
            if not theme:
                for v in re.findall(RAW, line):
                    raw.setdefault(v.upper(), []).append(spot)
            blur += [spot] * bool(re.search(BLUR, line))
            names += [f"{spot} {t}" for p, t in NAME if re.search(p, line)]
    print(f"{len(files)} files read in {root}")
    show = lambda d, n=10: "\n".join(f"    {k:g}: " .replace("nan", "") + f"{len(v)}x, {', '.join(v[:3])}" if isinstance(k, float) else f"    {k}: {len(v)}x, {', '.join(v[:3])}" for k, v in sorted(d.items(), key=lambda x: -len(x[1]))[:n])
    print(f"  Text sizes written in the code: {len(sizes)}" + (f" ({', '.join(f'{k:g} ({c}x)' for k, c in sorted(sizes.items(), reverse=True))}). The plan is four" if len(sizes) > 4 else f" ({', '.join(f'{k:g}' for k in sorted(sizes, reverse=True))})" if sizes else ""))
    print(f"  Spacing off the 4 and 8 grid: {sum(map(len, gaps.values()))}" + ("\n" + show(gaps) if gaps else ""))
    print(f"  Colours written outside the theme: {sum(map(len, raw.values()))} ({len(raw)} different)" + ("\n" + show(raw) if raw else ""))
    print(f"  Blur or glass: {len(blur)}" + (f", {', '.join(blur[:8])}" if blur else ""))
    print(f"  To look at: {len(names)}" + ("\n    " + "\n    ".join(names[:12]) if names else ""))
    print("This reads text, not the screen. It misses values built at run time, so measure the running screen too.")
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="do", required=True)
    commands = {"web": web, "android": android, "shot": shot, "source": source}
    for name, text in (("web", "a page, HTML file or local address: light, dark, narrow and 200%% text"), ("android", "a uiautomator dump, with a screenshot"), ("shot", "any screenshot with a list of boxes"), ("source", "read the code of a project")):
        a = sub.add_parser(name, help=text)
        if name == "web":
            a.add_argument("page")
            a.add_argument("--size", default="393x852")
            a.add_argument("--only", help="light, dark, narrow, text-200, separated by commas")
            a.add_argument("--scroll", type=int, default=0, help="move down first, to measure what lies below")
            a.add_argument("--wait", type=int, default=600, help="milliseconds before the picture")
        if name == "android":
            a.add_argument("dump")
            a.add_argument("--shot")
            a.add_argument("--density", type=float, required=True, help="from: adb shell wm density")
        if name == "shot":
            a.add_argument("picture")
            a.add_argument("boxes")
            a.add_argument("--width", type=float, default=390, help="width of the screen in points")
        if name == "source":
            a.add_argument("folder")
        else:
            a.add_argument("--first", action="append", default=[], help="what must stand out first; give it again for second and third")
            a.add_argument("--out", default="eye")
    args = p.parse_args()
    return commands[args.do](args)


if __name__ == "__main__":
    run(main)
