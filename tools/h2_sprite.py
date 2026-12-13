#!/usr/bin/env python3
"""Heroes-2-Darstellung für Kreaturen aus dem numpy-SDF-Renderer (STUDIE, Arbeitsplan C3/D).

Grundlage: das abgenommene 3D-Modell aus der VCMI-Mod (tools/modell/, numpy-Renderer npsdf). Neu ist nur die
Darstellung, eingestellt am 13.12.2026 durch Vergleich mit den Heroes-2-Originalen (docs/STIL_H2.md Abschnitt 3):

- Spielgröße direkt rechnen, kein Verkleinern eines großen Bildes; harte Pixelkanten, keine Halbtransparenz.
- Schattierung durchgehend (Mittel der getroffenen Unterabtastungen je Pixel), auf die Farbrampen der Heroes-2-Palette
  gerechnet: So entstehen die feinen, gleichmäßigen Rampen der Originale. Licht für Heroes 2: kräftiges Hauptlicht,
  wenig Umgebungsverdeckung, kein Material-Rauschen.
- Kräftigere Farben nur auf farbigen Flächen; weiße und eiserne Flächen bleiben neutral (KB.PAL hat dunkle Töne nur
  als satte Rampen oder als Grau).
- Fast schwarzer Umriss, Innenlinien nur dort, wo ein Körperteil vor einem anderen liegt (Tiefensprung).
- Bodenschatten als eigener Bildanteil (Alpha SHADOW_ALPHA, in der Engine Transform-Stufe 2).

Schattierungsarten (SHADING):
  "glatt"   durchgehend, wie oben (seit 13.12.2026)
  "stufen"  vier Tonstufen je Fläche (Studie vom 12.12.2026, bleibt für den Vorher/nachher-Vergleich)
Varianten: A "Heroes-3-Darstellung verkleinert" (nur Vergleich), B mit dunklem Umriss (gewählt), C ohne Umriss.
"""
from contextlib import contextmanager
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "modell"))
import npsdf as S  # noqa: E402

SS = 3
# Untermuster je Pixel, von der Mitte nach außen: so wird jedes Pixel aus genau einem Oberflächenpunkt gefärbt
_ORDER = [(1, 1), (0, 1), (1, 0), (1, 2), (2, 1), (0, 0), (0, 2), (2, 0), (2, 2)]
LUMA = np.array([0.299, 0.587, 0.114])

# Darstellungsprofil, eingestellt am 13.12.2026 durch Vergleich mit den Heroes-2-Originalen der Stufe 1 (Bauer, Kobold,
# Fee, Zentaur, Halbling, Skelett) und Bogenschütze, Zwerg, Ork (tools/vergleich_original.py, docs/kreaturen/GRUBENKOBOLD.md).
# Ziel: Helligkeit 0,24–0,31, Kontrast 0,21–0,25, Umriss-Helligkeit 0,02–0,10, gleichfarbige Flächen im Mittel 1,3–1,6 px
# mit 76–84 % Einzelpixeln, 72–110 Farben je Bild.
SHADING = "glatt"
# Stilleitfaden (Gregor, 13.12.2026, docs/STIL_H2.md): höchstens fünf Helligkeitsstufen je Material, ohne Rasterung
# (MAX_STEPS, über alle Bilder einer Einheit gleich, siehe tone_groups und limit_steps); Umriss Schwarz; Innenlinien als
# dunklere Töne der Materialfarbe, nie Schwarz; harte einzelne Glanzpixel auf Metall (weiß, auf Gold hellgelb)
MAX_STEPS = 5
SPECULAR_L = 0.50                  # glatt: ab dieser Helligkeit (beleuchtet) auf Metall ein Glanzpixel, wenn örtlich am hellsten
INTERIOR_MIN_V = 0.08              # Innenpixel nie dunkler als dieser Farbwert (kein Schwarz innerhalb der Silhouette)
# rampen (verworfen 13.12.2026, wirkte flach und matschig): jede Grundfarbe bekommt eine feste Farbrampe und darauf
# höchstens fünf Stufen
RAMP_LEVELS = (0.42, 0.62, 0.85, 1.15)          # Grenzen der Lichtstärke (beleuchtet / Grundfarbe) zwischen den Stufen
RAMP_SHADES = (0.42, 0.60, 0.80, 1.00, 1.25)    # Helligkeit der fünf Stufen relativ zur aufgehellten Grundfarbe
RAMP_INNER = 0.28                               # Innenlinie (Sel-Outlining): noch dunklerer Ton derselben Rampe
RAMP_BASE_GAMMA = 1.0                           # Grundfarbe aufhellen: L -> L**g (1 = nicht aufhellen)
RAMP_SPECULAR = 1.55                            # ab dieser Lichtstärke auf Metall: einzelnes Glanzpixel
RAMP_NEUTRAL = 0.15                             # Grundfarben mit weniger relativer Buntheit nehmen die Graurampe
OUTLINE_RGB = (0, 0, 0)                         # Umriss: Schwarz (Originale: Index 36)
TONE = (1.0, 0.0, 0.85)            # glatt: Helligkeit L -> a * L**g + b
LIGHT = dict(wrap=0.1, ao=0.4, shadow=0.55, key=1.4)   # Renderer-Licht (npsdf.SHADE) für Heroes 2; {} = wie VCMI-Mod
GRAIN_OFF = True                   # Material-Rauschen des Renderers aus (die Originale haben keins)
INNER_DARK = 0.4                   # glatt: Innenlinien auf diesen Anteil abdunkeln
# stufen: Tonstufen (gerenderte Helligkeit relativ zur Flächenfarbe -> Stufe)
BANDS = ((0.22, 0.42), (0.42, 0.66), (0.78, 0.98), (99.0, 1.28))
HIGHLIGHT_AT = 1.0                 # ab hier Glanzpunkt, aber nur auf glänzenden Materialien
HIGHLIGHT_LEVEL = 1.7
SATURATION = 1.8                   # Heroes 2: kräftige, warme Farbrampen (wirkt nur auf farbige Flächen)
OUTLINE_BLACK = 0.9                # Umriss fast schwarz (Originale: Randpixel zu 80–100 % fast schwarz)
NEUTRAL_CHROMA = 0.10              # Flächenfarben mit weniger Buntheit (max-min, 0–1) gelten als neutral
SHADOW_ALPHA = 128                 # Kennzeichen für Bodenschatten im RGBA-Bild (Engine: Transform 2 = starkes Abdunkeln)


