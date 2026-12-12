#!/usr/bin/env python3
"""Grubenkobold im Heroes-2-Stil (STUDIE, nicht eingebaut): Einzelbilder, Sprite-Tabelle mit Animationsabfolge,
Vorschau und Stilstudie A/B/C.

  python3 tools/build_grubenkobold_h2.py            alles
  python3 tools/build_grubenkobold_h2.py --studie   nur Stilstudie A/B/C (Standbild)
  python3 tools/build_grubenkobold_h2.py --nur-vorschau   Tabelle und Vorschau aus den gespeicherten Einzelbildern

Figur und Bewegungen sind die abgenommenen Entwürfe der VCMI-Mod (tools/modell/, Abnahmen 25./26.10.2026:
Stand, Mouse-over, Laufen, Überkopfhieb, Treffer, Tod mit fliegendem Helm). Neu sind Darstellung (tools/h2_sprite.py),
Bildzahl und Aufbau nach Heroes 2:

- Bildfolge nach dem Muster des Original-Bauern (PEAS_FRM.BIN, Maße aus der Alpha `freusburger-fheroes2`):
  Bild 0 leer, Stehen/Leerlauf, Laufen 8, Treffer 3, Angriff in drei Richtungen mit gemeinsamem Ausholen, Tod.
- Zuordnung zu den Animationsarten der Engine (agg/bin_info.h, MonsterAnimInfo::ANIM_TYPE).
- Laufen wie in Heroes 2: Die Bilder selbst wandern über das Feld (44 px, Battle::Cell::widthPx); die Engine
  verschiebt Läufer nicht (battle_interface.cpp). Der Standfuß bleibt dadurch am Boden stehen.

Arbeitswerte (nicht am Original gemessen, Originaldaten lagen nicht vor): Zoom 1,03 = Höhe 48 px (etwa drei Viertel
des Original-Bauern mit 64 px), Kamera und Licht wie in der VCMI-Mod, Arbeitspalette statt KB.PAL, Vorschau-Takt.
"""
import json
import math
import os
import sys
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "modell"))

import h2_sprite as H  # noqa: E402
import npsdf as S  # noqa: E402
import grubenkobold_anim as A  # noqa: E402
import grubenkobold_model as G  # noqa: E402

OUT = os.path.join(ROOT, "art", "kreaturen", "grubenkobold")
ZOOM = 1.03
BOUNDS = (-60, 56, -16, 82)            # Bildschirm-px, y nach oben; Fußlinie bei y = -4 (Camera.pivot_y)
SOLE_SHIFT = 1                         # px nach unten: die Sohlen des Standbilds stehen direkt auf dem Boden (gemessen)
WINCE_GAIN = 1.6                       # Treffer kräftiger als in der VCMI-Mod: bei 48 px sonst kaum vom Stehen zu unterscheiden
FOOT_Y = -4
ANCHOR = (0 - BOUNDS[0], BOUNDS[3] - FOOT_Y)   # Pixel des Fußpunkts im Renderfenster (Spalte, Zeile)
HEX = 44                               # fheroes2 Battle::Cell::widthPx
WALK_N = 8
STEP_PX = HEX / WALK_N
YAW = 38.0                             # Kamera der VCMI-Mod (Arbeitswert)
GRASS = (79, 107, 46, 255)             # nur Vorschau-Hintergrund
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# flache Grundfarben (keine Stofftextur): Heroes 2 lebt von großen Farbflächen
A.KOB[None] = G.Grubenkobold("C2", textured=False)
# Laufschritt so, dass der Standfuß bei 44 px je Laufzyklus am Boden stehen bleibt
A.STEP = STEP_PX / math.cos(math.radians(YAW)) / ZOOM


