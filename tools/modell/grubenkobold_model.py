"""Grubenkobold (tier 1 base, `erzknecht`) - redesign of 25.10.2026, STUDY stage.

Gregor's decision (25.10.2026): the kobolds are rebuilt from scratch as small humanoid kobolds with piglet
("Frischling") features - snout and bristles; the upgrade (Hauerkobold) differs mainly by a bigger pickaxe with gold
fittings. Stats, ability and names stay. Both keep miner's helmet with candle and pickaxe (ART_DIRECTION 6.5).

Three silhouette studies (not yet approved):
  A "Frischling"   - round, stocky little kobold, striped piglet coat, floppy ears, big round snout
  B "Borstling"    - wiry and quick, long thin limbs, pointed kobold ears, long snout, bristle crest
  C "Hauerling"    - hunched and heavy-headed, short tusks, dark bristly mane, broad shoulders, short legs

Built for tools/npsdf.py (numpy SDF renderer, no Blender). Units: 1 = one sprite pixel at zoom 1, x forward,
y up, z towards the viewer (the creature's right side).
"""
import math

import numpy as np

import npsdf as S
import grubenkobold_tex as T
from npsdf import (rgb, norm, rot_z, rot_x, rot_y, ellipsoid, capsule, cone, torus,
                   CLOTH, SKIN, WOOD, LEATHER, HAIR, FIRE, STEEL, GOLD, FUR, BONE, GEM)

D = math.radians


def ik2(a, target, l1, l2, pole):
    """Two-bone IK: returns elbow position and the (clamped) target for shoulder a."""
    a = np.asarray(a, float)
    t = np.asarray(target, float)
    d = t - a
    dist = np.linalg.norm(d)
    dist_c = min(max(dist, 1e-3), l1 + l2 - 1e-3)
    dn = d / max(dist, 1e-6)
    t = a + dn * dist_c
    x = (l1 * l1 - l2 * l2 + dist_c * dist_c) / (2 * dist_c)
    h = math.sqrt(max(l1 * l1 - x * x, 0.0))
    p = np.asarray(pole, float) - dn * np.dot(pole, dn)
    p = norm(p)
    return a + dn * x + p * h, t


# --- shared materials ------------------------------------------------------------------------------------------
HELM = rgb("#3c3834")          # hardened leather miner's hat (base); the upgrade gets iron
CANDLE = rgb("#d8ccaa")
FIRE_CORE = rgb("#fff2b0")
FIRE_EDGE = rgb("#ff8a24")
HAFT = rgb("#5a3a22")
PICK = rgb("#8c8e92")
LEATHER_C = rgb("#8a5530")      # reddish ox leather: sets the jerkin off the dark boar coat
APRON = rgb("#4a3020")
BELT = rgb("#2e2018")
BUCKLE = rgb("#a88a4a")
GOLD_C = rgb("#c8a040")
# Goldhauer gems (Gregor 26.10.2026): ruby, emerald, sapphire - deep base colour, the GEM material adds the sparkle
RUBY = rgb("#b01428")
EMERALD = rgb("#12925a")
SAPPHIRE = rgb("#1f44c8")


def gem(c, size, col, prims, B=None):
    """A cut gem in a gold bezel: faceted-looking cabochon (darker rim, bright table) set in a thin gold ring."""
    def faceted(ql, P):
        r = np.linalg.norm(ql / np.array([size, size * 0.8, size]), axis=1)
        a = np.arctan2(ql[:, 2], ql[:, 0])
        fac = 0.82 + 0.18 * np.sign(np.sin(a * 4.0))                  # alternating facet brightness
        t = np.clip(r, 0, 1)[:, None]
        return np.clip(col[None, :] * (1.35 - 0.75 * t) * fac[:, None], 0, 1)
    prims.append(torus(c, size * 1.05, size * 0.32, GOLD_C, GOLD, k=0.15, B=B))
    prims.append(ellipsoid(c, (size, size * 0.8, size), faceted, GEM, k=0.15, B=B))
CLOTH_C = rgb("#7a7264")       # coarse undyed linen (breeches)
SHIRT = rgb("#d6cfbf")         # white linen shirt (Gregor 25.10.2026), off-white so it never burns out at game size
HORN = rgb("#4a3a2a")          # horn buttons
BRACES = rgb("#7a2420")        # red suspenders
BRASS = rgb("#b08a3c")
EYE_C = rgb("#1a0f08")
EYE_HI = rgb("#f2e8d0")
IRIS = rgb("#d6a226")          # yellow eyes (ART_DIRECTION 6.5)
NOSE_C = rgb("#5a3434")
NOSTRIL = rgb("#1a0a0a")
TUSK = rgb("#e0d4b4")

VIEW = norm(S.Camera().Y.T @ -S.Camera().f)

# --- variants (silhouette studies 25.10.2026) -------------------------------------------------------------------
VARIANTS = {
    "A": dict(name="Frischling",
              fur=rgb("#8a5a34"), fur_dk=rgb("#4e301c"), stripe=rgb("#c8a066"), skin=rgb("#c08a72"),
              stripes=True, crest=0, tusks=0.0, ears="flop",
              hip_y=13.5, leg=(7.6, 7.2), shoulder=7.6, chest=(7.6, 7.8, 7.4), belly=(8.6, 8.0, 8.4),
              head=(7.6, 7.0, 7.0), head_off=(4.0, 9.0), snout=(6.0, 3.6, 3.4), arm=(7.0, 7.0), limb_r=2.3,
              hand=2.4, lean=6.0, hunch=6.0, tail=True, jerkin=False),
    "B": dict(name="Borstling",
              fur=rgb("#6a5a48"), fur_dk=rgb("#3a3028"), stripe=rgb("#8a7860"), skin=rgb("#a88470"),
              stripes=False, crest=9, tusks=0.0, ears="point",
              hip_y=16.5, leg=(9.0, 8.8), shoulder=6.4, chest=(6.4, 7.6, 6.0), belly=(6.4, 6.4, 6.0),
              head=(6.6, 6.2, 6.0), head_off=(4.6, 9.2), snout=(8.0, 2.8, 2.6), arm=(8.4, 8.2), limb_r=1.7,
              hand=2.3, lean=10.0, hunch=8.0, tail=True, jerkin=False),
    "C": dict(name="Hauerling",
              fur=rgb("#54402e"), fur_dk=rgb("#241a14"), stripe=rgb("#6a5440"), skin=rgb("#b08070"),
              stripes=False, crest=9, tusks=3.6, ears="small",
              hip_y=12.0, leg=(6.8, 6.6), shoulder=8.8, chest=(8.6, 8.6, 8.8), belly=(8.0, 7.2, 8.0),
              head=(8.2, 7.4, 7.6), head_off=(6.6, 7.4), snout=(6.4, 4.2, 4.0), arm=(7.4, 7.2), limb_r=2.6,
              hand=3.0, lean=16.0, hunch=16.0, tail=True, jerkin=True, cheeks=True),
}
# C2 "quirlig" (25.10.2026, Gregor: size like the Inferno Imp, small and lively): head, tusks, mane and gear of C on a
# lighter, springier body - upright, big head, slimmer limbs, standing on the balls of the feet
VARIANTS["C2"] = dict(VARIANTS["C"], name="Hauerling quirlig", hip_y=14.0, leg=(8.0, 8.0), shoulder=7.0,
                      chest=(7.0, 7.6, 7.0), belly=(6.6, 6.2, 6.4), head=(7.9, 7.1, 7.3), head_off=(5.4, 8.4),
                      arm=(8.4, 8.2), limb_r=2.0, hand=2.6, lean=12.0, hunch=4.0)   # longer, gangly arms (25.10.2026)