def set_profile(**kw):
    """Darstellungsprofil setzen (Werte siehe oben), z. B. nach der Messung an Originalen."""
    g = globals()
    for k, v in kw.items():
        if k not in g:
            raise KeyError(k)
        g[k] = v
SHINY = {S.STEEL, S.GOLD, S.GEM, S.SILVER}
WARM_BLACK = np.array([0.10, 0.065, 0.04])
DEPTH_STEP = 5.0                   # Tiefensprung in Modelleinheiten (= px bei Zoom 1), ab dem eine Innenlinie entsteht


@contextmanager
def h2_light():
    """Renderer-Licht für Heroes 2 (LIGHT, GRAIN_OFF) nur für die Dauer eines Bildes setzen."""
    shade0 = dict(S.SHADE)
    mat0 = dict(S.MAT)
    try:
        S.SHADE.update(LIGHT)
        if GRAIN_OFF:
            for k, v in mat0.items():
                S.MAT[k] = tuple(v[:4]) + (0.0,) + tuple(v[5:])
        yield
    finally:
        S.SHADE.clear()
        S.SHADE.update(shade0)
        S.MAT.clear()
        S.MAT.update(mat0)


def render_buffers(prims, cam, bounds, glow=None):
    """Rendert mit 3×3 Untermustern und wählt je Pixel einen einzigen Oberflächenpunkt (harte Kanten).
    rgb_mittel: Mittel der Unterabtastungen, die die Figur treffen (für die glatte Schattierung)."""
    with h2_light():
        img, emis, pos, mat = S.render(prims, cam, bounds, ss=SS, glow=glow, extra=True)
    H, W = img.shape[0] // SS, img.shape[1] // SS
    cov = img[:H * SS, :W * SS, 3].reshape(H, SS, W, SS).mean(axis=(1, 3))
    rgb = np.zeros((H, W, 3))
    p = np.zeros((H, W, 3))
    m = np.full((H, W), -1)
    e = np.zeros((H, W))
    found = np.zeros((H, W), bool)
    for dy, dx in _ORDER:
        hit = img[dy::SS, dx::SS, 3][:H, :W] > 0.5
        take = hit & ~found
        rgb[take] = img[dy::SS, dx::SS, :3][:H, :W][take]
        p[take] = pos[dy::SS, dx::SS][:H, :W][take]
        m[take] = mat[dy::SS, dx::SS][:H, :W][take]
        e[take] = emis[dy::SS, dx::SS][:H, :W][take]
        found |= take
    opaque = found & (cov >= 0.5)
    hits = img[:H * SS, :W * SS, 3].reshape(H, SS, W, SS) > 0.5
    cols = img[:H * SS, :W * SS, :3].reshape(H, SS, W, SS, 3)
    rgb_mean = (cols * hits[..., None]).sum(axis=(1, 3)) / np.maximum(hits.sum(axis=(1, 3)), 1)[..., None]
    # Tiefe entlang der Blickrichtung (größer = weiter hinten)
    Dm = cam.Y.T @ cam.f
    depth = p @ Dm
    return dict(img=img, rgb=rgb, rgb_mittel=rgb_mean, pos=p, mat=m, emis=e, opaque=opaque, depth=depth, cov=cov,
                pos_voll=pos, mat_voll=mat)


