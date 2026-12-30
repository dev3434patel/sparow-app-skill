#!/usr/bin/env python3
"""Make a complete set of design tokens from one brand colour, light and dark, with every contrast calculated."""
import argparse
import json
import math
import pathlib
import re

from appkit import Problem, contrast, from_oklch, hexa, load_json, oklch, over, read_picture, rgb, run, save

SPACE = {"half": 4, "1": 8, "2": 16, "3": 24, "4": 32, "6": 48, "8": 64}
# pairs that must hold: words 4.5, large shapes and borders of controls 3
PAIRS = [("text", "bg", 4.5), ("text", "surface", 4.5), ("text", "raised", 4.5), ("text-soft", "bg", 4.5), ("text-soft", "surface", 4.5), ("text-soft", "raised", 4.5),
         ("on-brand", "brand", 4.5), ("brand-text", "bg", 4.5), ("brand-text", "surface", 4.5), ("brand-text", "raised", 4.5), ("brand-text", "brand-soft", 4.5), ("text", "brand-soft", 4.5), ("on-danger", "danger", 4.5),
         ("danger-text", "bg", 4.5), ("danger-text", "surface", 4.5), ("danger-text", "raised", 4.5), ("good-text", "bg", 4.5), ("good-text", "surface", 4.5), ("good-text", "raised", 4.5),
         ("warn-text", "bg", 4.5), ("warn-text", "surface", 4.5), ("warn-text", "raised", 4.5), ("control-line", "bg", 3), ("control-line", "surface", 3), ("control-line", "raised", 3), ("focus", "bg", 3), ("focus", "surface", 3), ("focus", "raised", 3)]


def solve(hue, chroma, grounds, goal, start, darker):
    """Nearest lightness to `start` that reaches the contrast on all grounds."""
    L = start
    while 0 <= L <= 1:
        c = from_oklch(L, chroma, hue)
        if min(contrast(c, g) for g in grounds) >= goal:
            return c
        L += -0.004 if darker else 0.004
    return (0, 0, 0) if darker else (255, 255, 255)


def scheme(brand, tint, dark):
    L, C, H = oklch(brand)
    n = lambda l, c=1.0: from_oklch(l, tint * c, H)
    s = {"bg": n(0.165), "surface": n(0.205), "raised": n(0.25), "line": n(0.33)} if dark else {"bg": n(0.975, 0.5), "surface": n(1, 0), "raised": n(1, 0), "line": n(0.9)}
    grounds = [s["bg"], s["surface"], s["raised"]]
    s["text"] = n(0.95, 0.5) if dark else n(0.21)
    s["text-soft"] = solve(H, tint, grounds, 5.0, 0.74 if dark else 0.5, not dark)
    s["control-line"] = solve(H, tint, grounds, 3.1, 0.56 if dark else 0.66, not dark)
    s["brand"] = brand
    pick = lambda fill: max(((255, 255, 255), from_oklch(0.17, min(C, 0.03), H), (0, 0, 0)), key=lambda c: (contrast(c, fill) >= 4.5, c != (0, 0, 0), contrast(c, fill)))
    s["on-brand"] = pick(brand)
    s["brand-soft"] = from_oklch(0.28 if dark else 0.95, min(C, 0.05 if dark else 0.03), H)
    s["brand-text"] = solve(H, C, grounds + [s["brand-soft"]], 4.6, max(L, 0.7) if dark else min(L, 0.62), not dark)
    s["focus"] = solve(H, C, grounds, 3.1, max(L, 0.6) if dark else min(L, 0.7), not dark)
    s["danger"] = from_oklch(0.55, 0.2, 27)
    s["on-danger"] = pick(s["danger"])
    for name, hue in (("danger", 27), ("good", 150), ("warn", 75)):
        s[f"{name}-text"] = solve(hue, 0.17 if name == "danger" else 0.13, grounds, 4.6, 0.72 if dark else 0.55, not dark)
    return {k: hexa(v) for k, v in s.items()}


