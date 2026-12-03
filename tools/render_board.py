#!/usr/bin/env python3
"""Render docs/images/pcb_top.png (and print a pinout table) straight from the KiCad board file.

kicad-cli was not available when the README images were made, so this script parses
esp32_c6_n4_devkit.kicad_pcb itself (S-expressions) and draws copper tracks, pads, silkscreen
and net names with Pillow. It is a preview, not a fabrication output: use KiCad for Gerbers.

    python tools/render_board.py            # needs: pip install pillow
"""
import math
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
PCB = ROOT / "esp32_c6_n4_devkit.kicad_pcb"
OUT = ROOT / "docs" / "images"
SCALE = 22  # px per mm

COL = {
    "bg": (24, 28, 34), "board": (18, 64, 40), "F.Cu": (200, 70, 60), "B.Cu": (70, 110, 210),
    "pad": (212, 175, 55), "hole": (24, 28, 34), "silk": (235, 235, 235), "net": (255, 255, 255),
}


def parse(text):
    tok = re.findall(r'\(|\)|"(?:\\.|[^"\\])*"|[^\s()]+', text)
    stack, cur = [], []
    for t in tok:
        if t == "(":
            stack.append(cur)
            cur = []
        elif t == ")":
            done, cur = cur, stack.pop()
            cur.append(done)
        else:
            cur.append(t[1:-1] if t.startswith('"') else t)
    return cur[0]


def kids(node, name):
    return [c for c in node if isinstance(c, list) and c and c[0] == name]


def one(node, name):
    k = kids(node, name)
    return k[0] if k else None


def xy(node):
    return float(node[1]), float(node[2])


def net_of(node):
    n = one(node, "net")
    if not n:
        return ""
    return n[-1] if len(n) > 1 else ""


def rot(px, py, deg):
    a = math.radians(-deg)  # KiCad rotation is clockwise in screen coordinates
    return px * math.cos(a) - py * math.sin(a), px * math.sin(a) + py * math.cos(a)


def load():
    pcb = parse(PCB.read_text(encoding="utf-8"))
    segs, pads, silk, refs = [], [], [], []
    for s in kids(pcb, "segment"):
        segs.append((xy(one(s, "start")), xy(one(s, "end")), float(one(s, "width")[1]), one(s, "layer")[1], net_of(s)))
    for fp in kids(pcb, "footprint"):
        at = one(fp, "at")
        fx, fy = float(at[1]), float(at[2])
        fr = float(at[3]) if len(at) > 3 else 0.0
        ref = next((p[2] for p in kids(fp, "property") if p[1] == "Reference"), "?")
        refs.append((ref, fx, fy, fp[1]))
        for ln in kids(fp, "fp_line"):
            if one(ln, "layer")[1] != "F.SilkS":
                continue
            (sx, sy), (ex, ey) = xy(one(ln, "start")), xy(one(ln, "end"))
            a, b = rot(sx, sy, fr), rot(ex, ey, fr)
            silk.append(((fx + a[0], fy + a[1]), (fx + b[0], fy + b[1])))
        for p in kids(fp, "pad"):
            pat = one(p, "at")
            px, py = rot(float(pat[1]), float(pat[2]), fr)
            size = one(p, "size")
            drill = one(p, "drill")
            pads.append(dict(ref=ref, num=p[1], shape=p[3], x=fx + px, y=fy + py,
                             w=float(size[1]), h=float(size[2]),
                             drill=float(drill[1]) if drill and len(drill) > 1 else 0.0, net=net_of(p)))
    return segs, pads, silk, refs


def font(size):
    for name in ("arialbd.ttf", "DejaVuSans-Bold.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def render(segs, pads, silk, refs, path):
    xs = [p["x"] for p in pads] + [c for s in segs for c in (s[0][0], s[1][0])]
    ys = [p["y"] for p in pads] + [c for s in segs for c in (s[0][1], s[1][1])]
    m = 7.0
    x0, y0, x1, y1 = min(xs) - m, min(ys) - m, max(xs) + m, max(ys) + m

    def T(x, y):
        return (x - x0) * SCALE, (y - y0) * SCALE

    img = Image.new("RGB", (int((x1 - x0) * SCALE), int((y1 - y0) * SCALE)), COL["bg"])
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([T(x0 + 2, y0 + 2), T(x1 - 2, y1 - 2)], radius=int(1.5 * SCALE), fill=COL["board"])
    for layer in ("B.Cu", "F.Cu"):
        for (a, b, w, ly, _) in segs:
            if ly == layer:
                d.line([T(*a), T(*b)], fill=COL[layer], width=max(2, int(w * SCALE)))
                r = w * SCALE / 2
                for q in (a, b):
                    cx, cy = T(*q)
                    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=COL[layer])
    for a, b in silk:
        d.line([T(*a), T(*b)], fill=COL["silk"], width=max(1, int(0.12 * SCALE)))
    for p in pads:
        cx, cy = T(p["x"], p["y"])
        hw, hh = p["w"] * SCALE / 2, p["h"] * SCALE / 2
        box = [cx - hw, cy - hh, cx + hw, cy + hh]
        if p["shape"] == "rect":
            d.rectangle(box, fill=COL["pad"])
        elif p["shape"] in ("oval", "roundrect"):
            d.rounded_rectangle(box, radius=min(hw, hh), fill=COL["pad"])
        else:
            d.ellipse(box, fill=COL["pad"])
        r = p["drill"] * SCALE / 2
        if r:
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=COL["hole"])
    f_net, f_ref = font(int(0.95 * SCALE)), font(int(1.3 * SCALE))
    for p in pads:
        if not p["net"]:
            continue
        cx, cy = T(p["x"], p["y"])
        coarse = "2.54" in next(r[3] for r in refs if r[0] == p["ref"])
        side = 1 if coarse else -1  # labels outside the 2.54 mm headers, inside for 1.27 mm
        off = (p["w"] / 2 + 0.6) * SCALE
        anchor = "lm" if side > 0 else "rm"
        if coarse and p["x"] < sum(q["x"] for q in pads) / len(pads):
            side, anchor = -1, "rm"
        elif not coarse and p["x"] < sum(q["x"] for q in pads) / len(pads):
            side, anchor = 1, "lm"
        d.text((cx + side * off, cy), p["net"], fill=COL["net"], font=f_net, anchor=anchor)
    for ref, fx, fy, _ in refs:
        ys_ = [p["y"] for p in pads if p["ref"] == ref]
        cx, cy = T(fx, min(ys_) - 2.2)
        d.text((cx, cy), ref, fill=COL["silk"], font=f_ref, anchor="mm")
    img.save(path)
    return path


def pinout(pads, refs):
    by_ref = {}
    for p in pads:
        by_ref.setdefault(p["ref"], []).append(p)
    print("| Ref | Footprint | Pin: net |\n|---|---|---|")
    for ref, _, _, fpname in sorted(refs):
        ps = sorted((p for p in by_ref.get(ref, []) if p["num"].isdigit()), key=lambda q: int(q["num"]))
        print(f"| {ref} | {fpname.split(':')[-1]} | " + ", ".join(f"{p['num']}: {p['net'] or 'n/c'}" for p in ps) + " |")


def main():
    segs, pads, silk, refs = load()
    OUT.mkdir(parents=True, exist_ok=True)
    print(render(segs, pads, silk, refs, OUT / "pcb_top.png"), file=sys.stderr)
    pinout(pads, refs)


if __name__ == "__main__":
    main()