def _median3(values, valid):
    """3×3-Median je Kanal, nur über gültige Nachbarn (glättet Stoffkorn, Kanten bleiben)."""
    H, W, C = values.shape
    pad = np.pad(values, ((1, 1), (1, 1), (0, 0)), mode="edge")
    vpad = np.pad(valid, 1)
    stack, vstack = [], []
    for dy in range(3):
        for dx in range(3):
            stack.append(pad[dy:dy + H, dx:dx + W])
            vstack.append(vpad[dy:dy + H, dx:dx + W])
    st = np.stack(stack)                     # 9,H,W,C
    vs = np.stack(vstack)[..., None]         # 9,H,W,1
    st = np.where(vs, st, np.nan)
    med = np.nanmedian(st, axis=0)
    return np.where(np.isnan(med), values, med)


def ground_shadow(prims, cam, bounds, opaque, ground_y, light, reach=60.0):
    """Schlagschatten der Figur auf dem Boden (Ebene y = ground_y im Modell), als Maske in Spielgröße.
    Für jedes Pixel: Sichtstrahl mit dem Boden schneiden, von dort Richtung Licht prüfen, ob die Figur im Weg ist."""
    sx0, sx1, sy0, sy1 = bounds
    W, H = int(round(sx1 - sx0)), int(round(sy1 - sy0))
    xs = sx0 + np.arange(W) + 0.5
    ys = sy1 - np.arange(H) - 0.5
    gx, gy = np.meshgrid(xs, ys)
    z_ = getattr(cam, "zoom", 1.0)
    gx = gx / z_
    gy = cam.pivot_y + (gy - cam.pivot_y) / z_
    o_w = gx.reshape(-1, 1) * cam.r + gy.reshape(-1, 1) * cam.u - cam.f * 300.0
    Yt = cam.Y.T
    O = o_w @ Yt.T
    Dm = Yt @ cam.f
    t = (ground_y - O[:, 1]) / Dm[1]
    G = O + Dm * t[:, None]
    Lm = Yt @ S.norm(np.asarray(light, float))
    cand = np.where(~opaque.reshape(-1))[0]
    shade = np.zeros(len(G), bool)
    if len(cand):
        P = G[cand] + Lm * 0.6
        tt = np.zeros(len(cand))
        hit = np.zeros(len(cand), bool)
        active = np.arange(len(cand))
        for _ in range(64):
            if len(active) == 0:
                break
            d = S.scene_sdf(prims, P[active] + Lm * tt[active, None])
            done = d < 0.25
            hit[active[done]] = True
            tt[active] += np.maximum(d * 0.9, 0.2)
            active = active[(~done) & (tt[active] < reach)]
        shade[cand] = hit
    return shade.reshape(H, W)


_KB = None


def kb_palette():
    """Heroes-2-Palette aus data/original/kb_palette.json (nur lokal, aus der eigenen HEROES2.AGG); None, wenn sie fehlt."""
    global _KB
    if _KB is None:
        import json
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "original", "kb_palette.json")
        if not os.path.exists(path):
            return None
        _KB = np.array(json.load(open(path)), np.int32)
    return _KB


def quantize_kb(rgba, group=None):
    """Deckende Pixel auf die nächste Farbe der Heroes-2-Palette (ohne Farbwechsel-Bereich 214–241).
    Abstand gewichtet wie in tools/palette_tool.py. Schattenpixel (Alpha SHADOW_ALPHA) bleiben Schatten.
    group (Farbgruppen aus h2_frame): Innenpixel (alles außer Umriss -2) bekommen kein Schwarz (Leitfaden: innerhalb
    der Silhouette keine harten schwarzen Linien)."""
    pal = kb_palette()
    if pal is None:
        return rgba, False
    usable = np.array([i for i in range(1, 256) if not 214 <= i <= 241])
    v = pal.max(axis=1) / 255.0
    inner_ok = np.array([i for i in usable if v[i] >= INTERIOR_MIN_V])
    out = rgba.copy()
    op = rgba[..., 3] == 255
    w = np.array([2, 4, 3])
    sel_all = [(op, usable)] if group is None else [(op & (group == -2), usable), (op & (group != -2), inner_ok)]
    for sel, idx in sel_all:
        if not sel.any():
            continue
        cand = pal[idx]
        pix = rgba[..., :3][sel].astype(np.int32)
        d = (((pix[:, None, :] - cand[None]) ** 2) * w).sum(axis=2)
        out[..., :3][sel] = cand[d.argmin(axis=1)].astype(np.uint8)
    return out, True


def _family(i):
    for name, rng in RAMPS.items():
        if i in rng:
            return name
    return "sonst"


