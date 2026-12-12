"""Surface materials for the Grubenkobold / Hauerkobold (texture pass of 25.10.2026, STUDY stage).

Gregor 25.10.2026: give the unit more character with other textures, taken from the original game or
interpreted from it. No original pixels are used (they never enter the repository). Every material reuses a value
set this project already measured on Heroes III originals, scaled to the small kobold:

- boar coat: palette and strand logic of the Keilerkater mount (keilerritter_model.boar_coat, measured on the
  Heroes III boar): warm brown coat, lighter strand tips on back and shoulders, darker belly and legs;
  strands run downwards on the upright body and are about one sprite pixel wide
- linen: Gundolf's measured Monk-cowl grain (gundolf_texture.json) for the coarse breeches, with a knee patch
- iron: npsdf STEEL (measured on the Crusader) - here only the colour is painted: scratches, dents, rust specks
- leather, felt, wood, snout skin: painted wrinkles, seams, wear, grain and creases in the same manner
- Siegerland iron ore dust (reddish brown) rising from the feet, on the knees and hands: the miner's mark

Colour functions take (local points, model points) like every npsdf colour; relief functions take local points.
"""
import json
import os

import numpy as np

import npsdf as S
from npsdf import rgb

# --- boar coat (values of keilerritter_model, measured on the Heroes III boar) --------------------------------------
BOAR_BASE = rgb("#5c3519")
BOAR_TOP = rgb("#94592a")
BOAR_LOW = rgb("#3a2210")
BOAR_LEG = rgb("#462a15")
ORE = rgb("#7c4630")          # Siegerland iron ore (Siderit / Brauneisenstein): reddish brown dust
SOOT = rgb("#1c1612")

_TEX = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "gundolf_texture.json")))
LINEN_GRAIN = float(_TEX["grain_std"])


def _n(P, sc, off=0.0):
    return S.noise3(P * np.asarray(sc, float) + off) - 0.5


def ore_dust(P, top=8.0, amount=0.55):
    """0..1 dust weight: rising from the soles, blotchy, fixed to the model surface."""
    rise = np.clip((top - P[:, 1]) / top, 0, 1) ** 1.3
    blot = np.clip((S.noise3(P * 0.55 + 4.0) - 0.35) * 2.2, 0, 1)
    return np.clip(rise * (0.45 + 0.55 * blot), 0, 1) * amount


def boar_coat(hip_y):
    """Kobold coat after the measured boar: strands downwards, light tips on shoulders and back, dark legs."""
    def f(ql, P):
        y = P[:, 1]
        leg = np.clip((hip_y - 1.0 - y) / 4.0, 0, 1)
        st = _n(P, (2.4, 0.42, 2.4)) + 0.55 * _n(P, (5.0, 0.9, 5.0), 9.0)
        u = np.clip((y - hip_y) / 20.0, 0, 1) * 0.55 + np.clip(-P[:, 0] / 7.0, 0, 1) * 0.45   # shoulders and back
        col = BOAR_LOW[None, :] * (1 - u)[:, None] + BOAR_BASE[None, :] * u[:, None]
        col = col * (1 - leg)[:, None] + BOAR_LEG[None, :] * leg[:, None]
        lite = np.clip(st * 2.6, 0, 1) * (0.35 + 0.65 * u)
        dark = np.clip(-st * 2.6, 0, 1)
        col = col + lite[:, None] * (BOAR_TOP - BOAR_BASE)[None, :] * 0.9
        col = col * (1 - 0.38 * dark)[:, None]
        d = ore_dust(P, top=hip_y * 0.75)[:, None]
        return np.clip(col * (1 - d) + ORE[None, :] * 0.8 * d, 0, 1)
    return f


def boar_relief(q):
    """Strand relief in the primitive's frame (as keilerritter_model.boar_bristle, finer for the small figure)."""
    return 0.26 * _n(q, (0.9, 0.3, 0.9)) + 0.14 * _n(q, (3.0, 0.8, 3.0), 7.0)


