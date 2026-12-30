"""Shared helpers of the Sparow App skills: colours, contrast and PNG pictures.

Standard library only. tools/build.py copies this file into each skill that needs it.
"""
import json
import math
import os
import pathlib
import re
import struct
import sys
import zlib


class Problem(Exception):
    """Something the person can fix. Shown without a traceback."""


def run(main):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    try:
        sys.exit(main() or 0)
    except Problem as error:
        print(f"Problem: {error}", file=sys.stderr)
        sys.exit(2)
    except BrokenPipeError:
        os._exit(0)


def need(path):
    path = pathlib.Path(path)
    if not path.is_file():
        raise Problem(f"there is no file at {path}")
    return path


def load_json(path):
    try:
        return json.loads(need(path).read_text(encoding="utf-8-sig"))
    except ValueError as error:
        raise Problem(f"{path} is not valid JSON: {error}")


def save(path, text):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


# ---------- colour ----------

def rgb(text):
    """#0fb, #00ffbb or rgb(0, 255, 187) as three numbers from 0 to 255."""
    text = str(text).strip()
    hit = re.fullmatch(r"#?([0-9a-fA-F]{3}|[0-9a-fA-F]{6})", text)
    if hit:
        h = hit.group(1)
        h = "".join(c * 2 for c in h) if len(h) == 3 else h
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    hit = re.fullmatch(r"rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)\s*(?:[,/]\s*[\d.]+%?\s*)?\)", text)
    if hit:
        return tuple(min(255, round(float(x))) for x in hit.groups())
    raise Problem(f"'{text}' is no colour. Write it like #0FB5A6")


def hexa(c):
    return "#" + "".join(f"{max(0, min(255, round(x))):02X}" for x in c)


LIN = [(v / 255 / 12.92 if v / 255 <= 0.04045 else ((v / 255 + 0.055) / 1.055) ** 2.4) for v in range(256)]


def light(c):
    """Relative luminance as WCAG defines it."""
    return 0.2126 * LIN[int(c[0])] + 0.7152 * LIN[int(c[1])] + 0.0722 * LIN[int(c[2])]


def contrast(a, b):
    a, b = light(a), light(b)
    return (max(a, b) + 0.05) / (min(a, b) + 0.05)


def over(top, alpha, below):
    return tuple(round(t * alpha + b * (1 - alpha)) for t, b in zip(top, below))


def oklch(c):
    r, g, b = (LIN[int(x)] for x in c)
    l, m, s = (x ** (1 / 3) for x in (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b, 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b, 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b))
    a, bb = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s, 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    return 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s, math.hypot(a, bb), math.degrees(math.atan2(bb, a)) % 360


def from_oklch(L, C, H):
    """The nearest colour a screen can show: chroma goes down until it fits."""
    for _ in range(60):
        a, b = C * math.cos(math.radians(H)), C * math.sin(math.radians(H))
        l, m, s = (x ** 3 for x in (L + 0.3963377774 * a + 0.2158037573 * b, L - 0.1055613458 * a - 0.0638541728 * b, L - 0.0894841775 * a - 1.2914855480 * b))
        lin = (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s, -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)
        if all(-0.0005 <= x <= 1.0005 for x in lin):
            break
        C *= 0.94
    return tuple(round(255 * (12.92 * x if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055)) for x in (min(1, max(0, x)) for x in lin))


# ---------- pictures ----------

class Picture:
    """Pixels as one bytes object, three bytes each."""

    def __init__(self, width, height, data):
        self.w, self.h, self.data = width, height, data

    def at(self, x, y):
        i = (min(self.h - 1, max(0, int(y))) * self.w + min(self.w - 1, max(0, int(x)))) * 3
        return tuple(self.data[i:i + 3])

    def box(self, x, y, w, h, most=1600):
        """Evenly spread pixels of a rectangle."""
        x0, y0 = max(0, int(x)), max(0, int(y))
        x1, y1 = min(self.w, int(x + w)), min(self.h, int(y + h))
        if x1 <= x0 or y1 <= y0:
            return []
        step = max(1, int(math.sqrt((x1 - x0) * (y1 - y0) / most)))
        return [self.at(i, j) for j in range(y0, y1, step) for i in range(x0, x1, step)]

    def small(self, width):
        """Mean colours of a coarse grid."""
        height = max(1, round(self.h * width / self.w))
        rows = []
        for j in range(height):
            row = []
            for i in range(width):
                p = self.box(i * self.w / width, j * self.h / height, max(1, self.w / width), max(1, self.h / height), 36)
                row.append(tuple(sum(c[k] for c in p) / len(p) for k in range(3)))
            rows.append(row)
        return rows


def read_picture(path):
    path = need(path)
    data = path.read_bytes()
    try:
        from PIL import Image
        with Image.open(str(path)) as im:
            im = im.convert("RGBA")
            back = Image.new("RGBA", im.size, (255, 255, 255, 255))
            back.alpha_composite(im)
            im = back.convert("RGB")
            return Picture(im.size[0], im.size[1], im.tobytes())
    except ImportError:
        pass
    except OSError as error:
        raise Problem(f"{path} is no readable picture: {error}")
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise Problem(f"{path} is not a PNG. Save the screenshot as PNG, or install Pillow for JPG and WebP")
    return read_png(data, path)


def read_png(data, path="picture"):
    place, packed, palette = 8, b"", b""
    while place < len(data):
        size, kind = struct.unpack(">I4s", data[place:place + 8])
        body = data[place + 8:place + 8 + size]
        if kind == b"IHDR":
            w, h, depth, colour, _, _, lace = struct.unpack(">IIBBBBB", body)
        elif kind == b"PLTE":
            palette = body
        elif kind == b"IDAT":
            packed += body
        place += size + 12
    if depth != 8 or lace:
        raise Problem(f"{path}: this kind of PNG (16 bit, interlaced or under 8 bit) needs Pillow")
    n = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[colour]
    raw, line, out, last = zlib.decompress(packed), w * n, bytearray(), bytearray(w * n)
    for y in range(h):
        start = y * (line + 1)
        kind, row = raw[start], bytearray(raw[start + 1:start + 1 + line])
        if kind == 1:
            for i in range(n, line):
                row[i] = (row[i] + row[i - n]) & 255
        elif kind == 2:
            row = bytearray((a + b) & 255 for a, b in zip(row, last))
        elif kind == 3:
            for i in range(line):
                row[i] = (row[i] + (((row[i - n] if i >= n else 0) + last[i]) >> 1)) & 255
        elif kind == 4:
            for i in range(line):
                a, b, c = (row[i - n], last[i], last[i - n]) if i >= n else (0, last[i], 0)
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                row[i] = (row[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        last = row
        if colour == 2:
            out += row
        elif colour == 0:
            out += bytes(v for v in row for _ in range(3))
        elif colour == 3:
            out += b"".join(palette[v * 3:v * 3 + 3] for v in row)
        else:
            for i in range(0, line, n):
                a = row[i + n - 1]
                px = row[i:i + 3] if colour == 6 else bytes([row[i]]) * 3
                out += px if a == 255 else bytes((v * a + 255 * (255 - a)) // 255 for v in px)
    return Picture(w, h, bytes(out))


def write_png(path, width, height, data):
    line = width * 3
    raw = b"".join(b"\0" + bytes(data[y * line:(y + 1) * line]) for y in range(height))
    chunk = lambda kind, body: struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))
    pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(path).write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))