def make(args):
    brand = rgb(args.brand)
    L, C, H = oklch(brand)
    tint = {"none": 0, "soft": 0.008, "clear": 0.02}[args.tint] if C > 0.02 else 0
    out = pathlib.Path(args.out)
    if (out / "tokens.json").exists() and not args.force:
        raise Problem(f"{out / 'tokens.json'} exists. Use another --out, or --force to replace it")
    tokens = {"name": args.name, "brand": hexa(brand),
              "color": {"light": scheme(brand, tint, False), "dark": scheme(brand, tint, True)},
              "type": {"title": {"size": 24, "line": 32, "weight": 700}, "body": {"size": 16, "line": 24, "weight": 400}, "label": {"size": 14, "line": 20, "weight": 600}, "note": {"size": 12, "line": 16, "weight": 500}},
              "space": SPACE, "touch": 48, "radius": {"small": 8, "medium": 16, "large": 24, "full": 999},
              "glass": {"blur": 20, "fill-dark": "rgba(12, 14, 18, 0.55)", "fill-light": "rgba(255, 255, 255, 0.72)", "edge": "rgba(255, 255, 255, 0.18)"},
              "shadow": {"light": ["0 1px 2px rgba(16, 20, 30, 0.06)", "0 8px 24px rgba(16, 20, 30, 0.08)"], "dark": ["none", "none"]},
              "glow": {"dark": 0.12, "light": 0, "radius": 160},
              "motion": {"quick": 120, "normal": 220, "slow": 360, "curve": "cubic-bezier(0.2, 0, 0, 1)"}}
    save(out / "tokens.json", json.dumps(tokens, indent=2) + "\n")
    write_all(tokens, out)
    failed = report(tokens)
    for mode in ("light", "dark"):
        c = contrast(brand, rgb(tokens["color"][mode]["bg"]))
        if c < 3:
            print(f"NOTE: {hexa(brand)} on the {mode} background has only {c:.1f}:1. A filled button still reads by its words, but give it a control-line edge, and never use the raw colour for icons or thin lines there")
    print(f"Written to {out}: tokens.json, tokens.css (also Tailwind 4), Theme.swift, Theme.kt, theme.dart, theme.ts")
    return failed


def report(tokens):
    bad = 0
    for mode in ("light", "dark"):
        c = tokens["color"][mode]
        for a, b, goal in PAIRS:
            if a not in c or b not in c:
                raise Problem(f"{mode} has no colour '{a if a not in c else b}'")
            got = contrast(rgb(c[a]), rgb(c[b]))
            if got < goal:
                bad += 1
                print(f"  FAIL {mode}: {a} {c[a]} on {b} {c[b]} is {got:.2f}:1, needs {goal}")
        print(f"{mode}: {len(PAIRS)} pairs calculated, lowest for words {min(contrast(rgb(c[a]), rgb(c[b])) for a, b, g in PAIRS if g == 4.5):.2f}:1")
    sizes = {t["size"] for t in tokens["type"].values()}
    odd = [f"space {k} = {v}" for k, v in tokens["space"].items() if v % 4] + [f"type {k} line = {t['line']}" for k, t in tokens["type"].items() if t["line"] % 4]
    if len(sizes) > 4:
        print(f"  CHECK: {len(sizes)} text sizes, the plan is four")
    if odd:
        print(f"  CHECK: off the 4-point grid: {', '.join(odd)}")
    print("Contrast: " + (f"{bad} pairs FAIL" if bad else "every pair passes"))
    return 1 if bad else 0