def face_coat(hip_y):
    """Head: the coat, a little darker round the eyes and lighter on the brow and cheeks (boar face mask)."""
    base = boar_coat(hip_y)

    def f(ql, P):
        c = base(ql, P)
        mask = np.clip(1.0 - np.hypot(ql[:, 0] - 4.5, ql[:, 1] - 0.5) / 4.0, 0, 1)
        return np.clip(c * (1 - 0.35 * mask)[:, None], 0, 1)
    return f


def bristle(dark=BOAR_LOW * 0.55, tip=BOAR_TOP * 0.9, length=4.0):
    """Bristle spikes: almost black roots, light-brown split tips (wild-boar guard hairs)."""
    def f(ql, P):
        t = np.clip(ql[:, 1] / length, 0, 1) ** 1.6
        c = dark[None, :] * (1 - t)[:, None] + tip[None, :] * t[:, None]
        return np.clip(c * (1 + 0.25 * _n(P, (3.0, 3.0, 3.0))[:, None]), 0, 1)
    return f


def snout(base):
    """Snout: mottled pink-grey skin with creases across it and darker, dirty tip."""
    def f(ql, P):
        y = ql[:, 1]
        crease = np.clip(np.sin(y * 2.4 + _n(P, (1.5, 1.5, 1.5)) * 2.0) - 0.6, 0, 1) * 2.0
        mott = _n(P, (1.1, 1.1, 1.1), 3.0)
        c = base[None, :] * (1 + 0.28 * mott)[:, None] * (1 - 0.32 * crease)[:, None]
        tip = np.clip((y - 3.5) / 3.0, 0, 1)[:, None]
        return np.clip(c * (1 - 0.35 * tip) + SOOT[None, :] * 0.35 * tip, 0, 1)
    return f


def leather(base, wear=0.25, seam_axis=None, dust_top=6.0):
    """Worn ox leather: fine dark wrinkle lines, lighter rubbed patches, darker edges, ore dust from below.
    seam_axis=(axis, value): a stitched seam where the local coordinate `axis` equals `value`."""
    def f(ql, P):
        r = np.abs(_n(P, (0.9, 1.8, 0.9), 2.0))
        wr = np.clip((0.06 - r) / 0.06, 0, 1)                   # thin ridges -> crease lines
        rub = np.clip((_n(P, (0.45, 0.45, 0.45), 6.0) + 0.1) * 3.0, 0, 1) * wear
        c = base[None, :] * (1 - 0.42 * wr)[:, None] * (1 + 0.45 * rub)[:, None]
        c = c * (1 + 0.18 * _n(P, (3.4, 3.4, 3.4), 1.0))[:, None]
        if seam_axis is not None:
            ax, v = seam_axis
            d = np.abs(ql[:, ax] - v)
            groove = np.clip(1 - d / 0.45, 0, 1)
            stitch = (np.sin(ql[:, 1 if ax != 1 else 0] * 4.2) > 0.3) & (d < 0.7)
            c = c * (1 - 0.45 * groove)[:, None]
            c[stitch & (groove < 0.6)] *= 1.35
        dd = ore_dust(P, top=dust_top, amount=0.5)[:, None]
        return np.clip(c * (1 - dd) + ORE[None, :] * 0.75 * dd, 0, 1)
    return f


def leather_relief(q):
    return 0.18 * np.abs(_n(q, (0.9, 1.8, 0.9), 2.0)) - 0.05