def limit_steps(frames, tones, max_steps=None):
    """Leitfaden: höchstens max_steps Töne je Material (tones: Gruppennummern aus tone_groups, -1 = frei), über alle
    Bilder einer Einheit gleich, sonst flackern die Farben in der Animation. Die benutzten Farben einer Gruppe werden in
    Lab in max_steps Gruppen geteilt (gewichtetes k-means), jede Gruppe wird ihre häufigste Farbe."""
    max_steps = max_steps or MAX_STEPS
    pal = kb_palette()
    if pal is None or not max_steps:
        return frames
    key_of = {tuple(c): i for i, c in reversed(list(enumerate(pal.tolist())))}
    labp = _lab(pal.astype(float) / 255)
    counts = {}
    for fr, tg in zip(frames, tones):
        sel = (fr[..., 3] == 255) & (tg >= 0)
        for (r, g, b), t in zip(fr[..., :3][sel].tolist(), tg[sel].tolist()):
            i = key_of.get((r, g, b))
            if i is not None:
                counts.setdefault(t, {})
                counts[t][i] = counts[t].get(i, 0) + 1
    remap = {}
    for t, cnt in counts.items():
        idx = np.array(sorted(cnt, key=lambda i: labp[i][0]))
        if len(idx) <= max_steps:
            continue
        w = np.array([cnt[i] for i in idx], float)
        X = labp[idx]
        # Startwerte: gleichmäßig nach Helligkeit verteilt
        cum = np.cumsum(w) / w.sum()
        cent = np.array([X[min(np.searchsorted(cum, q), len(idx) - 1)] for q in np.linspace(0.1, 0.9, max_steps)])
        for _ in range(40):
            lab_ = ((X[:, None, :] - cent[None]) ** 2).sum(axis=2).argmin(axis=1)
            new = np.array([np.average(X[lab_ == c], axis=0, weights=w[lab_ == c]) if (lab_ == c).any() else cent[c]
                            for c in range(max_steps)])
            if np.allclose(new, cent):
                break
            cent = new
        lab_ = ((X[:, None, :] - cent[None]) ** 2).sum(axis=2).argmin(axis=1)
        for c in range(max_steps):
            members = idx[lab_ == c]
            if len(members):
                rep_i = max(members, key=lambda i: cnt[i])
                for i in members:
                    remap[(t, int(i))] = int(rep_i)
    out = []
    for fr, tg in zip(frames, tones):
        fr = fr.copy()
        ys, xs = np.where((fr[..., 3] == 255) & (tg >= 0))
        for y, x_ in zip(ys, xs):
            i = key_of.get(tuple(int(c) for c in fr[y, x_, :3]))
            j = remap.get((int(tg[y, x_]), i))
            if j is not None and j != i:
                fr[y, x_, :3] = pal[j]
        out.append(fr)
    return out

def _mode_filter(values, mat, valid, passes):
    """Mehrheitsfilter (3×3) je Material: Tonstufen bilden zusammenhängende Büschel statt Einzelpixel."""
    H, W = values.shape
    for _ in range(passes):
        pad_v = np.pad(values, 1, mode="edge")
        pad_m = np.pad(mat, 1, mode="constant", constant_values=-9)
        pad_ok = np.pad(valid, 1)
        cand = np.unique(values[valid])
        counts = np.zeros((len(cand), H, W), np.int16)
        for dy in range(3):
            for dx in range(3):
                v = pad_v[dy:dy + H, dx:dx + W]
                same = pad_ok[dy:dy + H, dx:dx + W] & (pad_m[dy:dy + H, dx:dx + W] == mat)
                for k, c in enumerate(cand):
                    counts[k] += (same & (v == c)).astype(np.int16)
        best = cand[np.argmax(counts, axis=0)]
        own = np.zeros((H, W), np.int16)
        for k, c in enumerate(cand):
            own = np.where(values == c, counts[k], own)
        # nur wechseln, wenn eine andere Stufe echt häufiger ist (Gleichstand behält den eigenen Wert)
        win = counts.max(axis=0) > own
        values = np.where(valid & win, best, values)
    return values


def _kmeans(x, k, iters=25):
    """Einfaches k-Means (deterministisch: Startwerte über die Helligkeit verteilt, Ausreißer zuletzt)."""
    order = np.argsort(x @ LUMA)
    c = x[order[np.linspace(0, len(x) - 1, k).astype(int)]].astype(float)
    if k >= 2:
        # der Farbpunkt, der am weitesten von allen anderen Startwerten liegt, ersetzt den letzten Startwert
        d = np.sqrt(((x[:, None, :] - c[None, :-1]) ** 2).sum(axis=2)).min(axis=1)
        c[-1] = x[np.argmax(d)]
    for _ in range(iters):
        lab = np.argmin(((x[:, None, :] - c[None]) ** 2).sum(axis=2), axis=1)
        for j in range(k):
            if (lab == j).any():
                c[j] = x[lab == j].mean(axis=0)
    return c