def frame_list():
    """(Nr, Gruppe, Beschreibung, Pose, rot, Helmflug, Laufversatz in px)"""
    P = A.P
    rest = P()
    sniff = A.mouse_over(10)
    walk = A.walk()
    # Treffer: Pose der VCMI-Mod (A.hit), für Heroes 2 um WINCE_GAIN verstärkt
    R0 = A.R0
    wince = P(lean_add=-12.0 * WINCE_GAIN, head_tilt=-16.0 * WINCE_GAIN, y=R0["y"] - 0.4 * WINCE_GAIN,
              haft_dir=A.rot2(R0["haft_dir"], 12 * WINCE_GAIN), f_far=(-7.0 - 1.0 * WINCE_GAIN, 0.0))
    wince_mid = A.seq([P(), wince], [2])[1]
    att = {k: A.attack(k) for k in ("front", "up", "down")}
    death = A.death()
    fr = [(1, "Stehen", "Standbild", rest, None, None, 0)]
    for n, i, txt in ((2, 2, "hebt die Schnauze"), (3, 4, "schnuppert, nickt"), (4, 6, "schnuppert, hebt")):
        fr.append((n, "Schnuppern", txt, sniff[i], None, None, 0))
    for i in range(WALK_N):
        fr.append((5 + i, "Laufen", f"Schritt {i + 1}/8", walk[i], None, None, round(STEP_PX * i)))
    fr += [(13, "Treffer", "zuckt zurück", wince_mid, None, None, 0),
           (14, "Treffer", "ganz zurück", wince, None, None, 0),
           (15, "Treffer", "fängt sich", wince_mid, None, None, 0)]
    for n, i, txt in ((16, 2, "hebt die Hacke"), (17, 3, "Hacke senkrecht"), (18, 4, "Hacke über dem Kopf")):
        fr.append((n, "Ausholen", txt, att["front"][i], None, None, 0))
    for n, i, txt in ((19, 6, "Abwärtsschwung"), (20, 7, "Treffer oben"), (21, 8, "Nachschwung")):
        fr.append((n, "Hieb oben", txt, att["up"][i], None, None, 0))
    for n, i, txt in ((22, 6, "Abwärtsschwung"), (23, 7, "Treffer vorn"), (24, 8, "Nachschwung (auch unten)")):
        fr.append((n, "Hieb vorn", txt, att["front"][i], None, None, 0))
    for n, i, txt in ((25, 6, "Abwärtsschwung"), (26, 7, "Treffer unten")):
        fr.append((n, "Hieb unten", txt, att["down"][i], None, None, 0))
    for n, i, txt in ((27, 9, "nimmt die Hacke zurück"), (28, 10, "fast wieder im Stand")):
        fr.append((n, "Zurücknehmen", txt, att["front"][i], None, None, 0))
    for n, i, txt in ((29, 1, "taumelt"), (30, 3, "Helm fliegt los, Kerze erlischt"), (31, 4, "kippt"),
                      (32, 5, "fällt"), (33, 6, "schlägt auf"), (34, 8, "liegt, Helm auf der Schnauze")):
        pose, ang, helm = death[i]
        fr.append((n, "Tod", txt, pose, ("fall", ang), helm, 0))
    return fr


# Animationsabfolge in den Animationsarten der Engine (MonsterAnimInfo::ANIM_TYPE)
ANIMATIONS = {
    "STATIC": [1],
    "IDLE1": [2, 3, 4, 3, 2],
    "MOVE_MAIN": list(range(5, 13)),
    "MOVE_ONE": list(range(5, 13)),
    "WINCE_UP": [13, 14],
    "WINCE_END": [15],
    "ATTACK1": [16, 17, 18, 19, 20],
    "ATTACK1_END": [21, 27, 28],
    "ATTACK2": [16, 17, 18, 22, 23],
    "ATTACK2_END": [24, 27, 28],
    "ATTACK3": [16, 17, 18, 25, 26],
    "ATTACK3_END": [24, 27, 28],
    "DEATH": list(range(29, 35)),
}
ANIM_TEXT = {
    "STATIC": "Stehen", "IDLE1": "Leerlauf: Schnuppern", "MOVE_MAIN": "Laufen (je Feld)", "MOVE_ONE": "Laufen (ein Feld)",
    "WINCE_UP": "Treffer", "WINCE_END": "Treffer, Ende", "ATTACK1": "Angriff oben", "ATTACK1_END": "Angriff oben, Ende",
    "ATTACK2": "Angriff vorn", "ATTACK2_END": "Angriff vorn, Ende", "ATTACK3": "Angriff unten",
    "ATTACK3_END": "Angriff unten, Ende", "DEATH": "Tod (letztes Bild = liegender Körper)",
}