def linen(base, knee=None):
    """Coarse linen breeches: the Monk cowl's measured grain, a sewn-on knee patch, ore dirt on knees and hem."""
    def f(ql, P):
        g = (S.noise3(P * 3.1) + S.noise3(P * 4.7 + 13.0) - 1.0) / 0.262 * LINEN_GRAIN
        c = base[None, :] * (1 + 2.2 * g)[:, None]
        # vertical weave streaks
        c = c * (1 + 0.10 * np.sin(P[:, 0] * 5.0 + P[:, 2] * 5.0 + 2.0 * _n(P, (0.6, 0.6, 0.6))))[:, None]
        if knee is not None:
            kd = np.linalg.norm((P - knee) / np.array([2.2, 2.0, 2.6]), axis=1)
            patch = kd < 1.0
            rim = (kd >= 0.86) & (kd < 1.0)
            c[patch] = c[patch] * 0.78 + rgb("#6c5a42")[None, :] * 0.22
            c[rim] = c[rim] * 0.6
        dd = ore_dust(P, top=6.0, amount=0.4)[:, None]
        return np.clip(c * (1 - dd) + ORE[None, :] * 0.8 * dd, 0, 1)
    return f


def folds(amp=0.35):
    """Soft vertical folds of loose cloth (local frame)."""
    def disp(q):
        th = np.arctan2(q[:, 2], q[:, 0])
        return amp * (np.sin(5 * th + 0.7) * 0.7 + 0.3 * np.sin(9 * th)) + 0.12 * _n(q, (0.8, 0.8, 0.8))
    return disp


def felt_hat(base):
    """Hardened leather/felt miner's hat: rubbed crown, stitched band, soot above the candle (front)."""
    def f(ql, P):
        y = ql[:, 1]
        c = base[None, :] * (1 + 0.22 * _n(P, (1.4, 1.4, 1.4)))[:, None]
        crown = np.clip(y / 4.0, 0, 1)
        c = c * (1 + 0.35 * crown * np.clip(_n(P, (0.7, 0.7, 0.7), 5.0) + 0.3, 0, 1))[:, None]
        band = np.abs(y - 0.6) < 0.45
        c[band] = c[band] * 0.62
        st = band & (np.sin(np.arctan2(ql[:, 2], ql[:, 0]) * 26.0) > 0.4)
        c[st] = c[st] * 1.6
        soot = np.clip(1 - np.hypot(ql[:, 0] - 5.0, (y - 1.5) * 0.8) / 3.2, 0, 1)
        return np.clip(c * (1 - 0.6 * soot)[:, None] + SOOT[None, :] * 0.6 * soot[:, None], 0, 1)
    return f


def iron(base, rust=0.35, scratch=0.5):
    """Forged iron: long bright scratches, darker dents and hammer marks, orange-brown rust specks."""
    def f(ql, P):
        sc = np.abs(_n(P, (0.35, 2.8, 2.8), 3.0))
        line = np.clip((0.035 - sc) / 0.035, 0, 1) * scratch
        dent = np.clip((_n(P, (0.9, 0.9, 0.9), 8.0) - 0.15) * 4.0, 0, 1)
        sp = np.clip((S.noise3(P * 1.9 + 21.0) - 0.68) * 5.0, 0, 1) * rust
        c = base[None, :] * (1 + 0.55 * line)[:, None] * (1 - 0.3 * dent)[:, None]
        rc = rgb("#6a3a1e")
        return np.clip(c * (1 - sp)[:, None] + rc[None, :] * sp[:, None], 0, 1)
    return f


def hammered(q):
    """Hammer-mark relief for forged iron."""
    return 0.10 * _n(q, (1.2, 1.2, 1.2), 4.0)


def wood(base):
    """Ash haft: grain along the haft, darker polished grip zone and dark knots."""
    def f(ql, P):
        y = ql[:, 1]
        g = np.sin(ql[:, 0] * 6.0 + ql[:, 2] * 3.0 + _n(ql, (0.4, 0.08, 0.4)) * 9.0)
        c = base[None, :] * (1 + 0.2 * g)[:, None]
        knot = np.clip(1 - np.hypot((y - 17.0) / 0.9, ql[:, 2] - 0.5) / 1.0, 0, 1)
        c = c * (1 - 0.55 * knot)[:, None]
        grip = np.clip(1 - np.abs(y - 9.0) / 7.0, 0, 1)                  # hands darken the middle
        return np.clip(c * (1 - 0.22 * grip)[:, None], 0, 1)
    return f


