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
    return dict(img=img, rgb=rgb, rgb_mittel=rgb_mean, pos=p, mat=m, emis=e, opaque=opaque, depth=depth, cov=cov)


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


def quantize_kb(rgba):
    """Deckende Pixel auf die nächste Farbe der Heroes-2-Palette (ohne Farbwechsel-Bereich 214–241).
    Abstand gewichtet wie in tools/palette_tool.py. Schattenpixel (Alpha SHADOW_ALPHA) bleiben Schatten."""
    pal = kb_palette()
    if pal is None:
        return rgba, False
    usable = np.array([i for i in range(1, 256) if not 214 <= i <= 241])
    cand = pal[usable]
    out = rgba.copy()
    op = rgba[..., 3] == 255
    pix = rgba[..., :3][op].astype(np.int32)
    w = np.array([2, 4, 3])
    d = (((pix[:, None, :] - cand[None]) ** 2) * w).sum(axis=2)
    out[..., :3][op] = cand[d.argmin(axis=1)].astype(np.uint8)
    return out, True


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


def h2_frame(prims, cam, bounds, glow=None, variant="B", clean=0, base_colors=None, shadow=None):
    """Ein Bild im Heroes-2-Stil. Rückgabe: RGBA uint8 (harte Alpha) und Puffer für Messungen.
    clean: Durchgänge des Mehrheitsfilters auf den Tonstufen (0 = aus).
    base_colors: feste Grundfarben je Material (derive_base_colors); None = Flächenfarbe des Modells.
    Beide Optionen sind für die Anpassung nach der Messung an Originalen (Arbeitsplan C1) gedacht.
    shadow: (Bodenhöhe im Modell, Lichtrichtung) für einen Schlagschatten auf dem Boden; None = ohne."""
    buf = render_buffers(prims, cam, bounds, glow)
    op = buf["opaque"]
    H, W = op.shape
    if variant == "A":
        a = S.downsample(buf["img"], SS)
        return (np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), buf

    mat = buf["mat"]
    lit = buf["rgb"]
    fire = (mat == S.FIRE) | (buf["emis"] > 0.5)
    if SHADING == "glatt":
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
    out[inner] = out[inner] * (INNER_DARK if SHADING == "glatt" else 0.5) * warm

    # Umriss: Randpixel der Silhouette
    edge = np.zeros_like(op)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        edge |= op & ~np.roll(np.roll(op, dy, 0), dx, 1)
    edge &= ~fire
    if variant == "B":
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
    if variant == "B":
        group = np.where(edge, -2, group)
    buf["group"] = group
    return rgba, buf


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