def eye_points(prims):
    return [p["c"] for p in prims if isinstance(p.get("col"), np.ndarray) and np.allclose(p["col"], G.IRIS)]


def stamp_eyes(rgba, buf, prims, cam):
    """Heroes-2-Auge: ein gelbes Pixel am zum Betrachter gewandten Auge, wenn es an dieser Stelle sichtbar ist."""
    eyes = eye_points(prims)
    if not eyes:
        return rgba
    Dm = cam.Y.T @ cam.f
    for e in [min(eyes, key=lambda p: float(p @ Dm))]:
        x, y = cam.project(e)
        c, r = int(math.floor(x - BOUNDS[0])), int(math.floor(BOUNDS[3] - y))
        best = None
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                rr, cc = r + dr, c + dc
                if 0 <= rr < rgba.shape[0] and 0 <= cc < rgba.shape[1] and buf["opaque"][rr, cc]:
                    d = np.linalg.norm(buf["pos"][rr, cc] - e)
                    if d < 1.5 and (best is None or d < best[0]):
                        best = (d, rr, cc)
        if best:
            _, rr, cc = best
            rgba[rr, cc, :3] = (np.clip(G.IRIS * 1.2, 0, 1) * 255).astype(np.uint8)
            if "group" in buf:
                buf["group"][rr, cc] = -4          # eigene Farbgruppe, wird nicht weggerechnet
    return rgba


def render_frame(pose, rot, helm, variant):
    prims, glow = A.scene(pose, None, rot, helm)
    cam = S.Camera(zoom=ZOOM)
    rgba, buf = H.h2_frame(prims, cam, BOUNDS, glow, variant)
    if variant != "A":
        stamp_eyes(rgba, buf, prims, cam)
    if SOLE_SHIFT:
        rgba = np.roll(rgba, SOLE_SHIFT, axis=0)
        rgba[:SOLE_SHIFT] = 0
        if "group" in buf:
            buf["group"] = np.roll(buf["group"], SOLE_SHIFT, axis=0)
            buf["group"][:SOLE_SHIFT] = -1
    return rgba, buf


def font(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, size)


def shift(rgba, dx):
    if dx == 0:
        return rgba
    out = np.zeros((rgba.shape[0], rgba.shape[1] + dx, 4), np.uint8)
    out[:, dx:] = rgba
    return out