def gold(base):
    """Cast gold fittings: slight unevenness and dark recesses."""
    def f(ql, P):
        return np.clip(base[None, :] * (1 + 0.25 * _n(P, (2.0, 2.0, 2.0), 1.0))[:, None], 0, 1)
    return f


def skin(base):
    """Hands: grimy skin with ore dust in the creases."""
    def f(ql, P):
        c = base[None, :] * (1 + 0.25 * _n(P, (2.2, 2.2, 2.2)))[:, None]
        d = np.clip((_n(P, (1.0, 1.0, 1.0), 5.0) + 0.15) * 2.0, 0, 1)[:, None] * 0.55
        return np.clip(c * (1 - d) + ORE[None, :] * 0.7 * d, 0, 1)
    return f


def pixel_grain(arr, P, M, strength=0.035):
    """Fine grain fixed to the model surface after down-sampling (as Gundolf: neighbouring pixels vary
    independently, measured on the originals); fire stays clean."""
    out = arr.copy()
    vis = arr[..., 3] > 0
    g = (S.noise3(P[vis] * 3.1) + S.noise3(P[vis] * 4.7 + 13.0) - 1.0) / 0.262 * strength
    w = np.where(M[vis] == S.FIRE, 0.0, 1.0)
    L = np.maximum(out[..., :3][vis] @ np.array([0.299, 0.587, 0.114]), 0.03)
    out[..., :3][vis] = np.clip(out[..., :3][vis] * (1 + (g * w / L) * 0.5)[:, None], 0, 1)
    return out


def _fold_field(q):
    """Pull folds of the shirt in its local frame: diagonal creases from the shoulders towards the belt plus soft
    vertical folds above the belt where the shirt is tucked in (-1 valley .. 1 ridge)."""
    diag = np.sin(q[:, 1] * 0.9 + np.abs(q[:, 2]) * 1.5 + 0.4 * _n(q, (0.6, 0.6, 0.6)))
    th = np.arctan2(q[:, 2], q[:, 0])
    low = np.clip((-q[:, 1] - 2.0) / 5.0, 0, 1)
    vert = np.sin(th * 9.0 + 0.6)
    return diag * (1 - low) + vert * low


def shirt_folds(q):
    return 0.32 * _fold_field(q)


def shirt(base):
    """White linen shirt (25.10.2026): the linen grain, soft grey shadows in the folds, sweat-grey under the arms
    and Siegerland ore dust on the lower front - worn in the mine, so never clean white."""
    lin = linen(base)

    def f(ql, P):
        c = lin(ql, P)
        # clearer definition (25.10.2026): painted shadow in the fold valleys, light on the ridges, a seam over the
        # shoulder and a darker placket strip down the front
        ff = _fold_field(ql)
        c = c * (1 + 0.10 * np.clip(ff, 0, 1) - 0.30 * np.clip(-ff, 0, 1) ** 1.5)[:, None]
        seam_d = np.abs(ql[:, 0] + 0.5) * (ql[:, 1] > 2.0)
        c[(seam_d < 0.35) & (ql[:, 1] > 2.0)] *= 0.72
        plk = (np.abs(ql[:, 2]) < 0.7) & (ql[:, 0] > 2.0)
        c[plk] *= 0.86
        grime = np.clip((_n(P, (0.5, 0.5, 0.5), 12.0) + 0.05) * 2.4, 0, 1) * 0.06
        c = c * (1 - grime)[:, None] + rgb("#8a8070")[None, :] * grime[:, None]
        dd = np.clip((_n(P, (0.8, 0.8, 0.8), 17.0) + 0.1) * 2.0, 0, 1)[:, None] * 0.08
        return np.clip(c * (1 - dd) + ORE[None, :] * dd, 0, 1)
    return f
