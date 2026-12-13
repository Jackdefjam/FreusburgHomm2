#!/usr/bin/env python3
"""Vergleich einer Freusburg-Kreatur mit Heroes-2-Originalen (Arbeitsplan C1/C3). Ergebnisse NUR LOKAL.

  python3 tools/vergleich_original.py PFAD/HEROES2.AGG [PFAD/HEROES2X.AGG]

Liest die Originale mit tools/h2_original.py (geprüft gegen den Dekoder der Engine: tests/check_h2_original.py) und
schreibt nach data/original/vergleich/ (in .gitignore, nie committen):
  stand_vergleich.png      Standbilder der Originale und des Grubenkobolds (B, C) auf einer Fußlinie, 1:1 und 4-fach
  animation_vergleich.png  Animationsfolgen Bauer, Kobold (Original) und Grubenkobold nebeneinander
  messwerte.json           Messwerte (nur Zahlen; dürfen in die Doku)
und gibt die Messwerte als Tabelle aus.
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import h2_original as O  # noqa: E402

OUT = os.path.join(ROOT, "data", "original", "vergleich")
UNIT = os.path.join(ROOT, "art", "kreaturen", "grubenkobold")
REFERENCES = ["Peasant", "Goblin", "Sprite", "Centaur", "Halfling", "Skeleton", "Archer", "Dwarf", "Orc"]
NAMES_DE = {"Peasant": "Bauer", "Goblin": "Kobold", "Sprite": "Fee", "Centaur": "Zentaur", "Halfling": "Halbling",
            "Skeleton": "Skelett", "Archer": "Bogenschütze", "Dwarf": "Zwerg", "Orc": "Ork"}
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
BG = (120, 128, 112)
LUMA = np.array([0.299, 0.587, 0.114])


def font(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, size)


# ----------------------------------------------------------------------------------------------------------------
# Messen
def measure(rgba, top_left, shadow_mask=None):
    """Messwerte eines Bildes. top_left: Lage der linken oberen Ecke zum Fußpunkt (x, y; y nach unten)."""
    op = rgba[..., 3] == 255
    if not op.any():
        return None
    ys, xs = np.where(op)
    rgb = rgba[..., :3].astype(float) / 255
    luma = rgb @ LUMA
    L = luma[op]
    mx = rgb.max(axis=2)
    mn = rgb.min(axis=2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)[op]

    edge = np.zeros_like(op)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        nb = np.zeros_like(op)
        sl_dst = (slice(max(dy, 0), op.shape[0] + min(dy, 0)), slice(max(dx, 0), op.shape[1] + min(dx, 0)))
        sl_src = (slice(max(-dy, 0), op.shape[0] + min(-dy, 0)), slice(max(-dx, 0), op.shape[1] + min(-dx, 0)))
        nb[sl_dst] = op[sl_src]
        edge |= op & ~nb
    inner = op & ~edge

    # zusammenhängende Flächen gleicher Farbe (4er-Nachbarschaft): mittlere Büschelgröße
    key = (rgba[..., 0].astype(np.int64) << 16) | (rgba[..., 1].astype(np.int64) << 8) | rgba[..., 2]
    seen = np.zeros_like(op)
    sizes = []
    H, W = op.shape
    for y0, x0 in zip(ys, xs):
        if seen[y0, x0]:
            continue
        k = key[y0, x0]
        stack = [(y0, x0)]
        seen[y0, x0] = True
        n = 0
        while stack:
            y, x = stack.pop()
            n += 1
            for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= yy < H and 0 <= xx < W and op[yy, xx] and not seen[yy, xx] and key[yy, xx] == k:
                    seen[yy, xx] = True
                    stack.append((yy, xx))
        sizes.append(n)

    # Lichtrichtung: lineare Regression der Helligkeit über x und y (y nach oben positiv)
    X = np.column_stack([xs - xs.mean(), -(ys - ys.mean()), np.ones(len(xs))])
    coef, *_ = np.linalg.lstsq(X, L, rcond=None)
    gx, gy = coef[0], coef[1]
    span = max(xs.max() - xs.min(), ys.max() - ys.min(), 1)

    tx, ty = top_left
    out = {
        "breite": int(xs.max() - xs.min() + 1),
        "hoehe": int(ys.max() - ys.min() + 1),
        "hoehe_ueber_fuss": int(-(ty + ys.min())),
        "unterkante": int(ty + ys.max()),
        "links": int(tx + xs.min()),
        "rechts": int(tx + xs.max()),
        "pixel": int(op.sum()),
        "farben": int(len(np.unique(rgba[..., :3][op], axis=0))),
        "helligkeit": round(float(L.mean()), 3),
        "kontrast": round(float(L.std()), 3),
        "hell_q05_q50_q95": [round(float(v), 3) for v in np.quantile(L, [0.05, 0.5, 0.95])],
        "saettigung": round(float(sat.mean()), 3),
        "rand_helligkeit": round(float(luma[edge].mean()), 3),
        "innen_helligkeit": round(float(luma[inner].mean()), 3) if inner.any() else None,
        "rand_dunkel_anteil": round(float((luma[edge] < 0.15).mean()), 3),
        "bueschel_mittel": round(float(np.mean(sizes)), 2),
        "bueschel_einzelpixel_anteil": round(float(np.mean(np.array(sizes) == 1)), 3),
        "licht_x": round(float(gx * span), 3),
        "licht_y": round(float(gy * span), 3),
    }
    if shadow_mask is not None:
        sm = shadow_mask
        out["schatten_pixel"] = int(sm.sum())
        if sm.any():
            sy, sx = np.where(sm)
            out["schatten_versatz"] = [round(float(sx.mean() - xs.mean()), 1), round(float(sy.mean() - ys.mean()), 1)]
    return out


# ----------------------------------------------------------------------------------------------------------------
def load_originals(archives, pal):
    files = O.creature_files()
    out = {}
    for name in REFERENCES:
        r = files.get(name)
        if not r:
            continue
        try:
            sprites = O.decode_icn(O.read_any(archives, r["icn"]))
            anim = O.read_bin(O.read_any(archives, r["bin"]))
        except KeyError:
            continue
        out[name] = (sprites, anim, r)
    return out


def load_unit():
    with open(os.path.join(UNIT, "animation.json"), encoding="utf-8") as f:
        doc = json.load(f)
    frames = {}
    for b in doc["bilder"]:
        if b["nr"] == 0:
            continue
        frames[b["nr"]] = (np.array(Image.open(os.path.join(UNIT, b["datei"])).convert("RGBA")), (b["x"], b["y"]))
    return doc, frames


def render_variant_c():
    """Standbild in Variante C für die Messung (Variante B liegt als Einzelbild vor)."""
    sys.path.insert(0, os.path.join(HERE, "modell"))
    import build_grubenkobold_h2 as Bk
    rgba, buf = Bk.render_frame(Bk.A.P(), None, None, "C")
    (rgba,), _ = Bk.H.group_palette([rgba], [buf["group"]])
    b = Bk.H.bbox(rgba)
    crop = rgba[b[1]:b[3] + 1, b[0]:b[2] + 1]
    return crop, (b[0] - Bk.ANCHOR[0], b[1] - Bk.ANCHOR[1])


def place(canvas, rgba, foot_x, foot_y, top_left, scale=1):
    im = Image.fromarray(rgba)
    if scale != 1:
        im = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
    canvas.alpha_composite(im, (foot_x + top_left[0] * scale, foot_y + top_left[1] * scale))


def stand_sheet(entries):
    """entries: [(Titel, rgba, top_left)] – alle auf einer Fußlinie, 1:1 und 4-fach."""
    pad = 18
    lefts = [tl[0] for _, im, tl in entries]
    rights = [tl[0] + im.shape[1] for _, im, tl in entries]
    tops = [tl[1] for _, im, tl in entries]
    bottoms = [tl[1] + im.shape[0] for _, im, tl in entries]
    cell = max(r - l for l, r in zip(lefts, rights)) + pad
    up, down = -min(tops) + 6, max(bottoms) + 6
    Z = 4
    W = 40 + len(entries) * cell * Z
    Hh = 70 + (up + down) * Z + 60 + (up + down) + 80
    sheet = Image.new("RGBA", (W, Hh), (236, 232, 222, 255))
    d = ImageDraw.Draw(sheet)
    d.text((20, 14), "Standbilder: Heroes-2-Originale und Grubenkobold auf einer Fußlinie (NUR LOKAL, nicht committen)",
           font=font(18, True), fill=(30, 24, 18))
    y_big = 60 + up * Z
    y_small = 60 + (up + down) * Z + 50 + up
    for k, (title, im, tl) in enumerate(entries):
        cx = 20 + k * cell * Z + (cell * Z) // 2
        d.rectangle([cx - cell * Z // 2 + 4, 60, cx + cell * Z // 2 - 4, 60 + (up + down) * Z], fill=BG)
        place(sheet, im, cx, y_big, tl, Z)
        d.line([cx - 22 * Z, y_big, cx + 22 * Z, y_big], fill=(170, 40, 30), width=1)
        d.text((cx - cell * Z // 2 + 8, 60 + (up + down) * Z + 6), title, font=font(13, True), fill=(30, 24, 18))
        d.rectangle([cx - cell // 2, y_small - up, cx + cell // 2, y_small + down], fill=BG)
        place(sheet, im, cx, y_small, tl, 1)
    return sheet


def anim_sheet(rows):
    """rows: [(Titel, [(Animationsart, [(rgba, top_left), ...]), ...])]"""
    Z = 2
    items = [(t, a, fr) for t, anims in rows for a, fr in anims]
    allf = [f for _, _, fr in items for f in fr]
    l = min(tl[0] for im, tl in allf)
    r = max(tl[0] + im.shape[1] for im, tl in allf)
    top = min(tl[1] for im, tl in allf)
    bot = max(tl[1] + im.shape[0] for im, tl in allf)
    cw, ch = (r - l + 4) * Z, (bot - top + 4) * Z
    maxn = max(len(fr) for _, _, fr in items)
    W = 260 + maxn * (cw + 4)
    Hh = 50 + len(items) * (ch + 22)
    sheet = Image.new("RGBA", (W, Hh), (236, 232, 222, 255))
    d = ImageDraw.Draw(sheet)
    d.text((16, 12), "Animationsfolgen nach BIN-Daten (Original) bzw. animation.json (Grubenkobold) – NUR LOKAL",
           font=font(16, True), fill=(30, 24, 18))
    y = 46
    for title, a, fr in items:
        d.text((16, y + ch // 2 - 8), f"{title}: {a} ({len(fr)})", font=font(12), fill=(30, 24, 18))
        x = 260
        for im, tl in fr:
            d.rectangle([x, y, x + cw, y + ch], fill=BG)
            place(sheet, im, x + (-l + 2) * Z, y + (-top + 2) * Z, tl, Z)
            x += cw + 4
        y += ch + 22
    return sheet


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    archives = O.open_archives(*reversed(sys.argv[1:]))   # Erweiterung zuerst, wie die Engine
    pal = O.palette(archives)
    os.makedirs(OUT, exist_ok=True)
    originals = load_originals(archives, pal)
    doc, unit = load_unit()

    results = {}
    entries = []
    anim_info = {}
    for name, (sprites, anim, r) in originals.items():
        idx = anim["animations"]["STATIC"][0] if anim["animations"]["STATIC"] else 1
        s = sprites[idx]
        rgba = O.to_rgba(s, pal, shadow=False)
        m = measure(rgba, (s.ox, s.oy), shadow_mask=s.shadow)
        m["palette_indizes"] = int(len(np.unique(s.index[s.opaque])))
        m["farbwechsel_pixel"] = int(((s.index >= 214) & (s.index <= 241) & s.opaque).sum())
        results[name] = m
        entries.append((NAMES_DE.get(name, name), O.to_rgba(s, pal, shadow=True), (s.ox, s.oy)))
        a = anim["animations"]
        anim_info[name] = {k: len(v) for k, v in a.items() if v}
        anim_info[name]["move_speed"] = anim["move_speed"]
        anim_info[name]["idle_delay"] = anim["idle_delay"]
        anim_info[name]["idle_count"] = anim["idle_count"]
        anim_info[name]["laufversatz_x"] = [int(sprites[n].ox) for n in a["MOVE_MAIN"] if n < len(sprites)]

    im_b, tl_b = unit[1]
    results["Grubenkobold B"] = measure(im_b, tl_b)
    entries.append(("Grubenkobold B", im_b, tl_b))
    try:
        im_c, tl_c = render_variant_c()
        results["Grubenkobold C"] = measure(im_c, tl_c)
        entries.append(("Grubenkobold C", im_c, tl_c))
    except Exception as e:  # noqa: BLE001 – Messung ohne C ist auch brauchbar
        print("Variante C nicht gerechnet:", e)
    anim_info["Grubenkobold"] = {k: len(v) for k, v in doc["animationen"].items()}
    anim_info["Grubenkobold"]["laufversatz_x"] = [unit[n][1][0] for n in doc["animationen"]["MOVE_MAIN"]]

    stand_sheet(entries).save(os.path.join(OUT, "stand_vergleich.png"))

    rows = []
    for name in ("Peasant", "Goblin"):
        if name in originals:
            sprites, anim, _ = originals[name]
            a = anim["animations"]
            rows.append((NAMES_DE[name], [(k, [(O.to_rgba(sprites[n], pal), (sprites[n].ox, sprites[n].oy)) for n in a[k] if n < len(sprites)])
                                          for k in ("STATIC", "IDLE1", "MOVE_MAIN", "WINCE_UP", "WINCE_END", "ATTACK2", "ATTACK2_END", "DEATH")
                                          if a[k]]))
    rows.append(("Grubenkobold", [(k, [unit[n] for n in doc["animationen"][k]])
                                  for k in ("STATIC", "IDLE1", "MOVE_MAIN", "WINCE_UP", "WINCE_END", "ATTACK2", "ATTACK2_END", "DEATH")]))
    anim_sheet(rows).save(os.path.join(OUT, "animation_vergleich.png"))

    with open(os.path.join(OUT, "messwerte.json"), "w", encoding="utf-8") as f:
        json.dump({"stand": results, "animation": anim_info}, f, ensure_ascii=False, indent=1)

    keys = ["hoehe_ueber_fuss", "breite", "farben", "helligkeit", "kontrast", "saettigung", "rand_helligkeit", "innen_helligkeit",
            "rand_dunkel_anteil", "bueschel_mittel", "bueschel_einzelpixel_anteil", "licht_x", "licht_y", "schatten_pixel"]
    print("| Kreatur | " + " | ".join(keys) + " |")
    print("|---" * (len(keys) + 1) + "|")
    for name, m in results.items():
        print(f"| {NAMES_DE.get(name, name)} | " + " | ".join(str(m.get(k, "–")) for k in keys) + " |")
    print()
    for name, a in anim_info.items():
        print(NAMES_DE.get(name, name), json.dumps(a, ensure_ascii=False))
    print("\nBilder:", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