# --------------------------------------------------------------------------------------------------------------------
def study():
    """Stilstudie: dasselbe Standbild als A (Heroes-3-Darstellung verkleinert), B und C (Heroes-2-Pixelstil)."""
    pose = A.P()
    imgs, groups = {}, {}
    for v in "ABC":
        rgba, buf = render_frame(pose, None, None, v)
        imgs[v] = rgba
        groups[v] = buf.get("group")
    for v in "BC":
        (imgs[v],), _ = H.group_palette([imgs[v]], [groups[v]])
    crops = {v: imgs[v] for v in imgs}
    # gemeinsamer Ausschnitt
    boxes = [H.bbox(im) for im in crops.values()]
    x0 = min(b[0] for b in boxes) - 4
    x1 = max(b[2] for b in boxes) + 4
    y0 = min(b[1] for b in boxes) - 18
    y1 = ANCHOR[1] + 3
    Z = 5
    labels = {"A": "A  Heroes-3-Darstellung,\n    nur verkleinert (Vergleich)", "B": "B  Heroes-2-Pixelstil,\n    dunkler Umriss",
              "C": "C  Heroes-2-Pixelstil,\n    ohne Umriss"}
    cw = (x1 - x0) * Z
    ch = (y1 - y0) * Z
    peasant = (36, 64)
    W = max(30 + 3 * (cw + 30) + peasant[0] * Z + 60, 1080)
    Hh = 70 + ch + 120 + 140
    sheet = Image.new("RGB", (W, Hh), (236, 232, 222))
    d = ImageDraw.Draw(sheet)
    d.text((30, 18), "Grubenkobold – Stilstudie Heroes 2 (STUDIE, nicht eingebaut)", font=font(22, True), fill=(30, 24, 18))
    d.text((30, 46), "Standbild, gleiche Figur und Pose wie in der VCMI-Mod. 5-fach vergrößert; darunter in Spielgröße.",
           font=font(14), fill=(60, 52, 44))
    xs = 30
    for v in "ABC":
        im = Image.fromarray(crops[v][y0:y1, x0:x1])
        bg = Image.new("RGBA", im.size, GRASS)
        bg.alpha_composite(im)
        big = bg.resize((im.width * Z, im.height * Z), Image.NEAREST)
        sheet.paste(big.convert("RGB"), (xs, 80))
        d.text((xs, 80 + ch + 8), labels[v], font=font(15, v != "A"), fill=(30, 24, 18))
        # Spielgröße
        sheet.paste(bg.convert("RGB"), (xs, 80 + ch + 60))
        b = H.bbox(crops[v])
        d.text((xs + im.width + 10, 80 + ch + 60), f"{b[2] - b[0] + 1} × {b[3] - b[1] + 1} px", font=font(13), fill=(60, 52, 44))
        xs += cw + 30
    # Maßstab: Rahmen des Original-Bauern (nur Maße, keine Originalgrafik)
    px = xs
    top = 80 + ch - peasant[1] * Z - 3 * Z
    d.rectangle([px, top, px + peasant[0] * Z, top + peasant[1] * Z], outline=(150, 40, 30), width=2)
    d.text((px, top + peasant[1] * Z + 8), "Rahmen des Original-Bauern\n36 × 64 px (nur Maß,\nkeine Originalgrafik)", font=font(13),
           fill=(150, 40, 30))
    hb = H.bbox(crops["B"])
    d.text((30, Hh - 120), f"Höhe {hb[3] - hb[1] + 1} px = etwa {round(100 * (hb[3] - hb[1] + 1) / peasant[1])} % des Original-Bauern "
           "(Arbeitswert, Ziel „klein und quirlig“ wie der Imp; am Original-Kobold und -Halbling zu prüfen).",
           font=font(13), fill=(60, 52, 44))
    d.text((30, Hh - 98), "B/C: harte Pixelkanten, vier Tonstufen je Fläche, Glanz nur auf Metall, Auge als ein gelbes Pixel, "
           "Arbeitspalette je Material (noch nicht KB.PAL).", font=font(13), fill=(60, 52, 44))
    d.text((30, Hh - 76), "Kamera und Licht wie in der VCMI-Mod (Arbeitswerte). Hintergrund nur zur Ansicht.", font=font(13),
           fill=(60, 52, 44))
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "studie_stil_abc.png")
    sheet.save(path)
    return path