def derive_base_colors(prims, cam, bounds, glow=None, max_dist=0.12, k_max=6):
    """Feste Grundfarben je Material, ermittelt am Standbild (für alle Bilder einer Einheit gleich, damit nichts flackert).
    Je Material so viele Grundfarben, bis jede Flächenfarbe höchstens max_dist (RGB 0–1) von ihrer Grundfarbe entfernt
    ist: kleine, deutlich andere Flächen wie die roten Hosenträger behalten so ihre eigene Farbe."""
    buf = render_buffers(prims, cam, bounds, glow)
    op = buf["opaque"]
    _, col, _ = S.scene_sdf(prims, buf["pos"][op], want_col=True)
    mat = buf["mat"][op]
    out = {}
    for m in np.unique(mat):
        x = np.clip(col[mat == m], 0, 1)
        distinct = len(np.unique(np.round(x, 3), axis=0))
        for k in range(1, min(k_max, distinct) + 1):
            c = _kmeans(x, k)
            d = np.sqrt(((x[:, None, :] - c[None]) ** 2).sum(axis=2)).min(axis=1)
            if d.max() <= max_dist:
                break
            # weiter mit mehr Grundfarben; Ausreißer bekommen beim nächsten k einen eigenen Startwert
            far = x[np.argmax(d)]
            c = np.vstack([c, far])
        out[int(m)] = c if len(c) <= k_max else c[:k_max]
    return out


def h2_frame(prims, cam, bounds, glow=None, variant="B", clean=0, base_colors=None, shadow=None, base_prims=None):
    """Ein Bild im Heroes-2-Stil. Rückgabe: RGBA uint8 (harte Alpha) und Puffer für Messungen.
    clean: Durchgänge des Mehrheitsfilters auf den Tonstufen (0 = aus).
    base_colors: feste Grundfarben je Material (derive_base_colors); None = Flächenfarbe des Modells.
    Beide Optionen sind für die Anpassung nach der Messung an Originalen (Arbeitsplan C1) gedacht.
    shadow: (Bodenhöhe im Modell, Lichtrichtung) für einen Schlagschatten auf dem Boden; None = ohne.
    base_prims: dasselbe Modell ohne Struktur (flache Grundfarben) für die Wahl der Farbrampe (rampen)."""
    buf = render_buffers(prims, cam, bounds, glow)
    op = buf["opaque"]
    H, W = op.shape
    if variant == "A":
        a = S.downsample(buf["img"], SS)
        return (np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), buf

    mat = buf["mat"]
    lit = buf["rgb"]
    fire = (mat == S.FIRE) | (buf["emis"] > 0.5)
    mode = SHADING if (SHADING != "rampen" or kb_palette() is not None) else "glatt"
    ramp = None
    if mode == "rampen":
        out, ramp = _shade_ramps(prims, buf, base_prims)
    elif mode == "glatt":
        out = _shade_smooth(buf)
    else:
        out = _shade_bands(prims, buf, base_colors, clean)
    out[fire] = lit[fire]                     # Kerzenflamme bleibt Licht
    out = np.clip(out, 0, 1)
    warm = np.array([1.04, 0.97, 0.88])

    # Innenlinien: Pixel, vor dem (in einem Nachbarpixel) ein Körperteil deutlich weiter vorn liegt
    d = buf["depth"]
    inner = np.zeros_like(op)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        nb_op = np.roll(np.roll(op, dy, 0), dx, 1)
        nb_d = np.roll(np.roll(d, dy, 0), dx, 1)
        inner |= op & nb_op & (d - nb_d > DEPTH_STEP)
    inner &= ~fire
    if ramp is not None:
        out[inner] = ramp["inner"][inner]     # Sel-Outlining: dunklerer Ton derselben Farbrampe, kein Schwarz
    else:
        out[inner] = out[inner] * (INNER_DARK if mode == "glatt" else 0.5) * warm

    # Glanzlichter (Leitfaden): einzelne harte Pixel, weiß auf Eisen, hellgelb auf Gold, an örtlich hellsten Stellen
    spec = np.zeros_like(op)
    if mode == "glatt":
        shiny = op & np.isin(mat, list(SHINY)) & ~inner
        Ls = np.where(shiny, buf["rgb_mittel"] @ LUMA, -1.0)
        pad = np.pad(Ls, 1, constant_values=-1.0)
        neigh = np.max([pad[1 + dy:1 + dy + H, 1 + dx:1 + dx + W] for dy in (-1, 0, 1) for dx in (-1, 0, 1)
                        if (dy, dx) != (0, 0)], axis=0)
        spec = shiny & (Ls >= SPECULAR_L) & (Ls > neigh)
        gold = spec & (mat == S.GOLD)
        out[spec & ~gold] = (1.0, 1.0, 1.0)
        out[gold] = (1.0, 0.97, 0.75)

    # Umriss: Randpixel der Silhouette
    edge = np.zeros_like(op)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        edge |= op & ~np.roll(np.roll(op, dy, 0), dx, 1)
    edge &= ~fire
    if variant == "B" and (ramp is not None or (mode == "glatt" and kb_palette() is not None)):
        out[edge] = np.array(OUTLINE_RGB) / 255.0
    elif variant == "B":
        out[edge] = OUTLINE_BLACK * WARM_BLACK + (1 - OUTLINE_BLACK) * (out[edge] * 0.35)
    elif variant == "C":
        out[edge] = out[edge] * 0.66

    rgba = np.zeros((H, W, 4), np.uint8)
    rgba[..., :3] = (out * 255 + 0.5).astype(np.uint8)
    rgba[..., 3] = np.where(op, 255, 0)
    if shadow is not None and variant != "A":
        sm = ground_shadow(prims, cam, bounds, op, shadow[0], shadow[1])
        rgba[sm & ~op] = (0, 0, 0, SHADOW_ALPHA)
        buf["shadow"] = sm & ~op
    # Farbgruppe je Pixel für die Palette: Material, Umriss (-2) oder Flamme (-3)
    group = np.where(op, mat, -1)
    group = np.where(fire & op, -3, group)
    group = np.where(spec & ~edge, -5, group)
    if variant == "B":
        group = np.where(edge, -2, group)
    buf["group"] = group
    buf["spec"] = spec & ~edge
    buf["tone_group"] = tone_groups(op & (group >= 0), mat, buf["pos"], prims, base_prims)
    return rgba, buf


