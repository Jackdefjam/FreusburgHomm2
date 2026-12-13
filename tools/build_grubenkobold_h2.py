#!/usr/bin/env python3
"""Grubenkobold im Heroes-2-Stil (STUDIE, nicht eingebaut): Einzelbilder, Sprite-Tabelle mit Animationsabfolge,
Vorschau und Vorher/nachher-Vergleich (die Stilstudie A/B/C vom 12.12.2026 bleibt als Bild erhalten).

  python3 tools/build_grubenkobold_h2.py            alles
  python3 tools/build_grubenkobold_h2.py --studie   nur Vorher/nachher-Vergleich (Standbild)
  python3 tools/build_grubenkobold_h2.py --nur-vorschau   Tabelle und Vorschau aus den gespeicherten Einzelbildern

Figur und Bewegungen sind die abgenommenen Entwürfe der VCMI-Mod (tools/modell/, Abnahmen 25./26.10.2026:
Stand, Mouse-over, Laufen, Überkopfhieb, Treffer, Tod mit fliegendem Helm). Neu sind Darstellung (tools/h2_sprite.py),
Bildzahl und Aufbau nach Heroes 2:

- Bildfolge nach dem Muster des Original-Bauern (PEAS_FRM.BIN, Maße aus der Alpha `freusburger-fheroes2`):
  Bild 0 leer, Stehen/Leerlauf, Laufen 8, Treffer 3, Angriff in drei Richtungen mit gemeinsamem Ausholen, Tod.
- Zuordnung zu den Animationsarten der Engine (agg/bin_info.h, MonsterAnimInfo::ANIM_TYPE).
- Laufen wie in Heroes 2: Die Bilder selbst wandern über das Feld (44 px, Battle::Cell::widthPx); die Engine
  verschiebt Läufer nicht (battle_interface.cpp). Der Standfuß bleibt dadurch am Boden stehen.

Am 13.12.2026 an den Originalen eingestellt (tools/vergleich_original.py) und nach Gregors Stilleitfaden gestaltet
(docs/STILLEITFADEN_H2.md, Umsetzung docs/STIL_H2.md): Höhe 61 px, Kamera 15° hoch und 30° gedreht, durchgehende
Schattierung mit kräftigem Hauptlicht auf der Heroes-2-Palette KB.PAL (aus der eigenen HEROES2.AGG, nur lokal; ohne
sie fällt das Skript auf eine Arbeitspalette zurück), höchstens 5 Töne je Material, schwarzer Umriss, Glanzpixel,
Bodenschatten unter den Füßen (im RGBA-Bild Alpha 128 = Transform 2 der Engine), Modellvariante C2H2 mit leicht
vergrößerten Erkennungsmerkmalen, Schweife in den Hieben. Der Vorschau-Takt bleibt nur zur Ansicht.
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
ZOOM = 1.27                            # Höhe 60 px über dem Fuß
ELEVATION = 15.0                       # Kamera-Höhenwinkel (VCMI-Mod: 24°)
TEXTURED = True                        # Stoff- und Fellstruktur des VCMI-Modells
GROUND_Y = 0.8                         # Bodenebene im Modell (knapp unter den Sohlen)
SHADOW_LIGHT = (0.0, 0.92, 0.38)       # Licht für den Bodenschatten: steil von vorn oben, Schatten direkt unter den Füßen
MODEL_VARIANT = "C2H2"                 # C2 mit leicht vergrößerten Erkennungsmerkmalen (Stilleitfaden: Lesbarkeit)
BOUNDS = (-80, 76, -24, 112)           # Bildschirm-px, y nach oben; Fußlinie bei y = -4 (Camera.pivot_y)
SOLE_SHIFT = None                      # px nach unten, damit die Sohlen des Standbilds in Zeile -1 stehen (wie die
                                       # Originale); wird am Standbild gemessen (calibrate_sole)
WINCE_GAIN = 1.6                       # Treffer kräftiger als in der VCMI-Mod: bei 48 px sonst kaum vom Stehen zu unterscheiden
FOOT_Y = -4
ANCHOR = (0 - BOUNDS[0], BOUNDS[3] - FOOT_Y)   # Pixel des Fußpunkts im Renderfenster (Spalte, Zeile)
HEX = 44                               # fheroes2 Battle::Cell::widthPx
WALK_N = 8
STEP_PX = HEX / WALK_N
YAW = 30.0                             # Seitenansicht mit leichter 3/4-Drehung (Stilleitfaden; VCMI-Mod: 38°)
GRASS = (79, 107, 46, 255)             # nur Vorschau-Hintergrund
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# Modell mit Struktur (gerendert) und ohne (Grundfarben je Material für die Stufengrenze des Leitfadens)
MODELS = {"bild": G.Grubenkobold(MODEL_VARIANT, textured=TEXTURED), "grund": G.Grubenkobold(MODEL_VARIANT, textured=False)}
A.KOB[None] = MODELS["bild"]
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
            if "tone_group" in buf:
                buf["tone_group"][rr, cc] = -1
    return rgba


def render_frame(pose, rot, helm, variant, shadow=True):
    A.KOB[None] = MODELS["grund"]
    base_prims, _ = A.scene(pose, None, rot, helm)
    A.KOB[None] = MODELS["bild"]
    prims, glow = A.scene(pose, None, rot, helm)
    cam = camera()
    rgba, buf = H.h2_frame(prims, cam, BOUNDS, glow, variant, shadow=(GROUND_Y, SHADOW_LIGHT) if shadow else None,
                           base_prims=base_prims)
    if variant != "A":
        stamp_eyes(rgba, buf, prims, cam)
    if SOLE_SHIFT:
        k = SOLE_SHIFT
        cut = slice(0, k) if k > 0 else slice(k, None)      # herausgeschobene Zeilen leeren
        rgba = np.roll(rgba, k, axis=0)
        rgba[cut] = 0
        for key in ("group", "tone_group"):
            if key in buf:
                buf[key] = np.roll(buf[key], k, axis=0)
                buf[key][cut] = -1
    return rgba, buf


def camera():
    return S.Camera(elevation=ELEVATION, yaw=YAW, zoom=ZOOM)


# Smear-Frames (Stilleitfaden): schnelle Hiebe bekommen einen weiß-hellblauen Schweif hinter der führenden
# Hackenspitze. Bild -> (Angriffsrichtung, Bilder der VCMI-Folge vom Ausgangspunkt bis jetzt, ...)
# und Anteil des Weges seit dem Ausgangspunkt, den der Schweif zeigt
SMEAR = {19: ("up", (4, 5, 6), 0.45), 22: ("front", (4, 5, 6), 0.45), 25: ("down", (4, 5, 6), 0.45),
         20: ("up", (5, 6, 7), 0.6), 23: ("front", (5, 6, 7), 0.6), 26: ("down", (5, 6, 7), 0.6)}
SMEAR_WHITE = (0.99, 0.99, 0.99)       # KB.PAL 10
SMEAR_BLUE = (0.75, 0.79, 0.99)        # KB.PAL 63, hellblau


def _pick_points(pose):
    """3D-Punkte der Hacke für eine Pose, wie sie das Modell baut: Mitte des Hackenkopfs, vordere und hintere Spitze."""
    A.scene(pose, None)
    kob = A.KOB[None]
    _, d, perp = kob.pick_frame
    hl = 10.0 * 1.45 * kob.v.get("pick_scale", 1.0)          # Grundstufe trägt die beschlagene Hacke (upgrade)
    mid = kob.pick_tip - d * 0.8
    return mid, mid + perp * hl - d * 2.2, mid - perp * hl * 0.9 - d * 1.0


def _arc(p0, p1, p2, n=400):
    """Punkte auf dem Kreisbogen durch p0, p1, p2 (2D) von p0 nach p2; bei fast geraden Punkten eine Linie."""
    (ax, ay), (bx, by), (cx, cy) = p0, p1, p2
    dd = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    if abs(dd) < 1e-6:
        return np.linspace(p0, p2, n)
    ux = ((ax * ax + ay * ay) * (by - cy) + (bx * bx + by * by) * (cy - ay) + (cx * cx + cy * cy) * (ay - by)) / dd
    uy = ((ax * ax + ay * ay) * (cx - bx) + (bx * bx + by * by) * (ax - cx) + (cx * cx + cy * cy) * (bx - ax)) / dd
    r = math.hypot(ax - ux, ay - uy)
    a0, a1, a2 = (math.atan2(y - uy, x - ux) for x, y in (p0, p1, p2))

    def ccw(a, b):
        return (b - a) % (2 * math.pi)
    span = ccw(a0, a2)
    if ccw(a0, a1) > span:                # p1 liegt auf dem anderen Bogen: im Uhrzeigersinn
        span = span - 2 * math.pi
    ang = a0 + np.linspace(0, span, n)
    return np.column_stack([ux + r * np.cos(ang), uy + r * np.sin(ang)])


def add_smear(rgba, group, tone, nr, attacks):
    """Schweif als Sichel: die Fläche, die der äußere Teil der führenden Hackenspitze seit dem vorigen Bild überstrichen
    hat, nur in freien Pixeln (nie über die Figur); jung weiß, älter hellblau. Farbgruppe -6 (bleibt bei der
    Stufengrenze außen vor)."""
    if nr not in SMEAR:
        return rgba, group, tone
    kind, seq_, frac = SMEAR[nr]
    cam = camera()
    proj = {"mitte": [], "vorn": [], "hinten": []}
    for i in seq_:
        for key, p in zip(("mitte", "vorn", "hinten"), _pick_points(attacks[kind][i])):
            x, y = cam.project(p)
            proj[key].append((x - BOUNDS[0], BOUNDS[3] - y + (SOLE_SHIFT or 0)))

    def length(ps):
        return sum(math.dist(ps[k], ps[k + 1]) for k in range(len(ps) - 1))
    tip_key = max(("vorn", "hinten"), key=lambda k: length(proj[k]))     # die Spitze mit dem weitesten Weg führt
    tip = _arc(*proj[tip_key])
    mid = _arc(*proj["mitte"])
    if nr in (20, 23, 26):                 # Treffer: nur der Weg seit dem vorigen Bild
        tip, mid = tip[len(tip) // 2:], mid[len(mid) // 2:]
    k0 = int(len(tip) * (1 - frac))
    tip, mid = tip[k0:], mid[k0:]
    Hh, Ww = rgba.shape[:2]
    age = np.full((Hh, Ww), -1.0)
    for k in range(len(tip)):
        u = k / max(len(tip) - 1, 1)                       # 0 alt, 1 jetzt
        a = mid[k] + (tip[k] - mid[k]) * 0.35              # nur der äußere Teil der Spitze schweift
        for s_ in np.linspace(0, 1, 24):
            x, y = a + (tip[k] - a) * s_
            c, r = int(math.floor(x)), int(math.floor(y))
            if 0 <= r < Hh and 0 <= c < Ww:
                age[r, c] = max(age[r, c], u)
    free = rgba[..., 3] < 255
    paint = free & (age >= 0)
    out = rgba.copy()
    g = group.copy()
    out[paint, :3] = (np.array(SMEAR_BLUE) * 255 + 0.5).astype(np.uint8)
    out[paint & (age >= 0.45), :3] = (np.array(SMEAR_WHITE) * 255 + 0.5).astype(np.uint8)
    out[paint, 3] = 255
    g[paint] = -6
    t = tone.copy()
    t[paint] = -1
    return out, g, t


def font(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, size)


def shift(rgba, dx):
    if dx == 0:
        return rgba
    out = np.zeros((rgba.shape[0], rgba.shape[1] + dx, 4), np.uint8)
    out[:, dx:] = rgba
    return out


# --------------------------------------------------------------------------------------------------------------------
def study(new_frame=None):
    """Vorher/nachher (nur eigene Bilder): Stand vom 12.12. gegen die am 13.12. an den Originalen eingestellte Fassung,
    mit den Messwerten. Die Originale selbst erscheinen hier nicht, nur ihre gemessenen Spannen als Zahlen.
    new_frame: (Bild, linke obere Ecke zum Fußpunkt) des fertigen Standbilds aus dem Gesamtbau; sonst neu gerechnet."""
    global ZOOM, ELEVATION, SOLE_SHIFT, YAW
    import vergleich_original as V
    keep = (ZOOM, ELEVATION, YAW)
    prof = {k: getattr(H, k) for k in ("SHADING", "LIGHT", "GRAIN_OFF", "BANDS", "SATURATION", "OUTLINE_BLACK",
                                        "HIGHLIGHT_LEVEL")}
    # Fassung vom 12.12.2026: vier Tonstufen, flache Farben, Licht der VCMI-Mod, Zoom 1,03, Kamera 24°,
    # Arbeitspalette, ohne Schatten
    ZOOM, ELEVATION, SOLE_SHIFT, YAW = 1.03, 24.0, 1, 38.0
    H.set_profile(SHADING="stufen", LIGHT={}, GRAIN_OFF=False, BANDS=((0.24, 0.50), (0.44, 0.72), (0.80, 0.95), (99.0, 1.12)),
                  SATURATION=1.15, OUTLINE_BLACK=0.45, HIGHLIGHT_LEVEL=1.5)
    keep_models = dict(MODELS)
    MODELS["bild"] = MODELS["grund"] = G.Grubenkobold("C2", textured=False)
    old, buf = render_frame(A.P(), None, None, "B", shadow=False)
    (old,), _ = H.group_palette([old], [buf["group"]])
    # Fassung nach dem Stilleitfaden
    ZOOM, ELEVATION, YAW = keep
    H.set_profile(**prof)
    MODELS.update(keep_models)
    SOLE_SHIFT = None

    def crop(im):
        b = H.bbox(im)
        return im[b[1]:b[3] + 1, b[0]:b[2] + 1], (b[0] - ANCHOR[0], b[1] - ANCHOR[1])

    if new_frame is None:
        calibrate_sole()
        new, buf = render_frame(A.P(), None, None, "B")
        new = finish_palette({1: new}, {1: buf["group"]}, {1: buf["tone_group"]})[0][1]
        n, ntl = crop(new)
    else:
        n, ntl = new_frame
    o, otl = crop(old)
    mo = V.measure(o, otl)
    mn = V.measure(n, ntl, shadow_mask=(n[..., 3] == H.SHADOW_ALPHA))
    Z = 5
    L, R, T, Bt = -30, 30, -66, 4                  # Ausschnitt um den Fußpunkt (px)
    cw, ch = (R - L) * Z, (Bt - T) * Z
    W = 30 + 2 * (cw + 30) + 560
    Hh = 60 + ch + 40 + (Bt - T) + 40
    sheet = Image.new("RGB", (W, Hh), (236, 232, 222))
    d = ImageDraw.Draw(sheet)
    d.text((30, 14), "Grubenkobold – vorher / nach dem Stilleitfaden, geprüft an den Heroes-2-Originalen (STUDIE, 13.12.2026)",
           font=font(19, True), fill=(30, 24, 18))
    d.text((30 + 2 * (cw + 30), 50), "5-fach vergrößert, darunter Spielgröße; rote Linie = Fußpunkt", font=font(12),
           fill=(90, 80, 70))
    for k, (title, im, tl) in enumerate((("vorher (12.12.)", o, otl), ("nach Stilleitfaden (13.12.)", n, ntl))):
        cell = Image.new("RGBA", (R - L, Bt - T), GRASS)
        cell.alpha_composite(Image.fromarray(im), (tl[0] - L, tl[1] - T))
        x = 30 + k * (cw + 30)
        sheet.paste(cell.resize((cw, ch), Image.NEAREST).convert("RGB"), (x, 50))
        d.line([x, 50 + (0 - T) * Z, x + cw, 50 + (0 - T) * Z], fill=(170, 40, 30), width=1)
        d.text((x, 50 + ch + 8), title, font=font(14, True), fill=(30, 24, 18))
        sheet.paste(cell.convert("RGB"), (x, 50 + ch + 34))
    rows = [("Messwert (Standbild)", "Originale Stufe 1", "vorher", "Leitfaden"),
            ("Höhe über dem Fuß", "59–68 px", f"{mo['hoehe_ueber_fuss']} px", f"{mn['hoehe_ueber_fuss']} px"),
            ("Farben im Bild", "72–110", str(mo["farben"]), str(mn["farben"])),
            ("Helligkeit", "0,22–0,39", f"{mo['helligkeit']:.2f}", f"{mn['helligkeit']:.2f}"),
            ("Kontrast", "0,21–0,34", f"{mo['kontrast']:.2f}", f"{mn['kontrast']:.2f}"),
            ("Umriss-Helligkeit", "0,02–0,10", f"{mo['rand_helligkeit']:.2f}", f"{mn['rand_helligkeit']:.2f}"),
            ("gleichfarbige Flächen Ø", "1,3–1,6 px", f"{mo['bueschel_mittel']:.1f} px", f"{mn['bueschel_mittel']:.1f} px"),
            ("davon Einzelpixel", "76–84 %", f"{mo['bueschel_einzelpixel_anteil']:.0%}", f"{mn['bueschel_einzelpixel_anteil']:.0%}"),
            ("Bodenschatten", "immer", "nein", f"ja, {mn.get('schatten_pixel', 0)} px")]
    x0 = 30 + 2 * (cw + 30)
    y = 70
    for r_ in rows:
        for c, txt in enumerate(r_):
            d.text((x0 + (0, 190, 340, 430)[c], y), txt.replace(".", ",") if c >= 2 else txt, font=font(13, r_ is rows[0]),
                   fill=(30, 24, 18))
        y += 26
    d.text((x0, y + 14), "Originale: Bauer, Kobold, Fee, Zentaur, Halbling, Skelett\n(Standbilder, gemessen mit "
           "tools/vergleich_original.py).\nHier nur die Zahlen, keine Originalgrafik.", font=font(12), fill=(90, 80, 70))
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "stil_vorher_nachher.png")
    sheet.save(path)
    return path


# --------------------------------------------------------------------------------------------------------------------
def calibrate_sole():
    """Verschiebung so, dass die Sohlen des Standbilds in Zeile -1 über dem Fußpunkt stehen (alle Originale: -1)."""
    global SOLE_SHIFT
    SOLE_SHIFT = 0
    rgba, _ = render_frame(A.P(), None, None, "B", shadow=False)
    b = H.bbox(rgba, opaque_only=True)
    SOLE_SHIFT = (ANCHOR[1] - 1) - b[3]
    return SOLE_SHIFT


def finish_palette(frames_by_nr, groups_by_nr, tones_by_nr=None):
    """Heroes-2-Palette, wenn lokal vorhanden; sonst Arbeitspalette je Material."""
    nrs = sorted(frames_by_nr)
    if H.kb_palette() is not None:
        q = [H.quantize_kb(frames_by_nr[n], groups_by_nr[n])[0] for n in nrs]
        if tones_by_nr is not None:
            q = H.limit_steps(q, [tones_by_nr[n] for n in nrs])     # Leitfaden: höchstens 5 Stufen je Material
        out = dict(zip(nrs, q))
        name = "KB.PAL"
    else:
        q, _ = H.group_palette([frames_by_nr[n] for n in nrs], [groups_by_nr[n] for n in nrs])
        out = dict(zip(nrs, q))
        name = "Arbeitspalette (KB.PAL fehlt lokal)"
    allpix = np.concatenate([f[..., :3][f[..., 3] == 255] for f in out.values()])
    return out, name, int(len(np.unique(allpix, axis=0)))


def build_all(log=print):
    frames = frame_list()
    rendered = {}
    groups = {}
    tones = {}
    log(f"Sohlen-Ausrichtung: {calibrate_sole()} px")
    attacks = {k: A.attack(k) for k in ("front", "up", "down")}
    t0 = time.time()
    for nr, grp, txt, pose, rot, helm, dx in frames:
        rgba, buf = render_frame(pose, rot, helm, "B")
        rgba, buf["group"], buf["tone_group"] = add_smear(rgba, buf["group"], buf["tone_group"], nr, attacks)
        rendered[nr] = rgba
        groups[nr] = buf["group"]
        tones[nr] = buf["tone_group"]
        a = rgba[..., 3] > 0
        cut = " – ABGESCHNITTEN (BOUNDS zu klein)" if a[0].any() or a[-1].any() or a[:, 0].any() or a[:, -1].any() else ""
        log(f"Bild {nr:2d} {grp:12s} {txt:28s} {time.time() - t0:6.0f} s{cut}")
    nrs = sorted(rendered)
    rendered, palette_name, ncol = finish_palette(rendered, groups, tones)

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
    hb = H.bbox(rendered[1], opaque_only=True)
    doc = {
        "_hinweis": "STUDIE 13.12.2026 (an Originalen eingestellt), nicht eingebaut. x/y: Versatz der linken oberen Bildecke zum "
                    "Fußpunkt der Einheit (Mitte des Feldes am Boden) in px, y nach unten. Laufbilder enthalten den Weg über das "
                    "Feld (44 px je Zyklus). Pixel mit Alpha 128 sind Bodenschatten (in der Engine Transform-Stufe 2).",
        "palette": palette_name,
        "kamera_grad": ELEVATION,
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
    hb = H.bbox(rendered[1], opaque_only=True)
    d.text((24, 48), f"34 Bilder + leeres Bild 0 · 3-fach vergrößert · Standbild {hb[2] - hb[0] + 1} × {hb[3] - hb[1] + 1} px · "
           "rote Linie = Boden, roter Strich = Fußpunkt (Feldmitte)", font=font(14), fill=(60, 52, 44))
    d.text((24, 70), "Laufbilder hier auf der Stelle; im Spiel wandern sie um den angegebenen Versatz über das Feld "
           "(44 px je Laufzyklus, siehe Vorschau).", font=font(14), fill=(60, 52, 44))
    d.text((24, 92), "Gestaltet nach dem Stilleitfaden (13.12.2026, docs/STIL_H2.md): höchstens 5 Stufen je Material, "
           "schwarzer Umriss, Glanzpixel, Schweife bei den Hieben, Bodenschatten (dunkle Fläche).", font=font(14), fill=(140, 50, 30))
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
    if "--studie" in sys.argv:
        print("Studie:", study(), flush=True)
    else:
        sheet, gif, doc = build_all(lambda s: print(s, flush=True))
        print("Tabelle:", sheet)
        print("Vorschau:", gif)
        print("Standbild:", doc["breite_standbild_px"], "x", doc["hoehe_standbild_px"], "px,", doc["farben"], "Farben")
        b1 = [b for b in doc["bilder"] if b["nr"] == 1][0]
        f1 = np.array(Image.open(os.path.join(OUT, b1["datei"])).convert("RGBA"))
        print("Studie:", study((f1, (b1["x"], b1["y"]))), flush=True)