# --------------------------------------------------------------------------------------------------------------------
def build_all(log=print):
    frames = frame_list()
    rendered = {}
    groups = {}
    t0 = time.time()
    for nr, grp, txt, pose, rot, helm, dx in frames:
        rgba, buf = render_frame(pose, rot, helm, "B")
        rendered[nr] = rgba
        groups[nr] = buf["group"]
        log(f"Bild {nr:2d} {grp:12s} {txt:28s} {time.time() - t0:6.0f} s")
    nrs = sorted(rendered)
    q, ncol = H.group_palette([rendered[n] for n in nrs], [groups[n] for n in nrs])
    for n, im in zip(nrs, q):
        rendered[n] = im

    # Einzelbilder (zugeschnitten) und Versatz zum Fußpunkt
    fdir = os.path.join(OUT, "bilder")
    os.makedirs(fdir, exist_ok=True)
    meta = []
    Image.new("RGBA", (1, 1), (0, 0, 0, 0)).save(os.path.join(fdir, "00.png"))
    meta.append(dict(nr=0, datei="bilder/00.png", gruppe="leer", text="leerer Platzhalter wie im Original", w=1, h=1, x=0, y=0))
    info = {f[0]: f for f in frames}
    for n in nrs:
        im = rendered[n]
        b = H.bbox(im)
        dx = info[n][6]
        crop = im[b[1]:b[3] + 1, b[0]:b[2] + 1]
        Image.fromarray(crop).save(os.path.join(fdir, f"{n:02d}.png"))
        meta.append(dict(nr=n, datei=f"bilder/{n:02d}.png", gruppe=info[n][1], text=info[n][2], w=int(crop.shape[1]),
                         h=int(crop.shape[0]), x=int(b[0] - ANCHOR[0] + dx), y=int(b[1] - ANCHOR[1])))
    hb = H.bbox(rendered[1])
    doc = {
        "_hinweis": "STUDIE 12.12.2026, nicht eingebaut. x/y: Versatz der linken oberen Bildecke zum Fußpunkt der Einheit "
                    "(Mitte des Feldes am Boden) in px, y nach unten. Laufbilder enthalten den Weg über das Feld (44 px je Zyklus).",
        "einheit": "Grubenkobold",
        "zoom": ZOOM,
        "hoehe_standbild_px": int(hb[3] - hb[1] + 1),
        "breite_standbild_px": int(hb[2] - hb[0] + 1),
        "farben": int(ncol),
        "bilder": meta,
        "animationen": ANIMATIONS,
    }
    with open(os.path.join(OUT, "animation.json"), "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
    sheet_path = make_sheet(frames, rendered)
    gif_path = make_preview(frames, rendered)
    return sheet_path, gif_path, doc


def make_sheet(frames, rendered):
    """Sprite-Tabelle: je Zeile eine Bildgruppe, 3-fach vergrößert, mit Fußlinie, Fußpunkt, Bildnummer und
    Animationsabfolge. Laufbilder stehen hier auf der Stelle; ihr Versatz über das Feld steht unter dem Bild."""
    Z = 3
    rows = []
    for f in frames:
        if not rows or rows[-1][0] != f[1]:
            rows.append((f[1], []))
        rows[-1][1].append(f)
    allb = [H.bbox(rendered[f[0]]) for f in frames]
    x0 = min(b[0] for b in allb) - 3
    x1 = max(b[2] for b in allb) + 3
    y0 = min(b[1] for b in allb) - 3
    y1 = max(max(b[3] for b in allb) + 3, ANCHOR[1] + 4)
    cw, chh = (x1 - x0), (y1 - y0)
    label_w = 170
    gap = 14
    max_cells = max(len(r[1]) for r in rows)
    W = label_w + max_cells * (cw * Z + gap) + 30
    row_h = chh * Z + 52
    per_line = 17
    strip_lines = math.ceil(len(frames) / per_line)
    Hh = 120 + len(rows) * row_h + 50 + strip_lines * (chh + 22) + (len(ANIMATIONS) + 4) * 22 + 40
    sheet = Image.new("RGB", (W, Hh), (236, 232, 222))
    d = ImageDraw.Draw(sheet)
    d.text((24, 16), "Grubenkobold – Sprite-Tabelle mit Animationsabfolge (STUDIE, Heroes-2-Stil, Variante B)",
           font=font(22, True), fill=(30, 24, 18))
    hb = H.bbox(rendered[1])
    d.text((24, 48), f"34 Bilder + leeres Bild 0 · 3-fach vergrößert · Standbild {hb[2] - hb[0] + 1} × {hb[3] - hb[1] + 1} px · "
           "rote Linie = Boden, roter Strich = Fußpunkt (Feldmitte)", font=font(14), fill=(60, 52, 44))
    d.text((24, 70), "Laufbilder hier auf der Stelle; im Spiel wandern sie um den angegebenen Versatz über das Feld "
           "(44 px je Laufzyklus, siehe Vorschau).", font=font(14), fill=(60, 52, 44))
    d.text((24, 92), "Arbeitswerte: Größe, Kamera, Licht und Palette noch nicht am Original gemessen (Originaldaten fehlen).",
           font=font(14), fill=(140, 50, 30))
    y = 128
    for name, fs in rows:
        d.text((24, y + 22 + chh * Z // 2 - 10), name, font=font(17, True), fill=(30, 24, 18))
        x = label_w
        for nr, grp, txt, pose, rot, helm, dx in fs:
            im = rendered[nr][y0:y1, x0:x1]
            cell = Image.new("RGBA", (cw, chh), (*GRASS[:3], 255))
            cell.alpha_composite(Image.fromarray(im), (0, 0))
            big = cell.resize((cell.width * Z, cell.height * Z), Image.NEAREST).convert("RGB")
            sheet.paste(big, (x, y + 22))
            gy = y + 22 + (ANCHOR[1] - y0) * Z
            d.line([x, gy, x + big.width - 1, gy], fill=(170, 40, 30), width=1)
            ax = x + (ANCHOR[0] - x0) * Z
            d.line([ax, gy - 6, ax, gy + 6], fill=(170, 40, 30), width=2)
            d.text((x + 2, y + 2), f"{nr}", font=font(14, True), fill=(30, 24, 18))
            d.text((x + 28, y + 4), txt, font=font(11), fill=(70, 60, 50))
            if grp == "Laufen":
                d.text((x + 2, y + 24 + big.height), f"Versatz +{dx} px", font=font(11), fill=(140, 50, 30))
            x += big.width + gap
        y += row_h
    # Spielgröße: alle Bilder 1:1
    d.text((24, y + 6), "Spielgröße (1:1)", font=font(17, True), fill=(30, 24, 18))
    y += 34
    for line in range(strip_lines):
        part = frames[line * per_line:(line + 1) * per_line]
        strip = Image.new("RGBA", (len(part) * (cw + 4), chh), (*GRASS[:3], 255))
        for k, f in enumerate(part):
            strip.alpha_composite(Image.fromarray(rendered[f[0]][y0:y1, x0:x1]), (k * (cw + 4), 0))
        sheet.paste(strip.convert("RGB"), (label_w, y))
        d.text((24, y + chh // 2 - 8), f"Bild {part[0][0]}–{part[-1][0]}", font=font(13), fill=(60, 52, 44))
        y += chh + 22
    # Animationsabfolge
    y += 10
    d.text((24, y), "Animationsabfolge (Animationsarten der Engine, agg/bin_info.h)", font=font(17, True), fill=(30, 24, 18))
    y += 30
    mono = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 14)
    for k, v in ANIMATIONS.items():
        d.text((40, y), f"{k:12s}", font=mono, fill=(30, 24, 18))
        d.text((200, y), f"{ANIM_TEXT[k]}:", font=font(14), fill=(60, 52, 44))
        d.text((520, y), "  ".join(str(n) for n in v), font=font(14, True), fill=(30, 24, 18))
        y += 22
    d.text((40, y + 8), "Treffer im Ziel: letztes Bild von ATTACKn (20 oben, 23 vorn, 26 unten); Zurücknehmen 27–28 teilen sich alle "
           "Richtungen. Bild 1 ist zugleich Standbild.", font=font(13), fill=(60, 52, 44))
    path = os.path.join(OUT, "sprite_tabelle.png")
    sheet.save(path)
    return path


def make_preview(frames, rendered, ms=110):
    """Vorschau als GIF (3-fach). Takt nur zur Ansicht: die Engine spielt mit ihrem eigenen Takt."""
    Z = 3
    allb = [H.bbox(rendered[f[0]]) for f in frames]
    x0 = min(b[0] for b in allb) - 3
    x1 = max(b[2] for b in allb) + 8 + 2 * HEX
    y0 = min(b[1] for b in allb) - 3
    y1 = max(max(b[3] for b in allb) + 3, ANCHOR[1] + 6)
    dxs = {f[0]: f[6] for f in frames}

    def canvas(nr, cell):
        im = rendered[nr]
        c = Image.new("RGBA", (x1 - x0, y1 - y0), GRASS)
        c.alpha_composite(Image.fromarray(im[y0:min(y1, im.shape[0]), x0:min(x1, im.shape[1])]), (cell * HEX + dxs.get(nr, 0), 0))
        dd = ImageDraw.Draw(c)
        gy = ANCHOR[1] - y0
        for k in range(3):
            ax = ANCHOR[0] - x0 + k * HEX
            dd.line([ax - HEX // 2 + 1, gy, ax + HEX // 2 - 1, gy], fill=(64, 88, 36, 255))
        return c.resize((c.width * Z, c.height * Z), Image.NEAREST).convert("P", palette=Image.Palette.ADAPTIVE, colors=255)

    seq = []
    seq += [(1, 0)] * 6 + [(n, 0) for n in ANIMATIONS["IDLE1"]] + [(1, 0)] * 4
    seq += [(n, 0) for n in ANIMATIONS["MOVE_MAIN"]] + [(n, 1) for n in ANIMATIONS["MOVE_MAIN"]] + [(1, 2)] * 4
    for a in ("ATTACK2", "ATTACK1", "ATTACK3"):
        seq += [(n, 2) for n in ANIMATIONS[a] + ANIMATIONS[a + "_END"]] + [(1, 2)] * 3
    seq += [(n, 2) for n in ANIMATIONS["WINCE_UP"] + ANIMATIONS["WINCE_END"]] + [(1, 2)] * 3
    seq += [(n, 2) for n in ANIMATIONS["DEATH"]] + [(ANIMATIONS["DEATH"][-1], 2)] * 10
    imgs = [canvas(n, c) for n, c in seq]
    path = os.path.join(OUT, "vorschau.gif")
    imgs[0].save(path, save_all=True, append_images=imgs[1:], duration=ms, loop=0, disposal=1)
    return path


def load_rendered():
    """Einzelbilder aus art/.../bilder zurück ins Renderfenster setzen (für Vorschau und Tabelle ohne neues Rendern)."""
    with open(os.path.join(OUT, "animation.json"), encoding="utf-8") as f:
        doc = json.load(f)
    frames = frame_list()
    dxs = {f[0]: f[6] for f in frames}
    W, Hh = BOUNDS[1] - BOUNDS[0], BOUNDS[3] - BOUNDS[2]
    rendered = {}
    for b in doc["bilder"][1:]:
        im = np.array(Image.open(os.path.join(OUT, b["datei"])).convert("RGBA"))
        full = np.zeros((Hh, W, 4), np.uint8)
        c, r = ANCHOR[0] + b["x"] - dxs[b["nr"]], ANCHOR[1] + b["y"]
        full[r:r + im.shape[0], c:c + im.shape[1]] = im
        rendered[b["nr"]] = full
    return frames, rendered


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if "--nur-vorschau" in sys.argv:
        fr, rd = load_rendered()
        print("Tabelle:", make_sheet(fr, rd))
        print("Vorschau:", make_preview(fr, rd))
        sys.exit(0)
    print("Studie:", study(), flush=True)
    if "--studie" not in sys.argv:
        sheet, gif, doc = build_all(lambda s: print(s, flush=True))
        print("Tabelle:", sheet)
        print("Vorschau:", gif)
        print("Standbild:", doc["breite_standbild_px"], "x", doc["hoehe_standbild_px"], "px,", doc["farben"], "Farben")