def write_all(t, out):
    c = t["color"]
    camel = lambda k: re.sub(r"-(\w)", lambda m: m.group(1).upper(), k)
    row = lambda mode, sep="\n  ": sep.join(f"--color-{k}: {v};" for k, v in c[mode].items())
    css = ["/* Made by sparow-tokens. Change tokens.json and run `tokens.py export`, not this file. */", "@theme {", "  " + row("light")]
    css += [f"  --text-{k}: {v['size'] / 16:g}rem; --text-{k}--line-height: {v['line'] / 16:g}rem; --text-{k}--font-weight: {v['weight']};" for k, v in t["type"].items()]
    css += ["  --spacing: 4px;", "  " + " ".join(f"--radius-{k}: {v}px;" for k, v in t["radius"].items()), "}"]
    plain = [":root {", "  color-scheme: light dark;", "  " + row("light")]
    plain += [f"  --text-{k}: {v['size'] / 16:g}rem; --line-{k}: {v['line'] / 16:g}rem; --weight-{k}: {v['weight']};" for k, v in t["type"].items()]
    plain += ["  " + " ".join(f"--space-{k}: {v}px;" for k, v in t["space"].items()), f"  --touch: {t['touch']}px;", "  " + " ".join(f"--radius-{k}: {v}px;" for k, v in t["radius"].items()),
              f"  --shadow-1: {t['shadow']['light'][0]}; --shadow-2: {t['shadow']['light'][1]};", f"  --glass-blur: {t['glass']['blur']}px; --glass-fill: {t['glass']['fill-dark']}; --glass-edge: {t['glass']['edge']};",
              f"  --glow: {t['glow']['light']}; --quick: {t['motion']['quick']}ms; --normal: {t['motion']['normal']}ms; --curve: {t['motion']['curve']};", "}"]
    dark = f"  {row('dark', chr(10) + '  ')}\n  --shadow-1: {t['shadow']['dark'][0]}; --shadow-2: {t['shadow']['dark'][1]}; --glow: {t['glow']['dark']};"
    plain += ["@media (prefers-color-scheme: dark) {", ":root:not([data-theme=\"light\"]) {", dark, "}", "}", ":root[data-theme=\"dark\"] {", dark, "}",
              "@media (prefers-reduced-transparency: reduce) { :root { --glass-blur: 0px; --glass-fill: rgb(12, 14, 18); } }", "@media (prefers-reduced-motion: reduce) { :root { --quick: 0ms; --normal: 0ms; } }"]
    save(out / "tokens.css", css[0] + "\n" + "\n".join(plain) + "\n")
    save(out / "tailwind.css", "/* Tailwind 4: import after tailwindcss, together with tokens.css, which switches the colours in dark mode. */\n" + "\n".join(css[1:]) + "\n")
    num = lambda h: h.lstrip("#").upper()
    swift = ["// Made by sparow-tokens. Change tokens.json, not this file.", "import SwiftUI", "import UIKit", "", "private func pair(_ light: UInt, _ dark: UInt) -> Color {",
             "    func make(_ v: UInt) -> UIColor { UIColor(red: CGFloat(v >> 16 & 255) / 255, green: CGFloat(v >> 8 & 255) / 255, blue: CGFloat(v & 255) / 255, alpha: 1) }",
             "    return Color(uiColor: UIColor { $0.userInterfaceStyle == .dark ? make(dark) : make(light) })", "}", "", "enum Theme {"]
    swift += [f"    static let {camel(k)} = pair(0x{num(v)}, 0x{num(c['dark'][k])})" for k, v in c["light"].items()]
    style = {"title": ".title2", "body": ".body", "label": ".subheadline", "note": ".caption"}
    weight = {400: ".regular", 500: ".medium", 600: ".semibold", 700: ".bold"}
    swift += ["    // Text styles grow with the size the person set on the phone. Default sizes on iPhone are 22, 17, 15 and 12."] + [f"    static let {k} = Font.system({style[k]}).weight({weight.get(v['weight'], '.regular')})" for k, v in t["type"].items()]
    swift += [f"    static let space{k.capitalize()}: CGFloat = {v}" for k, v in t["space"].items()] + [f"    static let radius{k.capitalize()}: CGFloat = {v}" for k, v in t["radius"].items()] + [f"    static let touch: CGFloat = {t['touch']}", "}"]
    save(out / "Theme.swift", "\n".join(swift) + "\n")
    kt = ["// Made by sparow-tokens. Change tokens.json, not this file.", "package " + (t.get("package") or "app.theme"), "", "import androidx.compose.runtime.Immutable", "import androidx.compose.ui.graphics.Color", "import androidx.compose.ui.text.TextStyle", "import androidx.compose.ui.text.font.FontWeight", "import androidx.compose.ui.unit.dp", "import androidx.compose.ui.unit.sp", "", "@Immutable", "data class AppColors("]
    kt += [f"    val {camel(k)}: Color," for k in c["light"]] + [")", ""]
    for mode in ("light", "dark"):
        kt += [f"val {mode.capitalize()}Colors = AppColors("] + [f"    {camel(k)} = Color(0xFF{num(v)})," for k, v in c[mode].items()] + [")", ""]
    kt += ["object AppType {"] + [f"    val {k} = TextStyle(fontSize = {v['size']}.sp, lineHeight = {v['line']}.sp, fontWeight = FontWeight({v['weight']}))" for k, v in t["type"].items()] + ["}", "", "object Space {"]
    kt += [f"    val s{k.capitalize()} = {v}.dp" for k, v in t["space"].items()] + [f"    val touch = {t['touch']}.dp", "}", "", "object Radius {"] + [f"    val {k} = {v}.dp" for k, v in t["radius"].items()] + ["}"]
    save(out / "Theme.kt", "\n".join(kt) + "\n")
    dart = ["// Made by sparow-tokens. Change tokens.json, not this file.", "import 'package:flutter/material.dart';", "", "@immutable", "class AppColors extends ThemeExtension<AppColors> {", "  const AppColors({" + ", ".join(f"required this.{camel(k)}" for k in c["light"]) + "});"]
    dart += [f"  final Color {camel(k)};" for k in c["light"]]
    for mode in ("light", "dark"):
        dart += [f"  static const {mode} = AppColors("] + [f"    {camel(k)}: Color(0xFF{num(v)})," for k, v in c[mode].items()] + ["  );"]
    dart += ["  @override", "  AppColors copyWith() => this;", "  @override", "  AppColors lerp(AppColors? other, double t) => other == null ? this : AppColors("] + [f"    {camel(k)}: Color.lerp({camel(k)}, other.{camel(k)}, t)!," for k in c["light"]] + ["  );", "}", "", "abstract final class AppType {"]
    dart += [f"  static const {k} = TextStyle(fontSize: {v['size']}, height: {v['line']} / {v['size']}, fontWeight: FontWeight.w{v['weight']});" for k, v in t["type"].items()] + ["}", "", "abstract final class Space {"]
    dart += [f"  static const double s{k.capitalize()} = {v};" for k, v in t["space"].items()] + [f"  static const double touch = {t['touch']};", "}", "", "abstract final class AppRadius {"] + [f"  static const double {k} = {v};" for k, v in t["radius"].items()] + ["}"]
    save(out / "theme.dart", "\n".join(dart) + "\n")
    pick = {"colors": c, "type": {k: {"fontSize": v["size"], "lineHeight": v["line"], "fontWeight": str(v["weight"])} for k, v in t["type"].items()}, "space": t["space"], "radius": t["radius"], "touch": t["touch"]}
    save(out / "theme.ts", "// Made by sparow-tokens. Change tokens.json, not this file.\nexport const theme = " + json.dumps(pick, indent=2) + " as const;\n")