FAMILY_ID = {}


def tone_groups(interior, mat, pos, prims, base_prims):
    """Leitfaden „3–5 Helligkeitsstufen pro Material“: Material im Sinne des Zeichners = Materialart des Modells und
    Farbfamilie seiner Grundfarbe (weißes Hemd und braune Hose sind beide Stoff, aber zwei Materialien). Die Grundfarbe
    stammt aus dem Modell ohne Struktur (base_prims). Ergebnis: Gruppennummer je Pixel, -1 = keine Stufengrenze."""
    tone = np.full(interior.shape, -1)
    if not interior.any():
        return tone
    m = mat[interior]
    if kb_palette() is None:
        tone[interior] = m * 16
        return tone
    if not FAMILY_ID:
        FAMILY_ID.update({name: i for i, name in enumerate(RAMPS)})
    _, base, _ = S.scene_sdf(base_prims if base_prims is not None else prims, pos[interior], want_col=True)
    fam = np.array([FAMILY_ID[ramp_for(np.clip(c, 0, 1), int(mm))] for c, mm in zip(base, m)])
    tone[interior] = m * 16 + fam
    return tone


# Farbrampen der Heroes-2-Palette (KB.PAL), je von hell nach dunkel; 214–241 (Farbwechsel) bleiben gesperrt
RAMPS = {"grau": range(10, 36), "braun": range(37, 63), "blau": range(63, 85), "gruen": range(85, 108),
         "gelb": range(108, 131), "violett": range(131, 152), "tuerkis": range(152, 175), "rot": range(175, 198),
         "orange": range(198, 214)}
# Gemeinsame Grundfarbrampen je Material (Leitfaden: Haut, Stahl, Gold, Holz, Leder teilen sich Rampen); bei mehreren
# Kandidaten entscheidet der Farbton der Grundfarbe (z. B. rote Hosenträger aus Leder, weißes Hemd aus Stoff)
MATERIAL_RAMPS = {S.FUR: ("braun",), S.HAIR: ("braun",), S.WOOD: ("braun",), S.BONE: ("braun", "grau"),
                  S.LEATHER: ("braun", "rot"), S.CLOTH: ("grau", "braun", "rot", "blau", "gruen"),
                  S.SKIN: ("orange", "rot", "braun"), S.STEEL: ("grau",), S.SILVER: ("grau",), S.GOLD: ("gelb",)}
_RAMP_CACHE = {}


def _lab(rgb):
    """sRGB 0–1 -> CIE-Lab (D65)."""
    c = np.where(rgb > 0.04045, ((rgb + 0.055) / 1.055) ** 2.4, rgb / 12.92)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.9505, 1.0, 1.089])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], axis=-1)


def _ramp_table():
    if "tab" not in _RAMP_CACHE:
        pal = kb_palette().astype(float) / 255
        tab = {}
        for name, rng in RAMPS.items():
            idx = np.array(list(rng))
            cols = pal[idx]
            tab[name] = (idx, cols, cols @ LUMA, _lab(cols))
        _RAMP_CACHE["tab"] = tab
    return _RAMP_CACHE["tab"]


def ramp_for(base, mat=None):
    """Farbrampe für eine Grundfarbe (RGB 0–1) und ihr Material: die Kandidaten des Materials (MATERIAL_RAMPS), Grau für
    fast unbunte Farben, sonst die Rampe, deren Ton bei gleicher Helligkeit am nächsten liegt (Lab-Abstand)."""
    key = (int(mat) if mat is not None else None,) + tuple(np.round(base, 2))
    hit = _RAMP_CACHE.get(key)
    if hit is not None:
        return hit
    tab = _ramp_table()
    cand = MATERIAL_RAMPS.get(mat, tuple(tab))
    mx, mn = float(base.max()), float(base.min())
    neutral = mx <= 1e-3 or (mx - mn) / mx < RAMP_NEUTRAL
    if len(cand) == 1:
        name = cand[0]
    elif neutral and "grau" in cand:
        name = "grau"
    else:
        L = float(base @ LUMA)
        Lb = max(L, 1e-4) ** RAMP_BASE_GAMMA
        lifted = np.clip(base * (Lb / max(L, 1e-4)), 0, 1)
        lab = _lab(lifted)
        best = None
        for nm, (idx, cols, lum, labs) in tab.items():
            if nm == "grau" or nm not in cand:
                continue
            j = int(np.argmin(np.abs(lum - Lb)))
            d = float(np.sum((labs[j][1:] - lab[1:]) ** 2)) + 0.25 * float((labs[j][0] - lab[0]) ** 2)
            if best is None or d < best[0]:
                best = (d, nm)
        name = best[1]
    _RAMP_CACHE[key] = name
    return name


