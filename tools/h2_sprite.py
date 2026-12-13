#!/usr/bin/env python3
"""Heroes-2-Darstellung für Kreaturen aus dem numpy-SDF-Renderer (STUDIE, Arbeitsplan C3/D).

Grundlage: das abgenommene 3D-Modell aus der VCMI-Mod (tools/modell/, numpy-Renderer npsdf). Neu ist nur die
Darstellung, nach den Regeln aus docs/STIL_H2.md und dem Sprite-Standard der Alpha (gemessen an HEROES2.AGG):

- Spielgröße direkt rechnen, kein Verkleinern eines großen Bildes; harte Pixelkanten, keine Halbtransparenz.
- Je Fläche wenige Töne: tiefer Schatten, Schatten, Mittelton, Licht; Glanzpunkte nur auf Metall, Edelstein, Augen.
- Eine dunkle Konturfamilie (warmes Schwarzbraun) für den Umriss, Innenlinien nur dort, wo ein Körperteil vor einem
  anderen liegt (Tiefensprung), nicht an jeder Kante.
- Flächenfarbe beruhigt (Stoffkorn und Feinstruktur geglättet), große Muster bleiben.

Varianten für die Stilstudie:
  A  "Heroes-3-Darstellung verkleinert" (weiche Kanten, volle Tonwerte) als Vergleich
  B  Heroes-2-Pixelstil mit dunklem Umriss und Innenlinien
  C  Heroes-2-Pixelstil ohne Umriss, nur Innenlinien und Schattenkante

Die Palette ist hier noch eine gemeinsame Arbeitspalette je Einheit. Die echte Heroes-2-Palette (KB.PAL) liegt nur in
der eigenen HEROES2.AGG; tools/palette_tool.py rechnet die fertigen Bilder darauf, sobald sie lokal vorliegt.
Alle Schwellen und Tonstufen sind Arbeitswerte, nicht am Original gemessen.
"""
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

# Tonstufen (gerenderte Helligkeit relativ zur Flächenfarbe -> Stufe). Grenzen nach der gemessenen Verteilung des
# Standbilds (12.12.2026: Quantile 5/25/50/75/95 % = 0.16/0.32/0.49/0.78/1.10), Stufen Arbeitswerte.
BANDS = ((0.24, 0.50), (0.44, 0.72), (0.80, 0.95), (99.0, 1.12))
HIGHLIGHT_AT = 1.0                 # ab hier Glanzpunkt, aber nur auf glänzenden Materialien
HIGHLIGHT_LEVEL = 1.5
SATURATION = 1.15                  # Heroes 2: kräftigere Grundfarben als Heroes 3
SHINY = {S.STEEL, S.GOLD, S.GEM, S.SILVER}
WARM_BLACK = np.array([0.10, 0.065, 0.04])
DEPTH_STEP = 5.0                   # Tiefensprung in Modelleinheiten (= px bei Zoom 1), ab dem eine Innenlinie entsteht


def render_buffers(prims, cam, bounds, glow=None):
    """Rendert mit 3×3 Untermustern und wählt je Pixel einen einzigen Oberflächenpunkt (harte Kanten)."""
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
    # Tiefe entlang der Blickrichtung (größer = weiter hinten)
    Dm = cam.Y.T @ cam.f
    depth = p @ Dm
    return dict(img=img, rgb=rgb, pos=p, mat=m, emis=e, opaque=opaque, depth=depth, cov=cov)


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


def h2_frame(prims, cam, bounds, glow=None, variant="B", clean=0, base_colors=None):
    """Ein Bild im Heroes-2-Stil. Rückgabe: RGBA uint8 (harte Alpha) und Puffer für Messungen.
    clean: Durchgänge des Mehrheitsfilters auf den Tonstufen (0 = aus).
    base_colors: feste Grundfarben je Material (derive_base_colors); None = Flächenfarbe des Modells.
    Beide Optionen sind für die Anpassung nach der Messung an Originalen (Arbeitsplan C1) gedacht."""
    buf = render_buffers(prims, cam, bounds, glow)
    op = buf["opaque"]
    H, W = op.shape
    if variant == "A":
        a = S.downsample(buf["img"], SS)
        return (np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), buf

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
    # Schatten etwas wärmer und satter, Lichter etwas heller (gemalte Wirkung)
    warm = np.array([1.04, 0.97, 0.88])
    out = np.where((level < 0.7)[..., None], out * warm, out)
    grey = (out @ LUMA)[..., None]
    out = grey + (out - grey) * SATURATION
    fire = (mat == S.FIRE) | (buf["emis"] > 0.5)
    out[fire] = lit[fire]                     # Kerzenflamme bleibt Licht
    out = np.clip(out, 0, 1)

    # Innenlinien: Pixel, vor dem (in einem Nachbarpixel) ein Körperteil deutlich weiter vorn liegt
    d = buf["depth"]
    inner = np.zeros_like(op)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        nb_op = np.roll(np.roll(op, dy, 0), dx, 1)
        nb_d = np.roll(np.roll(d, dy, 0), dx, 1)
        inner |= op & nb_op & (d - nb_d > DEPTH_STEP)
    inner &= ~fire
    out[inner] = out[inner] * 0.5 * warm

    # Umriss: Randpixel der Silhouette
    edge = np.zeros_like(op)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        edge |= op & ~np.roll(np.roll(op, dy, 0), dx, 1)
    edge &= ~fire
    if variant == "B":
        out[edge] = 0.45 * WARM_BLACK + 0.55 * (out[edge] * 0.35)
    elif variant == "C":
        out[edge] = np.minimum(out[edge], alb_s[edge] * 0.66)

    rgba = np.zeros((H, W, 4), np.uint8)
    rgba[..., :3] = (out * 255 + 0.5).astype(np.uint8)
    rgba[..., 3] = np.where(op, 255, 0)
    # Farbgruppe je Pixel für die Palette: Material, Umriss (-2) oder Flamme (-3)
    group = np.where(op, mat, -1)
    group = np.where(fire & op, -3, group)
    if variant == "B":
        group = np.where(edge, -2, group)
    buf["group"] = group
    return rgba, buf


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
    """Mittlere Größe gleichfarbiger Flächen (4er-Nachbarschaft) und Anteil der Einzelpixel."""
    op = rgba[..., 3] > 0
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


def bbox(rgba):
    ys, xs = np.where(rgba[..., 3] > 0)
    if len(ys) == 0:
        return None
    return xs.min(), ys.min(), xs.max(), ys.max()
