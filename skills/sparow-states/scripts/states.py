#!/usr/bin/env python3
"""Plan every state of an app screen, and make the hard test data that breaks layouts."""
import argparse
import copy
import json
import pathlib
import re

from appkit import Problem, load_json, run, save

STATES = {
    "first": "first use, nothing there yet", "loading": "data is on its way", "slow": "it takes longer than 10 seconds", "empty": "search or filter finds nothing",
    "one": "exactly one item", "many": "hundreds of items", "long": "long names, German words, Hindi, no spaces", "big-text": "text size 200%", "error": "the server says no",
    "offline": "no connection", "no-access": "permission refused (camera, photos, location, notifications)", "missing": "no photo, no price, no name", "wrong-input": "the person typed something that can't work",
    "sending": "after the tap, before the answer", "done": "it worked", "undo": "it was a mistake", "back": "back, app closed or call comes in the middle", "rtl": "Arabic, Hebrew or Urdu, mirrored", "wide": "tablet, fold, landscape"}
LONG = {
    "long": lambda s: (s + " ") * max(2, 70 // max(1, len(s))) + s, "german": lambda s: "Rindfleischetikettierungsüberwachungsaufgaben " + s, "hindi": lambda s: "राष्ट्रीय विश्वविद्यालय प्रवेश परीक्षा के आवेदन की स्थिति",
    "arabic": lambda s: "مرحبا بك في التطبيق، هذه رسالة أطول من المعتاد", "nospace": lambda s: "W" * 48, "emoji": lambda s: "👩🏽‍🚀🎉 " + s, "blank": lambda s: ""}
KEEP = re.compile(r"(^|_|\b)(id|ids|uuid|key|slug|type|kind|status|state|url|uri|href|src|image|photo|avatar|icon|colou?r|email|phone|currency|locale|lang|date|time|created|updated|at)($|_|\b)", re.I)
WEB = re.compile(r"^(https?://|/|\.{1,2}/|#[0-9a-f]{3,8}$|\d{4}-\d\d-\d\d|[\w.-]+\.(png|jpe?g|webp|svg|gif)$)", re.I)


def walk(value, change, key=""):
    if isinstance(value, dict):
        return {k: walk(v, change, k) for k, v in value.items()}
    if isinstance(value, list):
        return [walk(v, change, key) for v in value]
    return change(key, value)


def split(key):
    return re.sub(r"(?<=[a-z])(?=[A-Z])", "_", key)


def lists(value, change):
    if isinstance(value, dict):
        return {k: lists(v, change) for k, v in value.items()}
    if isinstance(value, list):
        return change([lists(v, change) for v in value])
    return value


def data(args):
    base, out = load_json(args.file), pathlib.Path(args.out)
    made = {}
    for name, new in LONG.items():
        made[f"text-{name}"] = walk(base, lambda k, v, new=new: new(v) if isinstance(v, str) and v and not KEEP.search(split(k)) and not WEB.match(v) else v)
    number = lambda n: walk(base, lambda k, v: n(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and not KEEP.search(split(k)) else v)
    made["number-zero"], made["number-huge"], made["number-minus"] = number(lambda v: 0), number(lambda v: 98765432.1 if isinstance(v, float) else 98765432), number(lambda v: -abs(v) or -1)
    made["picture-missing"] = walk(base, lambda k, v: None if isinstance(v, str) and re.search(r"image|photo|avatar|icon|cover|thumb|picture", k, re.I) else "https://invalid.example/missing.jpg" if isinstance(v, str) and re.match(r"https?://.*\.(png|jpe?g|webp)", v) else v)

    def grow(items):
        many = []
        for i in range(300 if items else 0):
            one = copy.deepcopy(items[i % len(items)])
            if isinstance(one, dict):
                for k in ("id", "key", "uuid"):
                    if k in one:
                        one[k] = type(one[k])(i + 1) if isinstance(one[k], int) else f"{one[k]}-{i + 1}"
            many.append(one)
        return many
    made["list-none"], made["list-one"], made["list-many"] = lists(base, lambda x: []), lists(base, lambda x: x[:1]), grow(base) if isinstance(base, list) else {k: grow(v) if isinstance(v, list) else v for k, v in base.items()} if isinstance(base, dict) else base
    kept = 0
    for name, value in made.items():
        if value == base:
            continue
        kept += 1
        save(out / f"{name}.json", json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    print(f"{kept} test files in {out}: " + ", ".join(k for k, v in made.items() if v != base))
    print("Ids, links, dates, e-mails and status words stay as they are. Load each file into the screen and measure it")
    return 0


def plan(args):
    screens = [s.strip() for s in args.screens.split(",") if s.strip()]
    if pathlib.Path(args.out).exists():
        raise Problem(f"{args.out} exists. Use another --out")
    save(args.out, json.dumps({s: {k: {"what": "", "shows": "", "words": "", "action": "", "never": ""} for k in STATES} for s in screens}, indent=2, ensure_ascii=False) + "\n")
    print(f"{args.out}: {len(screens)} screens x {len(STATES)} states. Fill 'shows', 'words' and 'action', or say in 'never' why it can't happen:")
    for k, v in STATES.items():
        print(f"  {k}: {v}")
    return 0


def check(args):
    screens, open_, soft = load_json(args.file), [], []
    if not isinstance(screens, dict) or not screens:
        raise Problem("the plan must be {screen: {state: {…}}}")
    vague = re.compile(r"\b(something went wrong|an error occurred|oops|error \d+|invalid input|please try again later|failed)\b", re.I)
    for screen, states in screens.items():
        for name in STATES:
            s = states.get(name) or {}
            text = {k: str(s.get(k) or "").strip() for k in ("shows", "words", "action", "never")}
            if text["never"]:
                if len(text["never"]) < 12:
                    open_.append(f"{screen} / {name}: 'never' needs a real reason")
                continue
            if not text["shows"]:
                open_.append(f"{screen} / {name}: nothing planned ({STATES[name]})")
                continue
            if name in ("first", "empty", "error", "offline", "no-access", "wrong-input", "slow") and not text["words"]:
                open_.append(f"{screen} / {name}: the words on the screen are missing")
            if name in ("first", "error", "offline", "no-access", "undo") and not text["action"]:
                open_.append(f"{screen} / {name}: the way out is missing, what can the person tap?")
            if vague.search(text["words"]):
                soft.append(f"{screen} / {name}: \"{text['words'][:60]}\" does not say what happened or what to do")
            if len(text["words"].split()) > 30:
                soft.append(f"{screen} / {name}: {len(text['words'].split())} words, keep it under 25")
    total = len(screens) * len(STATES)
    for title, rows in (("OPEN", open_), ("BETTER", soft)):
        if rows:
            print(title + "\n  " + "\n  ".join(rows[:60]) + (f"\n  … and {len(rows) - 60} more" if len(rows) > 60 else ""))
    print(f"{total} states on {len(screens)} screens, {len({r.split(':')[0] for r in open_})} open. " + ("NOT READY" if open_ else "Every state has an answer"))
    return 1 if open_ else 0


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="do", required=True)
    a = sub.add_parser("plan", help="a table of all states for each screen")
    a.add_argument("screens", help="names, separated by commas")
    a.add_argument("--out", default="states.json")
    a = sub.add_parser("check", help="find states nobody has planned")
    a.add_argument("file")
    a = sub.add_parser("data", help="make hard test data from one normal example")
    a.add_argument("file", help="JSON as the screen gets it")
    a.add_argument("--out", default="hard-data")
    args = p.parse_args()
    return {"plan": plan, "check": check, "data": data}[args.do](args)


if __name__ == "__main__":
    run(main)