def _ramp_pick(name, target_L):
    idx, cols, lum, _ = _ramp_table()[name]
    j = np.abs(lum[None, :] - np.asarray(target_L)[:, None]).argmin(axis=1)
    return cols[j]


def _shade_ramps(prims, buf, base_prims):
    """Stilleitfaden 13.12.2026: je Grundfarbe eine Farbrampe der Heroes-2-Palette, höchstens fünf Helligkeitsstufen,
    keine Rasterung; Innenlinien dunkler in derselben Rampe; einzelne helle Glanzpixel auf Metall."""
    op = buf["opaque"]
    H, W = op.shape
    out = np.zeros((H, W, 3))
    inner = np.zeros((H, W, 3))
    if not op.any():
        return out, dict(inner=inner)
    _, base, _ = S.scene_sdf(base_prims if base_prims is not None else prims, buf["pos"][op], want_col=True)
    base = np.clip(base, 0, 1)
    lit = buf["rgb_mittel"][op]
    Lb = np.maximum(base @ LUMA, 1e-4)
    f = (lit @ LUMA) / Lb                       # Lichtstärke samt Struktur, relativ zur Grundfarbe
    level = np.searchsorted(np.array(RAMP_LEVELS), f)
    Lb_up = Lb ** RAMP_BASE_GAMMA
    names = np.array([ramp_for(c, m) for c, m in zip(base, buf["mat"][op])])
    shade = np.array(RAMP_SHADES)[level]
    res = np.zeros((len(base), 3))
    inn = np.zeros((len(base), 3))
    for nm in np.unique(names):
        sel = names == nm
        res[sel] = _ramp_pick(nm, Lb_up[sel] * shade[sel])
        inn[sel] = _ramp_pick(nm, Lb_up[sel] * RAMP_INNER)
    # Glanzlichter: einzelne weiße (Eisen) bzw. hellgelbe (Gold) Pixel an den hellsten Stellen
    mat = buf["mat"][op]
    shiny = np.isin(mat, list(SHINY))
    Lfull = np.full((H, W), -1.0)
    Lfull[op] = np.where(shiny, f, -1.0)
    pad = np.pad(Lfull, 1, constant_values=-1.0)
    neigh = np.max([pad[1 + dy:1 + dy + H, 1 + dx:1 + dx + W] for dy in (-1, 0, 1) for dx in (-1, 0, 1)
                    if (dy, dx) != (0, 0)], axis=0)
    spec = (Lfull >= RAMP_SPECULAR) & (Lfull > neigh)
    pal = kb_palette().astype(float) / 255
    out[op] = res
    inner[op] = inn
    gold = spec & np.isin(buf["mat"], [S.GOLD])
    out[spec & ~gold] = pal[10]                 # Weiß
    out[gold] = pal[108]                        # Hellgelb
    return out, dict(inner=inner, spec=spec)


def _shade_smooth(buf):
    """Durchgehende Schattierung (Originale, 13.12.2026): Mittel der Unterabtastungen, Tonkurve TONE, kräftigere Farben
    nur auf farbigen Flächen. Die Rampen entstehen danach beim Rechnen auf KB.PAL."""
    rgb = buf["rgb_mittel"]
    L = rgb @ LUMA
    a, b, g = TONE
    L2 = np.clip(a * np.power(np.maximum(L, 1e-4), g) + b, 0.0, 1.0)
    out = rgb * (L2 / np.maximum(L, 1e-4))[..., None]
    mx, mn = out.max(axis=2), out.min(axis=2)
    chroma = (mx - mn) / np.maximum(mx, 1e-3)              # relative Buntheit des beleuchteten Pixels
    colored = np.clip((chroma - 0.12) / 0.10, 0, 1)[..., None]
    grey = (out @ LUMA)[..., None]
    return grey + (out - grey) * (1 + (SATURATION - 1) * colored)