# C2H2 (FreusburgHomm2, 13.12.2026, Stilleitfaden Heroes 2: "Lesbarkeit vor Realismus", "comic-hafte Proportionen"):
# C2 with slightly enlarged recognition marks - head and snout, tusks, hands, shoulders, pick head. Poses unchanged.
VARIANTS["C2H2"] = dict(VARIANTS["C2"], name="Hauerling quirlig (Heroes 2)", head=(8.3, 7.5, 7.7), snout=(6.9, 4.5, 4.3),
                        tusks=4.6, hand=3.1, shoulder=7.5, chest=(7.4, 7.8, 7.3), pick_scale=1.12)

REST = dict(x=0.0, y=0.0, f_near=(4.5, 0.0), f_far=(-2.5, 0.0), haft_base=(1.0, 31.0, 9.0),
            haft_dir=(0.52, -0.86, 0.0), grip_a=0.10, grip_b=0.30, head_tilt=0.0, candle=1.0, upgrade=False, evo=None,
            lean_add=0.0, hunch_add=0.0, pick_lead=None, far_z=-0.2, twist=0.0,
            arc=None, reach=0.8, cock=0.0, plane_z=4.0, strike_dir=-1.0,
            hand=None, phi=0.0, auto_pole=False)


class Grubenkobold:
    cid = "erzknecht"
    HAFT_LEN = 30.0

    def __init__(self, variant="A", textured=True):
        self.v = VARIANTS[variant]
        self.variant = variant
        self.textured = textured           # texture pass 25.10.2026 (grubenkobold_tex); False = flat study colours

    # ------------------------------------------------------------------ colours
    def fur_col(self):
        v = self.v

        def f(ql, Pw):
            c = np.broadcast_to(v["fur"], (len(ql), 3)).copy()
            # darker back, lighter belly (seen from the front-right camera)
            back = np.clip(-Pw[:, 0] / 8.0, 0, 1)[:, None]
            c = c * (1 - 0.35 * back) + v["fur_dk"][None, :] * 0.35 * back
            if v["stripes"]:
                # piglet stripes: light bands running down the back and the flanks (body coordinates, no swimming)
                ang = np.arctan2(Pw[:, 2], -Pw[:, 0])
                s = np.clip((np.sin(ang * 7.0) - 0.25) * 2.0, 0, 1) * np.clip((Pw[:, 1] - 8.0) / 5.0, 0, 1)
                s = s * np.clip(1.7 - np.abs(ang) / 2.0, 0, 1)
                c = c * (1 - 0.9 * s[:, None]) + v["stripe"][None, :] * 0.9 * s[:, None]
            g = S.noise3(Pw * 1.7) - 0.5
            return np.clip(c * (1 + 0.22 * g[:, None]), 0, 1)
        return f

    # ------------------------------------------------------------------ arm collision (26.10.2026)
    def _penetration(self, sh, el, w, lr):
        """How deep the upper arm and forearm reach into torso, neck and head (sum over sample points, model px).
        The first third of the upper arm is left out: it grows out of the shoulder."""
        pts, rad = [], []
        for t in np.linspace(0.35, 1.0, 5):
            pts.append(sh + (el - sh) * t); rad.append(lr * 1.1)
        for t in np.linspace(0.0, 1.0, 6):
            pts.append(el + (w - el) * t); rad.append(lr * 0.9)
        dd = S.scene_sdf(self.collide, np.array(pts))
        return float(np.sum(np.clip(np.array(rad) - dd, 0, None)))

    def _free_pole(self, sh, g, a1, a2, pole0, lr):
        """Elbow direction that keeps the arm out of the body: try directions round the shoulder-hand axis and keep
        the one with the least penetration, preferring the natural pole when several are free."""
        p0 = norm(np.asarray(pole0, float))
        best, bestv = p0, None
        for i in range(48):
            a = 2 * math.pi * i / 48
            for el_ in (-0.5, 0.0, 0.5):
                c = np.array([math.cos(a) * math.cos(el_), math.sin(el_), math.sin(a) * math.cos(el_)])
                el, w = ik2(sh, g, a1, a2, c)
                pen = self._penetration(sh, el, w, lr)
                low = max(0.0, (2.0 - el[1]))                       # elbows stay above the ground
                v = pen * 10.0 + low + 0.6 * (1.0 - float(np.dot(c, p0)))
                if bestv is None or v < bestv:
                    best, bestv = c, v
        return best

    # ------------------------------------------------------------------ build
    def build(self, pose):
        v = self.v
        q = dict(REST)
        q.update(pose)
        prims = []
        fur = self.fur_col()
        lr = v["limb_r"]
        tx = self.textured
        fdisp = T.boar_relief if tx else None
        if tx:
            fur = T.boar_coat(v["hip_y"])
        leath = T.leather(LEATHER_C, seam_axis=(2, 0.0)) if tx else LEATHER_C
        leath_b = T.leather(LEATHER_C * 0.8, wear=0.4) if tx else LEATHER_C * 0.8
        apron = T.leather(APRON, wear=0.45, dust_top=10.0) if tx else APRON
        haft_c = T.wood(HAFT) if tx else HAFT
        pick_c = T.iron(PICK) if tx else PICK
        gold_c = T.gold(GOLD_C) if tx else GOLD_C
        hand_c = T.skin(v["skin"] * 0.92) if tx else v["skin"] * 0.92
        snout_c = T.snout(v["skin"]) if tx else v["skin"]
        head_c = T.face_coat(v["hip_y"]) if tx else fur
        bris = T.bristle() if tx else v["fur_dk"] * 0.85

        # --- skeleton -------------------------------------------------------------------------------------
        P = np.array([q["x"], v["hip_y"] + q["y"], 0.0])            # pelvis
        # `twist` turns the upper body about the vertical (negative: chest towards the viewer), so the far arm shows
        # (Gregor 25.10.2026) and the sideways swing can wind up and follow through; the pelvis takes a third of it
        Rl = rot_y(D(q["twist"] / 3.0)) @ rot_z(-D(v["lean"] + q["lean_add"]))
        Ru = rot_y(D(q["twist"])) @ rot_z(-D(v["lean"] + v["hunch"] + q["lean_add"] + q["hunch_add"]))
        belly_c = P + Rl @ np.array([0.0, 3.5, 0.0])
        chest_c = P + Rl @ np.array([0.0, 8.0, 0.0]) + Ru @ np.array([0.0, 4.0, 0.0])
        neck = chest_c + Ru @ np.array([0.8, v["chest"][1] * 0.75, 0.0])
        Rh = rot_z(-D(q["head_tilt"]))
        H = neck + np.array([v["head_off"][0] * 0.35, v["head_off"][1] * 0.55, 0.0])
        shoulder = v["shoulder"]
        Sr = chest_c + Ru @ np.array([0.0, v["chest"][1] * 0.45, shoulder])
        Sl = chest_c + Ru @ np.array([0.0, v["chest"][1] * 0.45, -shoulder])
        self.head = H.copy()

        # --- legs and feet --------------------------------------------------------------------------------
        l1, l2 = v["leg"]
        for key, zs in (("f_near", 3.6), ("f_far", -3.6)):
            fx, fy = q[key]
            hip = P + Rl @ np.array([0.0, -1.5, zs])
            ank = np.array([fx, 2.4 + fy, zs])
            knee, ank = ik2(hip, ank, l1, l2, (1.0, 0.2, 0.0))
            prims.append(capsule(hip, knee, lr * 1.45, lr * 1.15, fur, FUR, k=1.8, disp=fdisp))        # thigh
            prims.append(capsule(knee, ank, lr * 1.05, lr * 0.8, fur, FUR, k=1.2, disp=fdisp))         # shin
            # cloth breeches over the thigh, cut off below the knee
            kb = knee + (ank - knee) * 0.25
            prims.append(capsule(hip, kb, lr * 1.65, lr * 1.25, T.linen(CLOTH_C, knee if zs > 0 else None) if tx else CLOTH_C,
                                 CLOTH, k=1.2, disp=T.folds(0.3) if tx else None))
            # little cloven foot in a leather wrap
            toe = ank + np.array([3.6, -1.2, 0.0])
            prims.append(ellipsoid((ank + toe) / 2 + np.array([0, -0.2, 0]), (3.6, 1.8, 2.3), leath_b, LEATHER,
                                   k=0.8))
            prims.append(capsule(toe + np.array([0.6, -0.4, 0.7]), toe + np.array([1.4, -0.8, 0.7]), 0.8, 0.6,
                                 v["fur_dk"] * 0.6, BONE, k=0.3))
            prims.append(capsule(toe + np.array([0.6, -0.4, -0.7]), toe + np.array([1.4, -0.8, -0.7]), 0.8, 0.6,
                                 v["fur_dk"] * 0.6, BONE, k=0.3))
            # detail pass 26.10.2026: thin leather laces wound round the foot wrap and the ankle
            fc_ = (ank + toe) / 2 + np.array([0, -0.2, 0])
            for xo in (-1.6, 0.0, 1.6):
                prims.append(torus(fc_ + np.array([xo, 0.2, 0.0]), 2.2, 0.28, BELT, LEATHER, k=0.15,
                                   B=rot_z(D(90)) @ rot_x(D(90)) @ np.diag([1.0, 1.0, 0.9])))
            prims.append(torus(ank + np.array([0.0, 1.2, 0.0]), lr * 0.95, 0.3, BELT, LEATHER, k=0.15))

        # --- torso ----------------------------------------------------------------------------------------
        prims.append(ellipsoid(belly_c, v["belly"], fur, FUR, k=2.5, B=Rl, disp=fdisp))
        prims.append(ellipsoid(chest_c, v["chest"], fur, FUR, k=2.5, B=Ru, disp=fdisp))
        prims.append(capsule(chest_c, neck + Ru @ np.array([0.8, 0, 0]), v["chest"][0] * 0.7, 3.4, fur, FUR, k=2.0))
        # collision body for the arms (attack redesign 26.10.2026): torso and neck as plain shapes, the head follows
        self.collide = [ellipsoid(belly_c, v["belly"], fur, FUR, k=2.5, B=Rl),
                        ellipsoid(chest_c, v["chest"], fur, FUR, k=2.5, B=Ru),
                        capsule(chest_c, neck + Ru @ np.array([0.8, 0, 0]), v["chest"][0] * 0.7, 3.4, fur, FUR, k=2.0)]
        # white linen shirt over the chest (open shell; Gregor 25.10.2026), with a belt and buckle
        if v["jerkin"]:
          prims.append(ellipsoid(chest_c + Ru @ np.array([0.3, -0.5, 0.0]),
                               (v["chest"][0] + 0.7, v["chest"][1] * 0.85, v["chest"][2] + 0.7),
                               T.shirt(SHIRT) if tx else SHIRT, CLOTH, k=1.0, B=Ru, shell=0.5,
                               disp=T.shirt_folds if tx else None,
                               clip=lambda ql: np.maximum(ql[:, 1] - v["chest"][1] * 0.55, -ql[:, 1] - 8.5)))   # shirt reaches the belt
        if v["jerkin"]:
            # open collar round the neck and a button placket down the front: crisp edges that define the shirt
            nb = chest_c + Ru @ np.array([0.3, v["chest"][1] * 0.62, 0.0])
            prims.append(torus(nb, 3.6, 0.65, T.shirt(SHIRT) if tx else SHIRT, CLOTH, k=0.5, B=Ru @ rot_z(D(8)),
                               arc=(-2.3, 2.3)))
            for zz in (1.0, -1.0):                                         # collar points lying on the chest
                cp = nb + Ru @ np.array([2.8, -0.6, zz * 1.4])
                prims.append(capsule(cp, cp + Ru @ np.array([0.9, -2.0, zz * 0.9]), 0.75, 0.25,
                                     T.shirt(SHIRT) if tx else SHIRT, CLOTH, k=0.3))
            # suspenders: red braces (one of the faction's sparse red accents) from the waistband in front, over the
            # shoulders and down the back, with brass clips on the trousers
            BR = T.leather(BRACES, wear=0.15) if tx else BRACES
            ch = np.array(v["chest"], float) + 1.35
            def on_chest(dv):
                dv = norm(np.asarray(dv, float))
                return chest_c + Ru @ (dv * ch)
            for zz in (1.0, -1.0):
                path = [P + Rl @ np.array([v["belly"][0] * 0.98, 2.4, zz * 2.6]),
                        on_chest((0.85, -0.45, zz * 0.42)), on_chest((0.62, 0.42, zz * 0.62)),
                        on_chest((0.05, 0.80, zz * 0.62)), on_chest((-0.62, 0.42, zz * 0.52)),
                        on_chest((-0.86, -0.42, zz * 0.32)), P + Rl @ np.array([-v["belly"][0] * 0.98, 2.4, zz * 2.2])]
                for a_, b_ in zip(path[:-1], path[1:]):
                    prims.append(capsule(a_, b_, 0.78, 0.78, BR, LEATHER, k=0.35))
                for end in (path[0], path[-1]):
                    clip_c = GOLD_C if q["evo"] == "C" else BRASS
                    prims.append(ellipsoid(end + np.array([0.0, 0.7, 0.0]), (0.55, 0.85, 0.75),
                                           T.gold(clip_c) if tx else clip_c, GOLD, k=0.15))
                    if q["evo"] == "C":
                        out_ = norm(end - P) if np.linalg.norm(end - P) > 1e-6 else np.array([1.0, 0, 0])
                        gem(end + np.array([0.0, 0.8, 0.0]) + out_ * 0.6, 0.5, EMERALD, prims, B=S.basis_y_to(out_))
            # breast pocket with flap on the near side of the shirt (detail pass 26.10.2026)
            pk = on_chest((0.62, 0.05, 0.62))
            pn = norm(pk - chest_c)
            Bp = S.basis_y_to(np.array([0.0, 1.0, 0.0]))
            prims.append(ellipsoid(pk, (1.9, 2.0, 1.9), T.shirt(SHIRT * 0.97) if tx else SHIRT, CLOTH, k=0.4,
                                   clip=lambda ql, pn=pn: -(ql @ pn) + 0.2))
            prims.append(ellipsoid(pk + np.array([0, 1.4, 0]) + pn * 0.25, (2.0, 0.7, 2.0), T.shirt(SHIRT * 0.9) if tx
                                   else SHIRT * 0.9, CLOTH, k=0.2))
            if q["evo"] == "C":
                # Goldhauer: heavy gold chain round the neck with a big ruby pendant framed by two sapphires
                nc = chest_c + Ru @ np.array([0.6, v["chest"][1] * 0.62, 0.0])
                prims.append(torus(nc, 4.4, 0.32, GOLD_C, GOLD, k=0.15, B=Ru @ rot_z(D(-28)), arc=(-2.4, 2.4)))
                pend = on_chest((0.95, 0.28, 0.08)) + Ru @ np.array([0.5, 0.0, 0.0])
                gem(pend, 1.35, RUBY, prims, B=S.basis_y_to(Ru @ np.array([1.0, 0.1, 0.0])))
                for zz in (1.0, -1.0):
                    gem(pend + Ru @ np.array([-0.3, 1.0, zz * 2.0]), 0.65, SAPPHIRE, prims,
                        B=S.basis_y_to(Ru @ np.array([1.0, 0.1, zz * 0.3])))
            for i in range(3):
                bp = chest_c + Ru @ np.array([v["chest"][0] + 0.55, v["chest"][1] * (0.25 - 0.3 * i), 0.0])
                prims.append(ellipsoid(bp, (0.45, 0.5, 0.5), HORN, BONE, k=0.15))
        bel = P + Rl @ np.array([0.0, 2.6, 0.0])
        prims.append(torus(bel, v["belly"][0] * 0.96, 1.0, BELT, LEATHER, k=0.6, B=Rl))
        prims.append(ellipsoid(bel + Rl @ np.array([v["belly"][0] * 0.95, 0.0, 1.0]), (0.6, 1.4, 1.6),
                               GOLD_C if q["evo"] == "C" else BUCKLE, GOLD, k=0.3))
        if q["evo"] == "C":
            gem(bel + Rl @ np.array([v["belly"][0] * 0.95 + 0.6, 0.0, 1.0]), 1.0, SAPPHIRE, prims,
                B=Rl @ rot_z(D(-90)))
        # --- belt gear (detail pass 26.10.2026) ---
        Rb = v["belly"][0] * 0.96

        def on_belt(deg, out=0.0, dy=0.0):
            a_ = D(deg)
            return bel + Rl @ np.array([(Rb + out) * math.cos(a_), dy, (Rb + out) * math.sin(a_)])
        # leather pouch with a flap and a brass button on the near hip
        pp = on_belt(62, 1.4, -2.2)
        prims.append(ellipsoid(pp, (2.0, 2.4, 1.3), leath_b, LEATHER, k=0.5, B=Rl @ rot_y(D(-62))))
        prims.append(ellipsoid(pp + Rl @ np.array([0.0, 1.3, 0.0]), (2.15, 1.0, 1.45), leath, LEATHER, k=0.3,
                               B=Rl @ rot_y(D(-62))))
        prims.append(ellipsoid(on_belt(62, 2.9, -2.4), (0.4, 0.4, 0.4), GOLD_C if q["evo"] == "C" else BRASS, GOLD,
                               k=0.1))
        if q["evo"] == "C":
            # the pouch bulges with gems: ruby, emerald and sapphire peek out under the flap
            for j, (col, off) in enumerate(((RUBY, (-0.6, 2.3, 0.4)), (EMERALD, (0.5, 2.5, -0.2)),
                                            (SAPPHIRE, (0.0, 2.2, 0.9)))):
                gem(pp + Rl @ rot_y(D(-62)) @ np.array(off), 0.75, col, prims)
        # "Schlaegel und Eisen": the miner's hammer and pointed chisel crossed behind the far hip
        hx = on_belt(-140, 1.2, -1.0)
        for sgn, is_hammer in ((1.0, True), (-1.0, False)):
            a0 = hx + Rl @ np.array([0.0, 3.0, sgn * 2.4])
            a1 = hx + Rl @ np.array([0.0, -3.4, -sgn * 2.4])
            prims.append(capsule(a0, a1, 0.45, 0.45, haft_c, WOOD, k=0.15))
            if is_hammer:
                prims.append(capsule(a0 + Rl @ np.array([-1.3, 0, 0]), a0 + Rl @ np.array([1.3, 0, 0]), 0.95, 0.95,
                                     pick_c, STEEL, k=0.2))
            else:
                prims.append(capsule(a0 + Rl @ np.array([0, 0.6, 0]), a0 + Rl @ np.array([0, 3.0, -0.6 * sgn]), 0.7,
                                     0.15, pick_c, STEEL, k=0.2))
        if q["evo"] == "C":
            # gem-studded belt: gold settings with rubies, emeralds and sapphires round the front half
            for j, deg in enumerate((-40, -15, 10, 35, 85, 110)):
                gem(on_belt(deg, 1.0), 0.7, (RUBY, EMERALD, SAPPHIRE)[j % 3], prims,
                    B=S.basis_y_to(Rl @ np.array([math.cos(D(deg)), 0.0, math.sin(D(deg))])))
        # front apron hanging from the belt
        prims.append(ellipsoid(bel + Rl @ np.array([v["belly"][0] * 0.55, -3.6, 0.0]), (3.6, 6.0, 5.2), apron,
                               LEATHER, k=0.8, B=Rl, shell=0.45,
                               clip=lambda ql: np.maximum(-ql[:, 0] + 0.5, ql[:, 1] - 3.0)))
        # "Arschleder": the miner's seat leather hanging from the belt at the back (Bergmannstracht)
        prims.append(ellipsoid(bel + Rl @ np.array([-v["belly"][0] * 0.55, -3.8, 0.0]), (3.8, 6.2, 5.6), apron,
                               LEATHER, k=0.8, B=Rl, shell=0.5,
                               clip=lambda ql: np.maximum(ql[:, 0] + 0.5, ql[:, 1] - 3.0)))
        # curly piglet tail
        if v["tail"]:
            tc = P + Rl @ np.array([-v["belly"][0] - 1.4, 0.5, 0.0])
            prims.append(torus(tc, 1.7, 0.6, fur, FUR, k=0.4, B=rot_x(D(90)) @ rot_z(D(20)), arc=(-2.6, 2.4)))

        # --- head -----------------------------------------------------------------------------------------
        hr = v["head"]
        prims.append(ellipsoid(H, hr, head_c, FUR, k=2.0, B=Rh, disp=fdisp))
        self.collide.append(ellipsoid(H + Rh @ np.array([-0.5, 1.5, 0.0]), (hr[0] * 1.05, hr[1] * 1.25, hr[2] * 1.05),
                                      fur, FUR, k=1.0, B=Rh))     # head with helmet
        # brow ridge and cheeks
        prims.append(ellipsoid(H + Rh @ np.array([hr[0] * 0.55, hr[1] * 0.18, 0.0]), (2.6, 1.6, hr[2] * 0.82), fur,
                               FUR, k=1.4))
        sl, sr0, sr1 = v["snout"]
        sn_a = H + Rh @ np.array([hr[0] * 0.55, -hr[1] * 0.25, 0.0])
        sn_b = sn_a + Rh @ np.array([sl, -sl * 0.18, 0.0])
        prims.append(capsule(sn_a, sn_b, sr0, sr1, snout_c, SKIN, k=1.6))
        # flat nose disc (rhinarium) with nostrils
        nd = sn_b + Rh @ np.array([sr1 * 0.55, 0.0, 0.0])
        prims.append(ellipsoid(nd, (0.9, sr1 * 0.95, sr1 * 1.05), NOSE_C, SKIN, k=0.6))
        for zz in (1.0, -1.0):
            prims.append(ellipsoid(nd + np.array([0.8, 0.0, zz * sr1 * 0.42]), (0.7, 0.9, 0.6), NOSTRIL, SKIN,
                                   k=0.2, op="sub"))
        # bristly chin tuft (detail pass 26.10.2026)
        for j, zo in enumerate((-1.0, 0.0, 1.0)):
            cb_ = sn_a + Rh @ np.array([0.6, -sr0 * 0.95, zo * 1.1])
            prims.append(capsule(cb_, cb_ + Rh @ np.array([-0.4, -2.0 + 0.3 * abs(zo), zo * 0.5]), 0.55, 0.15,
                                 T.bristle(length=2.0) if tx else v["fur_dk"], HAIR, k=0.3))
        # mouth line under the snout
        prims.append(capsule(sn_a + np.array([1.0, -sr0 * 0.75, 0]), sn_b + np.array([0.0, -sr1 * 0.8, 0]), 0.45, 0.4,
                             NOSTRIL, SKIN, k=0.3, op="sub"))
        if v["tusks"] > 0:
            for zz in (1.0, -1.0):
                base = sn_a + (sn_b - sn_a) * 0.65 + np.array([0.0, -sr0 * 0.55, zz * sr0 * 0.8])
                tl = 2.1 if q["evo"] == "C" else 1.0
                tip = base + np.array([1.2 * tl, v["tusks"] * tl, zz * 1.0 * tl])
                prims.append(capsule(base, tip, 1.0 * (1.5 if q["evo"] == "C" else 1.0), 0.3, TUSK, BONE, k=0.3))
                if q["evo"] == "C":
                    # Goldhauer: the tusks are capped with gold - the main change of study C
                    cap0 = base + (tip - base) * 0.45
                    prims.append(capsule(cap0, tip + (tip - base) * 0.06, 1.25, 0.5, T.gold(GOLD_C) if tx else GOLD_C,
                                         GOLD, k=0.2))
                    prims.append(torus(cap0, 1.05, 0.28, T.gold(GOLD_C) if tx else GOLD_C, GOLD, k=0.1,
                                       B=S.basis_y_to(tip - base)))
                    # a small ruby set in each gold cap (detail pass 26.10.2026)
                    cg = cap0 + (tip - base) * 0.18 + np.array([0.4, 0.0, zz * 0.8])
                    gem(cg, 0.5, RUBY, prims, B=S.basis_y_to(np.array([0.4, 0.0, zz * 1.0])))
        # eyes: white, dark iris, highlight (must read at game size)
        for zz in (1.0, -1.0):
            # small deep-set boar eyes under a heavy brow (calibration C 25.10.2026): yellow iris, dark pupil,
            # light catch; set forward and below the hat brim so they read from the battle camera
            ec = H + Rh @ np.array([hr[0] * 0.80, -hr[1] * 0.02, zz * hr[2] * 0.50])
            prims.append(ellipsoid(ec, (1.0, 1.15, 1.15), EYE_HI * 0.85, SKIN, k=0.3))
            prims.append(ellipsoid(ec + np.array([0.55, 0.0, zz * 0.25]), (0.6, 0.95, 0.85), IRIS, SKIN, k=0.12))
            prims.append(ellipsoid(ec + np.array([0.95, 0.05, zz * 0.35]), (0.35, 0.6, 0.45), EYE_C, SKIN, k=0.08))
            prims.append(ellipsoid(ec + np.array([0.3, 1.0, zz * 0.1]), (1.6, 0.7, 1.5), v["fur_dk"], FUR, k=0.6))
        if v.get("cheeks"):
            # bristly sideburns sweeping back from the cheeks: the boar's wild face frame
            for zz in (1.0, -1.0):
                for j, (dy, ln) in enumerate(((0.6, 4.2), (-0.8, 4.8), (-2.2, 4.0))):
                    b0 = H + Rh @ np.array([hr[0] * 0.25, dy, zz * hr[2] * 0.88])
                    b1 = b0 + np.array([-ln * 0.8, -ln * 0.35 - 0.4 * j, zz * ln * 0.45])
                    prims.append(capsule(b0, b1, 1.4, 0.25, bris, HAIR, k=0.7))
        # ears
        for zz in (1.0, -1.0):
            root = H + Rh @ np.array([-hr[0] * 0.1, hr[1] * 0.15, zz * hr[2] * 0.85])
            if v["ears"] == "flop":       # big floppy piglet ears hanging forward over the brow
                B = rot_y(D(-zz * 10)) @ rot_z(D(-35)) @ rot_x(D(zz * 70))
                prims.append(ellipsoid(root + np.array([0.8, -0.6, zz * 2.6]), (2.2, 4.4, 0.8), v["skin"] * 0.85, SKIN,
                                       k=0.8, B=B))
            elif v["ears"] == "point":    # long pointed kobold ears, swept back and out
                tip = root + np.array([-6.0, 3.0, zz * 5.0])
                prims.append(capsule(root, tip, 2.0, 0.35, v["skin"] * 0.9, SKIN, k=0.8, scale_z=0.4))
            else:                         # small upright boar ears
                tip = root + np.array([-1.5, 3.6, zz * 1.8])
                prims.append(capsule(root, tip, 1.8, 0.4, v["fur_dk"], FUR, k=0.6))
                # pink inner ear (detail pass 26.10.2026)
                prims.append(capsule(root + (tip - root) * 0.15 + np.array([0.5, 0, zz * 0.4]),
                                     tip - (tip - root) * 0.2 + np.array([0.4, 0, zz * 0.3]), 0.9, 0.2,
                                     v["skin"] * 0.8, SKIN, k=0.3))
                if q["evo"] == "C" and zz > 0:
                    # Goldhauer: gold hoop with an emerald drop in the near ear
                    ring = root + (tip - root) * 0.25 + np.array([0.2, -0.9, zz * 0.9])
                    prims.append(torus(ring, 0.95, 0.24, GOLD_C, GOLD, k=0.1, B=rot_x(D(90))))
                    gem(ring + np.array([0.0, -1.2, 0.0]), 0.55, EMERALD, prims)
        # bristle crest from the crown down the back
        if v["crest"]:
            n = v["crest"]
            for i in range(n):
                t = i / max(n - 1, 1)
                base = (H + Rh @ np.array([-hr[0] * 0.2, hr[1] * 0.55, 0.0])) * (1 - t) + \
                       (chest_c + Ru @ np.array([-v["chest"][0] * 0.85, 0.0, 0.0])) * t
                up = norm(base - (H * (1 - t) + chest_c * t) + np.array([-0.6, 0.6, 0.0]))
                L = 5.0 - 2.0 * t
                prims.append(capsule(base, base + up * L, 1.4, 0.25, T.bristle(length=L) if tx else v["fur_dk"] * 0.8, HAIR,
                                     k=0.6))

        # --- miner's helmet with candle -------------------------------------------------------------------
        self.face = (sn_a.copy(), sn_b.copy())
        self.head_R = Rh.copy()
        h_i0 = len(prims)
        hc = H + Rh @ np.array([-0.9, hr[1] * 0.72, 0.0])
        hs = 0.92 if q["upgrade"] else 0.86
        helm_c, helm_m = (rgb("#55575c"), STEEL) if q["upgrade"] else (HELM, LEATHER)
        if tx:
            helm_c = T.iron(helm_c, rust=0.2) if q["upgrade"] else T.felt_hat(helm_c)
        prims.append(ellipsoid(hc, (hr[0] * 0.92 * hs, hr[1] * 0.95 * hs, hr[2] * 0.95 * hs), helm_c, helm_m, k=0.5,
                               B=Rh, clip=lambda ql: -ql[:, 1] - 0.6))
        prims.append(torus(hc + Rh @ np.array([0.0, -0.4, 0.0]), hr[0] * 0.98 * hs, 0.75, (rgb("#55575c") if q["upgrade"] else HELM) * 0.85, helm_m, k=0.4,
                           B=Rh @ np.diag([1.0, 1.0, hr[2] / hr[0]])))
        # helmet details (Gregor 25.10.2026): an iron band with rivets above the brim, a raised ridge over the crown
        # from front to back and two small curved iron horns at the sides
        ex, ey, ez = hr[0] * 0.92 * hs, hr[1] * 0.95 * hs, hr[2] * 0.95 * hs
        iron_c = T.iron(rgb("#5e6066"), rust=0.3) if tx else rgb("#5e6066")
        goldy = q["evo"] == "C"
        gold_t = T.gold(GOLD_C) if tx else GOLD_C
        prims.append(torus(hc + Rh @ np.array([0.0, 0.55, 0.0]), ex * 0.99, 0.55 if goldy else 0.42,
                           gold_t if goldy else iron_c, GOLD if goldy else STEEL, k=0.25,
                           B=Rh @ np.diag([1.0, 1.0, ez / ex])))
        gem_at = {}
        if goldy:
            # Goldhauer: gold band set with a ruby at the front (beside the candle), an emerald on the near side and
            # a sapphire on the far side; gold rivets between them
            gem_at = {0: RUBY, 1: SAPPHIRE, 2: EMERALD, 3: RUBY, 4: SAPPHIRE, 5: EMERALD, 6: RUBY, 7: SAPPHIRE,
                      8: EMERALD, 9: SAPPHIRE}                     # more gems (Gregor 26.10.2026): every slot
        for i in range(10):
            a_ = 2 * math.pi * (i + 0.5) / 10 if not goldy else 2 * math.pi * i / 10 + D(14)
            rp = hc + Rh @ np.array([math.cos(a_) * ex * 1.03, 0.55, math.sin(a_) * ez * 1.03])
            if i in gem_at:
                nrm = norm(Rh @ np.array([math.cos(a_) / ex, 0.0, math.sin(a_) / ez]))
                gem(rp + nrm * 0.45, 1.35 if i == 0 else 0.9, gem_at[i], prims, B=S.basis_y_to(nrm))
            else:
                prims.append(ellipsoid(rp, (0.38, 0.38, 0.38), GOLD_C if goldy else rgb("#8a8c90"),
                                       GOLD if goldy else STEEL, k=0.1))
        prims.append(torus(hc + Rh @ np.array([0.0, -0.6, 0.0]), 1.0, 0.0, iron_c, STEEL, k=0.0) if False else
                     capsule(hc + Rh @ np.array([ex * 0.82, ey * 0.45, 0.0]), hc + Rh @ np.array([0.0, ey * 1.02, 0.0]),
                             0.5, 0.55, iron_c, STEEL, k=0.3))
        prims.append(capsule(hc + Rh @ np.array([0.0, ey * 1.02, 0.0]), hc + Rh @ np.array([-ex * 0.85, ey * 0.42, 0.0]),
                             0.55, 0.45, iron_c, STEEL, k=0.3))
        hsz = 1.25 if q["upgrade"] else 1.0
        horn_c = (T.gold(GOLD_C) if tx else GOLD_C) if q["evo"] == "A" else iron_c
        horn_m = GOLD if q["evo"] == "A" else STEEL
        for zz in (1.0, -1.0):
            hb_ = hc + Rh @ np.array([-ex * 0.1, ey * 0.62, zz * ez * 0.82])
            h1 = hb_ + Rh @ (np.array([0.1, 1.0, zz * 2.2]) * hsz)
            h2 = h1 + Rh @ (np.array([1.2, 1.6, zz * 0.4]) * hsz)
            prims.append(ellipsoid(hb_, (1.0, 0.7, 1.0), iron_c, STEEL, k=0.3))           # riveted horn socket
            prims.append(capsule(hb_, h1, 0.85 * hsz, 0.55 * hsz, horn_c, horn_m, k=0.3))
            prims.append(capsule(h1, h2, 0.55 * hsz, 0.12, horn_c, horn_m, k=0.2))
            if q["evo"] == "C":                                    # gilded horn tips
                prims.append(capsule(h1 + (h2 - h1) * 0.45, h2 + (h2 - h1) * 0.04, 0.42 * hsz, 0.14, gold_t, GOLD, k=0.15))
        cb = hc + Rh @ np.array([hr[0] * 0.78, hr[1] * 0.38, 0.0])
        prims.append(capsule(cb + np.array([0, -0.6, 0]), cb + np.array([0.0, 0.8, 0.0]), 1.4, 1.4, HELM * 0.7, STEEL,
                             k=0.3))
        ct = cb + np.array([0.3, 3.2, 0.0])
        glow = None
        if q["evo"] == "A":
            # Steiger: a brass miner's lamp ("Froschlampe") hangs from a hook at the front of the helmet - main change
            br = T.gold(BRASS) if tx else BRASS
            hook = cb + Rh @ np.array([1.6, 0.6, 0.0])
            prims.append(capsule(cb, hook, 0.45, 0.4, br, GOLD, k=0.2))
            lc = hook + np.array([1.6, -1.6, 0.0])
            prims.append(capsule(hook, lc + np.array([0, 1.6, 0]), 0.35, 0.35, br, GOLD, k=0.15))
            prims.append(ellipsoid(lc, (2.6, 2.1, 2.3), br, GOLD, k=0.4))                   # the "frog" body
            prims.append(cone(lc + np.array([0, 1.0, 0]), lc + np.array([0, 2.4, 0]), 1.0, 0.4, br, GOLD, k=0.3))
            fc = lc + np.array([2.0, 0.6, 0.0])                                             # spout with flame
            prims.append(capsule(lc + np.array([1.2, 0.2, 0]), fc, 0.6, 0.45, br, GOLD, k=0.2))

            def fire(ql, Pw):
                r = np.linalg.norm(ql / np.array([0.9, 2.0, 0.9]), axis=1)
                t = np.clip(r, 0, 1)[:, None]
                return FIRE_CORE[None, :] * (1 - t) + FIRE_EDGE[None, :] * t
            prims.append(ellipsoid(fc + np.array([0.2, 1.8, 0]), (0.9, 2.0, 0.9), fire, FIRE, k=0.2))
            glow = [(fc + np.array([0.2, 1.8, 0]), 22.0, (0.42, 0.28, 0.10))]
        else:
            prims.append(capsule(cb + np.array([0, 0.6, 0]), ct, 0.95, 0.9, CANDLE, SKIN, k=0.2))
            # wax drips running down the candle and a dark wick (detail pass 26.10.2026)
            for xo, zo, ln in ((0.7, 0.5, 1.6), (-0.4, 0.8, 1.0), (0.2, -0.85, 2.0)):
                prims.append(capsule(ct + np.array([xo, -0.2, zo]), ct + np.array([xo * 1.05, -0.2 - ln, zo * 1.05]),
                                     0.32, 0.38, CANDLE * 1.05, SKIN, k=0.2))
            prims.append(capsule(ct, ct + np.array([0.1, 0.8, 0.0]), 0.15, 0.12, NOSTRIL, SKIN, k=0.05))
        if q["candle"] > 0 and q["evo"] != "A":
            fc = ct + np.array([0.2, 1.6, 0.0])

            def fire(ql, Pw):
                r = np.linalg.norm(ql / np.array([0.8, 1.6, 0.8]), axis=1)
                t = np.clip(r, 0, 1)[:, None]
                return FIRE_CORE[None, :] * (1 - t) + FIRE_EDGE[None, :] * t
            prims.append(ellipsoid(fc, (0.8, 1.7, 0.8), fire, FIRE, k=0.2))
            glow = [(fc, 16.0, (0.30, 0.20, 0.08))]

        self.helm_range = (h_i0, len(prims))      # the helmet flies off in the death animation (25.10.2026)
        self.helm_c = hc.copy()
        # --- pickaxe ------------------------------------------------------------------------------------
        p_i0 = len(prims)
        L = self.HAFT_LEN * (1.12 if q["upgrade"] else 1.0)
        if q.get("hand") is not None:
            # Grip mode (Gregor 26.10.2026): the far hand holds the butt; its position (`hand` = offset from the
            # shoulder midpoint in the swing plane) and the haft angle `phi` (deg, 0 = at the enemy, 90 = up) are
            # given; the near hand slides along the haft (grip_b: about 0.5 = middle when lifting, low for the blow).
            Sm = 0.5 * (Sr + Sl)
            phi = D(q["phi"])
            d = np.array([math.cos(phi), math.sin(phi), 0.0])
            H1 = Sm + np.array([q["hand"][0], q["hand"][1], 0.0])
            H1[2] = q["plane_z"]
            hb = H1 - d * L * q["grip_a"]
            sgn = 1.0 if q["strike_dir"] < 0 else -1.0
            q["pick_lead"] = (sgn * math.sin(phi), -sgn * math.cos(phi), 0.0)
        elif q.get("arc") is not None:
            # Swing mechanics (attack redesign 26.10.2026): the hands travel on a circle about the shoulders, the haft
            # continues outwards from the hands, lagging (`cock` > 0, wrists cocked) or leading (< 0) the arm angle.
            # `arc` is the arm angle in the swing plane (0 = straight at the enemy, 90 = straight up, 180 = behind),
            # `reach` the share of the full arm length, `plane_z` moves the swing plane beside the head. The pick head
            # never goes below the ground: the haft angle is lifted until the head rests on it.
            Sm = 0.5 * (Sr + Sl)
            th = D(q["arc"])
            R_ = (v["arm"][0] + v["arm"][1]) * q["reach"]
            Hh = Sm + np.array([R_ * math.cos(th), R_ * math.sin(th), 0.0])
            Hh[2] = q["plane_z"]
            gm = 0.5 * (q["grip_a"] + q["grip_b"])
            phi = th + D(q["cock"])
            head_r = L * (1.0 - gm) - 0.8
            lim = 1.6 + 1.2                                    # head centre stays above the ground (radius of the head)
            if Hh[1] + head_r * math.sin(phi) < lim:
                sv = max(-1.0, min(1.0, (lim - Hh[1]) / head_r))
                cands = (math.asin(sv), math.pi - math.asin(sv))
                phi = min(cands, key=lambda c: abs(math.atan2(math.sin(c - phi), math.cos(c - phi))))
            d = np.array([math.cos(phi), math.sin(phi), 0.0])
            hb = Hh - d * L * gm
            # the point leads the strike: in the swing plane, on the side the head travels towards
            sgn = 1.0 if q["strike_dir"] < 0 else -1.0
            q["pick_lead"] = (sgn * math.sin(phi), -sgn * math.cos(phi), 0.0)
        else:
            d = norm(q["haft_dir"])
            hb = np.asarray(q["haft_base"], float)
            hb = hb - d * (L - self.HAFT_LEN)      # longer haft grows upwards: the pick head keeps resting on the ground
        ht = hb + d * L
        prims.append(capsule(hb, ht, 0.85, 0.95, haft_c, WOOD, k=0.3))
        # spiral leather grip wrap round the lower haft (detail pass 26.10.2026)
        for j in range(7):
            c_ = hb + d * (1.0 + j * 1.35)
            prims.append(torus(c_, 0.95, 0.3, leath_b, LEATHER, k=0.12, B=S.basis_y_to(d) @ rot_x(D(14))))
        # pick head across the top of the haft, curved points front and back
        if q.get("pick_lead") is not None:
            # the point of the pick leads along this direction (sideways swing, 25.10.2026)
            lead = np.asarray(q["pick_lead"], float)
            perp = norm(lead - d * np.dot(lead, d))
        else:
            perp = norm(np.cross(d, np.array([0.0, 0.0, 1.0])))      # in the xy plane, perpendicular to the haft
            if perp[0] < 0:
                perp = -perp
        self.pick_tip = ht
        self.pick_head = ht - d * 0.8
        hl = 10.0 * (1.45 if q["upgrade"] else 1.0) * (1.15 if q["evo"] == "B" else 1.0) * v.get("pick_scale", 1.0)
        mid = ht - d * 0.8
        f1 = mid + perp * hl - d * 2.2
        f0 = mid + perp * hl * 0.5 + d * 0.4
        b0 = mid - perp * hl * 0.55 + d * 0.6
        b1 = mid - perp * hl * 0.9 - d * 1.0
        prims.append(capsule(mid - perp * 0.8, f0, 1.8, 1.25, pick_c, STEEL, k=0.4, disp=T.hammered if tx else None))
        pw = (1.25 if q["upgrade"] else 1.0) * v.get("pick_scale", 1.0)
        prims.append(capsule(f0, f1, 1.05 * pw, 0.2 * pw, pick_c, STEEL, k=0.3))
        prims.append(capsule(mid + perp * 0.8, b0, 1.7, 1.15, pick_c, STEEL, k=0.4, disp=T.hammered if tx else None))
        prims.append(capsule(b0, b1, 0.95 * pw, 0.3 * pw, pick_c, STEEL, k=0.3))
        if q["evo"] == "B":
            # Doppelhacke: both ends of the head widen into broad, gold-edged blades - main change of study B
            for tipp, root in ((f1, f0), (b1, b0)):
                ax = tipp - root
                blade = root + ax * 0.75
                yn = norm(ax)
                xn = norm(d - yn * np.dot(d, yn))
                Bb = np.column_stack([xn, yn, np.cross(xn, yn)])         # blade lies in the plane of haft and head
                la = np.linalg.norm(ax)
                prims.append(ellipsoid(blade, (2.9, la * 0.72, 0.6), pick_c, STEEL, k=0.4, B=Bb))
                # gilded cutting edge along the outer half of the blade
                prims.append(ellipsoid(blade + yn * la * 0.2, (3.05, la * 0.55, 0.42), gold_c, GOLD, k=0.2, B=Bb,
                                       clip=lambda ql, la=la: la * 0.18 - ql[:, 1]))
                prims.append(capsule(tipp - ax * 0.05 + perp * 0.0, tipp + d * 2.2 - ax * 0.25, 0.4, 0.35,
                                     gold_c, GOLD, k=0.2))
        if q["upgrade"]:
            # Hauerkobold: gilded eye of the pick, gold bands on the haft and gilded points (main change)
            prims.append(capsule(mid - d * 1.8, mid + d * 1.6, 1.9, 1.9, gold_c, GOLD, k=0.3))
            for t_ in (0.18, 0.62, 0.86):
                c_ = hb + d * L * t_
                prims.append(capsule(c_ - d * 0.6, c_ + d * 0.6, 1.2, 1.2, gold_c, GOLD, k=0.2))
            prims.append(capsule(f1 - (f1 - f0) * 0.3, f1, 0.6, 0.22, GOLD_C, GOLD, k=0.2))
            prims.append(capsule(b1 - (b1 - b0) * 0.3, b1, 0.55, 0.3, GOLD_C, GOLD, k=0.2))
            if q["evo"] == "C":
                # Goldhauer: a big ruby set in the eye of the pick (both faces), emerald and sapphire on the haft bands
                side = norm(np.cross(d, perp))
                for sg in (1.0, -1.0):
                    gem(mid + side * sg * 1.9, 1.4, RUBY, prims, B=S.basis_y_to(side * sg))
                for t_, col in ((0.62, EMERALD), (0.86, SAPPHIRE)):
                    c_ = hb + d * L * t_
                    for sg in (1.0, -1.0):
                        gem(c_ + side * sg * 1.2, 0.8, col, prims, B=S.basis_y_to(side * sg))
        else:
            prims.append(capsule(mid - d * 1.6, mid + d * 1.4, 1.6, 1.6, T.iron(PICK * 0.85) if tx else PICK * 0.85, STEEL, k=0.3))   # eye of the pick

        self.pick_range = (p_i0, len(prims))      # the pick is dropped in the death animation
        self.pick_frame = (hb.copy(), d.copy(), perp.copy())
        # --- arms gripping the haft ------------------------------------------------------------------------
        a1, a2 = v["arm"]
        if q.get("hand") is not None:
            grips = (hb + d * L * q["grip_b"], hb + d * L * q["grip_a"])
        elif q.get("arc") is not None:
            grips = (hb + d * L * q["grip_b"] + np.array([0, 0, 0.6]), hb + d * L * q["grip_a"] + np.array([0, 0, -0.6]))
        else:
            hb0 = hb + d * (L - self.HAFT_LEN)    # hands stay where the base kobold holds the haft
            grips = (hb0 + d * self.HAFT_LEN * q["grip_b"] + np.array([0, 0, 0.6]),
                     hb0 + d * self.HAFT_LEN * q["grip_a"] + np.array([0, 0, q["far_z"]]))
        self.arm_check = []
        for sh, g, pole in ((Sr, grips[0], (-0.3, -0.6, 1.0)), (Sl, grips[1], (1.0, -0.5, -0.35))):
            if q.get("auto_pole"):
                pole = self._free_pole(sh, g, a1, a2, pole, lr)
            el, w = ik2(sh, g, a1, a2, pole)
            self.arm_check.append(dict(reach=float(np.linalg.norm(np.asarray(g) - sh) - (a1 + a2)),
                                       pen=self._penetration(sh, el, w, lr), sh=sh, el=el, w=w))
            prims.append(ellipsoid(sh, (2.8, 2.6, 2.6), fur, FUR, k=1.6, disp=fdisp))
            prims.append(capsule(sh, el, lr * 1.15, lr * 0.95, fur, FUR, k=1.2, disp=fdisp))
            if q["evo"] == "C" and sh is Sr:
                # a riveted iron shoulder plate supports the Goldhauer's heavier look
                pc = sh + np.array([-0.3, 1.0, 0.6])
                prims.append(ellipsoid(pc, (4.8, 2.8, 4.2), T.iron(rgb("#5e6066")) if tx else rgb("#5e6066"), STEEL,
                                       k=0.5, shell=0.4, clip=lambda ql: -ql[:, 1] - 0.4))
                # gold rim along the lower edge and an emerald boss on top (Goldhauer, 26.10.2026)
                prims.append(torus(pc + np.array([0.0, -0.3, 0.0]), 4.7, 0.42, T.gold(GOLD_C) if tx else GOLD_C, GOLD,
                                   k=0.2, B=np.diag([1.0, 1.0, 4.1 / 4.7])))
                gem(pc + np.array([0.6, 2.6, 1.6]), 1.4, EMERALD, prims, B=S.basis_y_to(np.array([0.2, 0.8, 0.6])))
                for j, ang in enumerate((-60, -10, 40, 90, 140)):
                    a_ = D(ang)
                    rp_ = pc + np.array([4.7 * math.cos(a_), 0.2, 4.1 * math.sin(a_)])
                    gem(rp_, 0.6, (RUBY, SAPPHIRE)[j % 2], prims,
                        B=S.basis_y_to(np.array([math.cos(a_), 0.4, math.sin(a_)])))
            if v["jerkin"]:
                # shirt sleeve over the upper arm, rolled up above the elbow into a thick cuff
                cuff = sh + (el - sh) * 0.78
                prims.append(capsule(sh, cuff, lr * 1.55, lr * 1.35, T.shirt(SHIRT) if tx else SHIRT, CLOTH, k=1.0,
                                     disp=T.folds(0.22) if tx else None))
                prims.append(capsule(cuff - (el - sh) * 0.06, cuff + (el - sh) * 0.08, lr * 1.6, lr * 1.6,
                                     T.shirt(SHIRT * 0.92) if tx else SHIRT * 0.92, CLOTH, k=0.4))
            prims.append(capsule(el, w, lr * 0.95, lr * 0.85, fur, FUR, k=1.0, disp=fdisp))
            # leather bracer
            prims.append(capsule(el + (w - el) * 0.45, el + (w - el) * 0.85, lr * 1.1, lr * 1.05, leath_b, LEATHER,
                                 k=0.4))
            # hand as a fist round the haft (detail pass 26.10.2026): back of the hand, four curled fingers wrapped
            # round the haft and a thumb across them
            fw = norm(w - el)
            g_ = np.asarray(g, float)
            ax_ = d / np.linalg.norm(d)
            side_ = norm(np.cross(ax_, fw)) if np.linalg.norm(np.cross(ax_, fw)) > 1e-3 else norm(np.cross(ax_, [0, 0, 1.0]))
            back_ = norm(np.cross(side_, ax_))
            if np.dot(back_, w - g_) < 0:
                back_ = -back_
            hs_ = v["hand"]
            prims.append(ellipsoid(g_ + back_ * hs_ * 0.75, (hs_ * 0.75, hs_ * 0.75, hs_ * 0.75), hand_c, SKIN, k=0.6))
            for j in range(4):
                fc2 = g_ + ax_ * (j - 1.5) * 0.85
                prims.append(torus(fc2, 1.25, 0.48, hand_c, SKIN, k=0.25, B=S.basis_y_to(ax_) if False else
                                   np.column_stack([back_, ax_, np.cross(back_, ax_)]), arc=(-2.4, 1.2)))
            prims.append(capsule(g_ + back_ * 1.0 + side_ * 1.0 - ax_ * 1.0, g_ + side_ * 1.3 + ax_ * 1.4, 0.55, 0.45,
                                 hand_c, SKIN, k=0.25))
        return prims, glow