def check(args):
    return report(load_json(args.file))


def export(args):
    t = load_json(args.file)
    bad = report(t)
    write_all(t, pathlib.Path(args.file).parent)
    print("Theme files written again")
    return bad


def photo(args):
    """What a picture allows: a quiet light taken from it, and the scrim that words on it need."""
    pic = read_picture(args.file)
    grid = pic.small(24)
    flat = [c for row in grid for c in row]
    weight, x, y = 0, 0, 0
    for c in flat:
        L, C, H = oklch(tuple(round(v) for v in c))
        k = C * C * (1 - abs(L - 0.55))
        weight, x, y = weight + C, x + k * math.cos(math.radians(H)), y + k * math.sin(math.radians(H))
    colourful = weight / len(flat)
    hue = math.degrees(math.atan2(y, x)) % 360
    if colourful < 0.015:
        print("Ambient light: the photo has almost no colour. Use no glow, or the brand colour at 8 to 12%")
    else:
        print(f"Ambient light from the photo: {hexa(from_oklch(0.62, min(0.12, max(0.05, colourful)), hue))}. Dark mode only, at 8 to 12%, spread over 160 px or more. In light mode use a soft shadow")
    for name, x0, y0, w, h in [(f"region {args.region}", *map(float, args.region.split(",")))] if args.region else (("top 15%", 0, 0, 1, 0.15), ("bottom 25%", 0, 0.75, 1, 0.25)):
        px = pic.box(x0 * pic.w, y0 * pic.h, w * pic.w, h * pic.h)
        if not px:
            raise Problem("that region is outside the photo. Give x,y,w,h as parts of 1, such as 0,0.75,1,0.25")
        px.sort(key=lambda c: contrast(c, (0, 0, 0)))
        bright, dim = px[int(len(px) * 0.98) - 1], px[int(len(px) * 0.02)]
        white = next((a for a in range(0, 101, 5) if contrast((255, 255, 255), over((0, 0, 0), a / 100, bright)) >= 4.5), 100)
        black = next((a for a in range(0, 101, 5) if contrast((17, 20, 24), over((255, 255, 255), a / 100, dim)) >= 4.5), 100)
        print(f"{name}: brightest spot {hexa(bright)}, darkest {hexa(dim)}. White words need a black scrim of {white}% (none if 0). Dark words need a white one of {black}%")
    print("If people choose their own photo, plan for a white one: white words then need a black scrim of 55%.")
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="do", required=True)
    a = sub.add_parser("make", help="build the tokens and the theme files")
    a.add_argument("--brand", required=True, help="the brand colour, such as #0FB5A6")
    a.add_argument("--name", default="app")
    a.add_argument("--tint", choices=("none", "soft", "clear"), default="soft", help="how much brand colour the greys carry")
    a.add_argument("--out", default="design")
    a.add_argument("--force", action="store_true")
    a = sub.add_parser("check", help="calculate every contrast again after a change")
    a.add_argument("file")
    a = sub.add_parser("export", help="write the theme files again from a changed tokens.json")
    a.add_argument("file")
    a = sub.add_parser("photo", help="ambient light and scrim for a photo")
    a.add_argument("file")
    a.add_argument("--region", help="x,y,w,h as parts of 1")
    args = p.parse_args()
    return {"make": make, "check": check, "export": export, "photo": photo}[args.do](args)


if __name__ == "__main__":
    run(main)