def _shade_bands(prims, buf, base_colors, clean):
    """Vier Tonstufen je Fläche (Studie vom 12.12.2026)."""
    op = buf["opaque"]
    H, W = op.shape
    # Flächenfarbe (ohne Licht) am gewählten Oberflächenpunkt
    alb = np.zeros((H, W, 3))
    if op.any():
        _, col, _ = S.scene_sdf(prims, buf["pos"][op], want_col=True)
        alb[op] = np.clip(col, 0, 1)
    if base_colors:
        mat_all = buf["mat"]
        for m, cols in base_colors.items():
            sel = op & (mat_all == m)
            if sel.any():
                lab = np.argmin(((alb[sel][:, None, :] - cols[None]) ** 2).sum(axis=2), axis=1)
                alb[sel] = cols[lab]
    alb_s = alb
    lit = buf["rgb"]
    mat = buf["mat"]

    shade = (lit @ LUMA) / np.maximum(alb_s @ LUMA, 0.03)
    level = np.full((H, W), BANDS[-1][1])
    for upper, lv in reversed(BANDS):
        level = np.where(shade < upper, lv, level)
    shiny = np.isin(mat, list(SHINY))
    level = np.where(shiny & (shade >= HIGHLIGHT_AT), HIGHLIGHT_LEVEL, level)
    if clean:
        level = _mode_filter(level, mat, op & ~np.isin(mat, [S.FIRE]), clean)

    out = alb_s * level[..., None]
    # Schatten etwas wärmer und satter (gemalte Wirkung). Neutrale Flächen (weißes Hemd, Eisen) bleiben neutral:
    # Wärme und Sättigung wirken nur, wo die Flächenfarbe selbst farbig ist.
    warm = np.array([1.04, 0.97, 0.88])
    chroma = alb_s.max(axis=2) - alb_s.min(axis=2)
    colored = np.clip((chroma - NEUTRAL_CHROMA) / 0.08, 0, 1)[..., None]
    out = np.where((level < 0.7)[..., None], out * (1 + (warm - 1) * colored), out)
    grey = (out @ LUMA)[..., None]
    return grey + (out - grey) * (1 + (SATURATION - 1) * colored)


# Farbbudget je Materialgruppe (zusammen höchstens etwa 64 Farben, wie eine Kreatur im Original grob belegt)
BUDGET = {S.CLOTH: 10, S.SKIN: 6, S.WOOD: 4, S.LEATHER: 7, S.HAIR: 4, S.GOLD: 5, S.GEM: 6, S.STEEL: 7, S.FUR: 6,
          S.BONE: 3, -2: 3, -3: 3}


def group_palette(frames, groups):
    """Arbeitspalette je Materialgruppe (Median Cut ohne Dithering): seltene, wichtige Farben wie Flamme, Gold und
    Hosenträger gehen nicht in den großen Flächen unter. Ersetzt später das Umrechnen auf KB.PAL."""
    from PIL import Image
    out = [f.copy() for f in frames]
    keys = np.unique(np.concatenate([g[g != -1] for g in groups]))
    total = 0
    for k in keys:
        pix = np.concatenate([f[..., :3][g == k] for f, g in zip(frames, groups)])
        n = BUDGET.get(int(k), 4)
        uniq = np.unique(pix, axis=0)
        if len(uniq) <= n:
            total += len(uniq)
            continue
        side = int(math.ceil(math.sqrt(len(pix))))
        pad = np.repeat(pix[:1], side * side, axis=0)
        pad[:len(pix)] = pix
        pal = Image.fromarray(pad.reshape(side, side, 3)).quantize(colors=n, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        total += n
        for f, g in zip(out, groups):
            sel = g == k
            if not sel.any():
                continue
            row = f[..., :3][sel].reshape(1, -1, 3)
            q = np.array(Image.fromarray(row).quantize(palette=pal, dither=Image.Dither.NONE).convert("RGB")).reshape(-1, 3)
            f[..., :3][sel] = q
    return out, total


def cluster_stats(rgba):
    """Mittlere Größe gleichfarbiger Flächen (4er-Nachbarschaft) und Anteil der Einzelpixel (nur deckende Pixel)."""
    op = rgba[..., 3] == 255
    key = (rgba[..., 0].astype(np.int64) << 16) | (rgba[..., 1].astype(np.int64) << 8) | rgba[..., 2]
    seen = np.zeros_like(op)
    sizes = []
    H, W = op.shape
    for y0, x0 in zip(*np.where(op)):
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
    sizes = np.array(sizes)
    return float(sizes.mean()), float((sizes == 1).mean())


def shared_palette(frames, colors=40):
    """Gemeinsame Arbeitspalette für alle Bilder einer Einheit (ohne Dithering). Ersetzt später KB.PAL."""
    from PIL import Image
    pix = np.concatenate([f[..., :3][f[..., 3] > 0] for f in frames])
    if len(pix) == 0:
        return frames
    side = int(math.ceil(math.sqrt(len(pix))))
    pad = np.zeros((side * side, 3), np.uint8)
    pad[:len(pix)] = pix
    pad[len(pix):] = pix[0]
    pal_img = Image.fromarray(pad.reshape(side, side, 3)).quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    out = []
    for f in frames:
        im = Image.fromarray(f[..., :3]).quantize(palette=pal_img, dither=Image.Dither.NONE).convert("RGB")
        q = np.array(im)
        g = f.copy()
        g[..., :3] = np.where(f[..., 3:4] > 0, q, 0)
        out.append(g)
    return out


def bbox(rgba, opaque_only=False):
    ys, xs = np.where(rgba[..., 3] == 255) if opaque_only else np.where(rgba[..., 3] > 0)
    if len(ys) == 0:
        return None
    return xs.min(), ys.min(), xs.max(), ys.max()