# --- animation helpers (25.10.2026) -------------------------------------------------------------------------------
def _rebind(prims, rest):
    """Paint every primitive in its rest-pose position: colour functions get the rest-pose model point of the same
    local point, so fur strands, stains and grain stay fixed on the body while it moves (no texture swimming)."""
    if len(prims) != len(rest):
        return prims
    for p, r in zip(prims, rest):
        c = p["col"]
        if callable(c):
            c_r, Rt_r = r["c"], r["Rt"]
            p["col"] = (lambda f, c_r, Rt_r: (lambda ql, P: f(ql, c_r + ql @ Rt_r)))(c, c_r, Rt_r)
    return prims


def transform(prims, glow, R, pivot=(0.0, 0.0, 0.0), shift=(0.0, 0.0, 0.0)):
    """Rigid move of the whole figure (fall, turn): rotate by R about pivot, then shift."""
    piv = np.asarray(pivot, float)
    sh = np.asarray(shift, float)
    for p in prims:
        p["c"] = piv + R @ (p["c"] - piv) + sh
        p["Rt"] = p["Rt"] @ R.T
    if glow:
        glow = [(piv + R @ (np.asarray(g[0], float) - piv) + sh, g[1], g[2]) for g in glow]
    return prims, glow


def build_anim(kob, pose, rot=None, pivot=(0.0, 0.0, 0.0), shift=(0.0, 0.0, 0.0)):
    """Build an animation frame: pose, colours bound to the rest pose, optional rigid move of the whole figure."""
    key = (kob.variant, kob.textured, pose.get("upgrade", False), pose.get("evo"), pose.get("candle", 1.0))
    cache = kob.__dict__.setdefault("_rest", {})
    if key not in cache:
        rp = {k: pose[k] for k in ("upgrade", "evo", "candle") if k in pose}
        cache[key] = kob.build(dict(ANIM_REST, **rp))[0]
    prims, glow = kob.build(pose)
    prims = _rebind(prims, cache[key])
    if rot is not None:
        prims, glow = transform(prims, glow, rot, pivot, shift)
    elif any(shift):
        prims, glow = transform(prims, glow, np.eye(3), pivot, shift)
    return prims, glow


# the approved stand pose (P1, 25.10.2026) as the reference for painting
ANIM_REST = dict(REST, f_near=(6.5, 1.4), f_far=(-5.0, 1.0), y=-0.6, haft_base=(-7.0, 15.0, 7.0),
                 haft_dir=(0.93, 0.36, 0.0), grip_a=0.68, grip_b=0.24, head_tilt=-6,
                 far_z=0.0, twist=-25.0)
