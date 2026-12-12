"""Vectorised numpy signed-distance renderer for creature sprites (no Blender, no numba).

Same conventions as tools/sprite3d: 1 unit = 1 sprite pixel, model space x = forward (creature faces +x),
y = up, z = towards the viewer (the creature's right side). Orthographic camera from sprite3d.render.Camera
(elevation 24 deg, yaw 38 deg - working values of this project, not historical Heroes III values).

A scene is a list of primitives (dicts). Each primitive has an SDF in its local frame, a colour, a material,
a smooth-blend radius k and an operation ("add" or "sub"). Colour may be a callable(local_points) -> (N,3).
"""
import math

import numpy as np

# materials
CLOTH, SKIN, WOOD, LEATHER, HAIR, ROPE, FIRE, HOLE, PATCH, GOLD, GEM, STEEL, FUR, SCALE, BONE, SILVER = range(16)
MAT = {
    #           ambient diffuse  spec  shininess  grain   rim
    CLOTH:   (0.30, 0.95, 0.00, 1.0, 0.06, 0.08),
    SKIN:    (0.34, 0.90, 0.10, 12.0, 0.03, 0.05),
    WOOD:    (0.30, 0.95, 0.06, 8.0, 0.12, 0.05),
    LEATHER: (0.28, 0.90, 0.08, 10.0, 0.06, 0.05),
    HAIR:    (0.36, 0.85, 0.03, 4.0, 0.12, 0.05),
    ROPE:    (0.32, 0.90, 0.02, 4.0, 0.14, 0.05),
    FIRE:    (1.00, 0.00, 0.00, 1.0, 0.00, 0.00),
    HOLE:    (0.30, 0.95, 0.00, 1.0, 0.06, 0.00),   # a hole in the cloth (shaded like cloth, kept out of its colour ramp)
    PATCH:   (0.30, 0.95, 0.00, 1.0, 0.06, 0.08),   # sewn-on patches (likewise)
    GOLD:    (0.26, 0.85, 0.55, 16.0, 0.03, 0.10),  # gold embroidery and fittings (Flammenweiser, 20.10.2026)
    GEM:     (0.50, 0.65, 0.95, 40.0, 0.00, 0.30),  # ruby
    STEEL:   (0.16, 0.45, 0.95, 28.0, 0.02, 0.00),  # polished plate (knights, 20.10.2026): see _steel()
    FUR:     (0.36, 0.85, 0.03, 4.0, 0.00, 0.05),   # coat as HAIR, but the grain is painted in body coordinates
                                                   # by the colour function (no texture swimming, 23.10.2026)
    SCALE:   (0.20, 0.95, 0.34, 14.0, 0.00, 0.12),  # dragon scales: firm sheen on dark plates (Gewoelbedrache 23.10.2026)
    BONE:    (0.32, 0.92, 0.18, 10.0, 0.04, 0.04),  # horn, claws, spikes: dull ivory
    SILVER:  (0.62, 0.55, 0.90, 18.0, 0.00, 0.45),  # silver-gleaming throat and chest plates (Schatzdrache 24.10.2026)
}


def _steel(col, N, V, L, ndl, ndh, sh, ao):
    """Polished plate like the Heroes III Crusader (measured: grey pixels mostly dark - median luminance 0.18 - with
    sharp highlights up to 0.93): a mirror of a simple surrounding - bright sky band above the horizon, dark ground,
    a hard bright streak at the horizon - plus a tight specular sparkle. Working values, not historical."""
    R = 2.0 * np.sum(N * V, 1)[:, None] * N - V
    ry = R[:, 1]
    sky = 0.16 + 0.42 * np.clip(ry, 0, 1) ** 0.8
    ground = 0.04 + 0.06 * np.clip(1 + ry, 0, 1)
    env = np.where(ry > 0, sky, ground)
    env = env + 0.95 * np.exp(-((ry - 0.06) / 0.05) ** 2)          # horizon streak
    diff = np.clip((ndl + 0.25) / 1.25, 0, 1) * sh
    base = col * (0.10 + 0.32 * diff)[:, None] * ao[:, None]
    refl = col * (env * (0.55 + 0.45 * sh) * ao)[:, None]
    spec = (1.1 * ndh ** 60 * sh)[:, None]
    return base + refl + spec


def rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)])


def norm(v):
    v = np.asarray(v, float)
    n = np.linalg.norm(v)
    return v / n if n > 1e-9 else v


def rot_z(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def rot_x(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def rot_y(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def basis_y_to(d):
    """Rotation matrix (columns = local axes in world) whose local y points along d."""
    y = norm(d)
    a = np.array([0.0, 0.0, 1.0]) if abs(y[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
    x = norm(np.cross(y, a))
    z = np.cross(x, y)
    return np.column_stack([x, y, z])


# ---------------------------------------------------------------------------
# primitive constructors (B = local->world rotation, columns are local axes)
def _prim(kind, c, B, params, col, mat, k, op="add", **extra):
    B = np.eye(3) if B is None else np.asarray(B, float)
    p = dict(kind=kind, c=np.asarray(c, float), Rt=B.T, params=params, col=col, mat=mat, k=k, op=op)
    p.update(extra)
    return p


def ellipsoid(c, r, col, mat, k=1.5, B=None, **kw):
    return _prim("ell", c, B, np.asarray(r, float), col, mat, k, **kw)


def capsule(a, b, ra, rb, col, mat, k=1.5, **kw):
    """Round cone from point a (radius ra) to point b (radius rb)."""
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    h = max(np.linalg.norm(b - a), 1e-3)
    return _prim("rcone", a, basis_y_to(b - a), (ra, rb, h), col, mat, k, **kw)


def cone(base, top, rb, rt, col, mat, k=1.5, scale_z=1.0, **kw):
    """Capped cone with flat base at `base` (radius rb) and top at `top` (radius rt)."""
    base = np.asarray(base, float)
    top = np.asarray(top, float)
    h = max(np.linalg.norm(top - base), 1e-3) / 2.0
    return _prim("cone", (base + top) / 2.0, basis_y_to(top - base), (rb, rt, h, scale_z), col, mat, k, **kw)


def tri(a, b, c, th, col, mat, k=0.6, **kw):
    """Thin triangular sheet a-b-c of half thickness th (wing membranes, 23.10.2026)."""
    a = np.asarray(a, float)
    return _prim("tri", a, None, (np.zeros(3), np.asarray(b, float) - a, np.asarray(c, float) - a, th), col, mat, k,
                 **kw)


def box(c, half, col, mat, k=0.2, B=None, **kw):
    """Exact box of half extents `half` (buildings, 31.10.2026)."""
    return _prim("box", c, B, np.asarray(half, float), col, mat, k, **kw)


def hull(c, planes, col, mat, k=0.2, B=None, rad=None, **kw):
    """Convex polyhedron: intersection of half-spaces n.q <= o in local coordinates, planes = [(n, o), ...] with
    unit normals (roofs, gables, 31.10.2026). The max of the plane distances never exceeds the true distance, so
    sphere tracing stays safe. `rad`: radius of a sphere about c that holds the solid (for the bounding groups)."""
    N = np.array([np.asarray(n, float) / np.linalg.norm(n) for n, o in planes])
    O = np.array([float(o) for n, o in planes])
    if rad is None:
        rad = float(np.max(np.abs(O))) * 2.0
    return _prim("hull", c, B, (N, O, float(rad)), col, mat, k, **kw)


def prism(c, poly, hy, col, mat, k=0.2, B=None, **kw):
    """Polygon (local x, z; any simple polygon) extruded between local y -hy and +hy (terraces, 31.10.2026)."""
    poly = np.asarray(poly, float)
    return _prim("prism", c, B, (poly, float(hy), float(np.max(np.linalg.norm(poly, axis=1)))), col, mat, k, **kw)


def torus(c, R, r, col, mat, k=0.8, B=None, arc=None, **kw):
    """Torus in the local xz plane; arc=(a0, a1) keeps only that angular range (radians, atan2(z, x))."""
    return _prim("torus", c, B, (R, r, arc), col, mat, k, **kw)


# ---------------------------------------------------------------------------
def _local(p, P):
    return (P - p["c"]) @ p["Rt"].T


def prim_sdf(p, P):
    q = _local(p, P)
    x, y, z = q[:, 0], q[:, 1], q[:, 2]
    kind = p["kind"]
    if kind == "ell":
        r = p["params"]
        k0 = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2)
        k1 = np.sqrt((x / r[0] ** 2) ** 2 + (y / r[1] ** 2) ** 2 + (z / r[2] ** 2) ** 2)
        d = k0 * (k0 - 1.0) / np.maximum(k1, 1e-6)
    elif kind == "rcone":
        r1, r2, h = p["params"][:3]
        sz = p["params"][3] if len(p["params"]) > 3 else 1.0       # elliptical cross-section (bl_sdf lofts)
        qx = np.sqrt(x * x + (z / sz) ** 2)
        b = (r1 - r2) / h
        a = math.sqrt(max(0.0, 1.0 - b * b))
        kk = qx * (-b) + y * a
        d = np.where(kk < 0, np.sqrt(qx * qx + y * y) - r1,
                     np.where(kk > a * h, np.sqrt(qx * qx + (y - h) ** 2) - r2, qx * a + y * b - r1))
        if sz != 1.0:
            d = d * min(1.0, sz)
    elif kind == "cone":
        r1, r2, h, sz = p["params"]
        qx = np.sqrt(x * x + (z / sz) ** 2)
        k1x, k1y, k2x, k2y = r2, h, r2 - r1, 2.0 * h
        rr = np.where(y < 0, r1, r2)
        cax = qx - np.minimum(qx, rr)
        cay = np.abs(y) - h
        tt = np.clip(((k1x - qx) * k2x + (k1y - y) * k2y) / (k2x * k2x + k2y * k2y), 0, 1)
        cbx = qx - k1x + k2x * tt
        cby = y - k1y + k2y * tt
        sgn = np.where((cbx < 0) & (cay < 0), -1.0, 1.0)
        d = sgn * np.sqrt(np.minimum(cax * cax + cay * cay, cbx * cbx + cby * cby)) * min(1.0, sz)
    elif kind == "box":
        b = p["params"]
        qa = np.abs(q) - b
        d = np.linalg.norm(np.maximum(qa, 0.0), axis=1) + np.minimum(np.max(qa, axis=1), 0.0)
    elif kind == "hull":
        Nn, Oo, _r = p["params"]
        d = np.max(q @ Nn.T - Oo, axis=1)
    elif kind == "prism":
        poly, hy, _r = p["params"]
        px, pz = q[:, 0], q[:, 2]
        best = np.full(len(q), 1e18)
        inside = np.zeros(len(q), bool)
        m = len(poly)
        for i in range(m):
            ax, az = poly[i]
            bx, bz = poly[(i + 1) % m]
            ex, ez = bx - ax, bz - az
            wx, wz = px - ax, pz - az
            t = np.clip((wx * ex + wz * ez) / (ex * ex + ez * ez), 0, 1)
            dx, dz = wx - ex * t, wz - ez * t
            best = np.minimum(best, dx * dx + dz * dz)
            cond = ((az <= pz) & (pz < bz)) | ((bz <= pz) & (pz < az))
            xint = ax + (pz - az) * ex / np.where(ez == 0, 1e-12, ez)
            inside ^= cond & (px < xint)
        d2 = np.where(inside, -1.0, 1.0) * np.sqrt(best)
        dy = np.abs(q[:, 1]) - hy
        d = np.sqrt(np.maximum(d2, 0) ** 2 + np.maximum(dy, 0) ** 2) + np.minimum(np.maximum(d2, dy), 0)
    elif kind == "torus":
        R, r, arc = p["params"]
        if arc is None:
            qx = np.sqrt(x * x + z * z) - R
            d = np.sqrt(qx * qx + y * y) - r
        else:
            ang = np.arctan2(z, x)
            a0, a1 = arc
            angc = np.clip(ang, a0, a1)
            cx, cz = R * np.cos(angc), R * np.sin(angc)
            d = np.sqrt((x - cx) ** 2 + y * y + (z - cz) ** 2) - r
    elif kind == "tri":
        a, b, c, th = p["params"]
        ba, cb, ac = b - a, c - b, a - c
        pa, pb, pc = q - a, q - b, q - c
        nor = np.cross(ba, ac)

        def dot2(v):
            return np.sum(v * v, 1)

        def seg(e, pe):
            t = np.clip((pe @ e) / max(float(e @ e), 1e-9), 0, 1)
            return dot2(pe - t[:, None] * e)
        s_ = (np.sign(pa @ np.cross(ba, nor)) + np.sign(pb @ np.cross(cb, nor)) + np.sign(pc @ np.cross(ac, nor)))
        d2 = np.where(s_ < 2.0, np.minimum(np.minimum(seg(ba, pa), seg(cb, pb)), seg(ac, pc)),
                      (pa @ nor) ** 2 / max(float(nor @ nor), 1e-9))
        d = np.sqrt(d2) - th
    else:
        raise ValueError(kind)
    shell = p.get("shell")
    if shell is not None:                     # hollow surface of the given half thickness (open cloth sheets)
        d = np.abs(d) - shell
    disp = p.get("disp")
    if disp is not None:
        d = d - disp(q)
    clip = p.get("clip")
    if clip is not None:
        d = np.maximum(d, clip(q))
    return d


def _apply(p, P, d, acc):
    """Blend one primitive into the running distance d; acc = (col, mat, best) is updated in place when colours are
    wanted."""
    di = prim_sdf(p, P)
    k = p["k"]
    if p["op"] == "sub":
        h = np.clip(0.5 - 0.5 * (d + di) / k, 0, 1)
        return d * (1 - h) + (-di) * h + k * h * (1 - h)
    h = np.clip(0.5 + 0.5 * (di - d) / k, 0, 1)        # h=1 -> keep d, h=0 -> take di
    dn = d * h + di * (1 - h) - k * h * (1 - h)
    if acc is not None:
        col, mat, best = acc
        c = p["col"]
        if callable(c):
            # a colour function is evaluated only where this primitive contributes (h < 1); elsewhere its
            # weight is 0 and the result is the same (speed-up for costly painted colours, 23.10.2026)
            sel = np.nonzero(h < 1.0)[0]
            if len(sel):
                hs = h[sel][:, None]
                col[sel] = col[sel] * hs + c(_local(p, P[sel]), P[sel]) * (1 - hs)
        else:
            col *= h[:, None]
            col += np.broadcast_to(c, (len(P), 3)) * (1 - h)[:, None]
        # the material belongs to the primitive whose own surface is nearest; with a plain minimum a point
        # deep inside a carved-out primitive (the face inside the hood) took the hood's cloth material
        ad = np.abs(di)
        take = ad < best
        mi = p["matfn"](_local(p, P)) if p.get("matfn") is not None else p["mat"]
        mat[:] = np.where(take, mi, mat)
        best[:] = np.minimum(best, ad)
    return dn


def _run(prims, P, d, acc):
    for p in prims:
        if p["kind"] == "group":
            # bounding sphere: the children are evaluated only near it; farther away its distance is a lower bound
            # of theirs, which keeps sphere tracing safe and changes nothing at the surface (23.10.2026)
            bound = np.linalg.norm(P - p["c"], axis=1) - p["R"]
            near = np.nonzero(bound < p["margin"])[0]
            if len(near) < len(P):
                d = np.where(bound >= p["margin"], np.minimum(d, bound), d)
            else:
                d = d.copy()
            if len(near):
                sub = None if acc is None else tuple(a[near] for a in acc)
                d[near] = _run(p["children"], P[near], d[near], sub)
                if acc is not None:
                    for a, s_ in zip(acc, sub):
                        a[near] = s_
            continue
        d = _apply(p, P, d, acc)
    return d


def scene_sdf(prims, P, want_col=False):
    n = len(P)
    d = np.full(n, 1e9)
    acc = (np.zeros((n, 3)), np.zeros(n, int), np.full(n, 1e9)) if want_col else None
    d = _run(prims, P, d, acc)
    if want_col:
        return d, acc[0], acc[1]
    return d


def _extent(p):
    """Rough bounding box (lo, hi) of a primitive including its blend radius."""
    kind, pr, c = p["kind"], p["params"], p["c"]
    ax = p["Rt"][1] if "Rt" in p else np.array([0.0, 1.0, 0.0])
    if kind == "ell":
        r = float(np.max(pr))
        pts, rad = [c], r
    elif kind == "rcone":
        sz = pr[3] if len(pr) > 3 else 1.0
        pts, rad = [c, c + ax * pr[2]], max(pr[0], pr[1]) * max(1.0, sz)
    elif kind == "cone":
        pts, rad = [c - ax * pr[2], c + ax * pr[2]], max(pr[0], pr[1]) * max(1.0, pr[3])
    elif kind == "tri":
        pts, rad = [c + v for v in pr[:3]], pr[3]
    elif kind == "torus":
        pts, rad = [c], pr[0] + pr[1]
    elif kind == "box":
        pts, rad = [c], float(np.linalg.norm(pr))
    elif kind == "hull":
        pts, rad = [c], pr[2]
    elif kind == "prism":
        pts, rad = [c], float(np.hypot(pr[2], pr[1]))
    elif kind == "group":
        pts, rad = [p["c"]], p["R"]
    else:
        raise ValueError(kind)
    pts = np.array(pts)
    extra = rad + p.get("k", 0.0) + (1.5 if p.get("disp") is not None else 0.0)
    return pts.min(0) - extra, pts.max(0) + extra


def group(children, margin=12.0):
    """Bundle primitives under a bounding sphere (see _run); used by the Gewölbedrache."""
    lo = np.min([_extent(q)[0] for q in children], 0)
    hi = np.max([_extent(q)[1] for q in children], 0)
    c = (lo + hi) / 2.0
    R = float(np.linalg.norm(hi - lo) / 2.0)
    return dict(kind="group", c=c, R=R, margin=margin, children=list(children), mat=-1, op="add", k=0.0, col=None,
                params=())


# ---------------------------------------------------------------------------
def _hash3(ix, iy, iz):
    h = (ix * 374761393 + iy * 668265263 + iz * 1274126177) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 65535.0


def noise3(P):
    """Value noise in [0,1] for points (N,3)."""
    f = np.floor(P)
    i = f.astype(np.int64)
    t = P - f
    u = t * t * (3 - 2 * t)
    out = 0.0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (u[:, 0] if dx else 1 - u[:, 0]) * (u[:, 1] if dy else 1 - u[:, 1]) * (u[:, 2] if dz else 1 - u[:, 2])
                out = out + w * _hash3(i[:, 0] + dx, i[:, 1] + dy, i[:, 2] + dz)
    return out


# ---------------------------------------------------------------------------
class Camera:
    def __init__(self, elevation=24.0, yaw=38.0, light=(0.35, 0.80, 0.50), zoom=1.0, pivot_y=-4.0):
        # zoom (play test 20.10.2026: figures too small next to the originals): the picture is enlarged about the
        # foot line (screen y = pivot_y relative to the model origin, x = 0), so the soles stay on the ground
        self.zoom = float(zoom)
        self.pivot_y = float(pivot_y)
        e = math.radians(elevation)
        self.f = np.array([0.0, -math.sin(e), -math.cos(e)])
        self.r = np.array([1.0, 0.0, 0.0])
        self.u = np.array([0.0, math.cos(e), -math.sin(e)])
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        self.Y = np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])     # model -> world
        self.light = norm(light)                                     # world space

    def project(self, p):
        q = self.Y @ np.asarray(p, float)
        x, y = float(q @ self.r), float(q @ self.u)
        return x * self.zoom, self.pivot_y + (y - self.pivot_y) * self.zoom


# shading profile; the defaults are the values every unit was rendered with. A build may override them for its own
# renders (Gewölbedrache 24.10.2026: deeper form shadows and crevices).
#   wrap: diffuse wrap-around, ao: strength of the occlusion, shadow: brightness inside cast shadows,
#   cavity: extra darkening of tight creases (0 = off), key: gain of the direct light
SHADE = dict(wrap=0.25, ao=1.0, shadow=0.35, cavity=0.0, key=1.0)

LAST_GLOW = None   # light of the fireball, kept apart when render(..., glow_out=True)


def render(prims, cam, bounds, ss=3, glow=None, shadows=True, extra=False, glow_out=False):
    """bounds = (sx0, sx1, sy0, sy1) screen px (y up). Returns float RGBA (H, W, 4) at ss resolution
    plus an emission mask (H, W)."""
    sx0, sx1, sy0, sy1 = bounds
    W = int(round((sx1 - sx0) * ss))
    H = int(round((sy1 - sy0) * ss))
    xs = sx0 + (np.arange(W) + 0.5) / ss
    ys = sy1 - (np.arange(H) + 0.5) / ss
    gx, gy = np.meshgrid(xs, ys)
    z_ = getattr(cam, "zoom", 1.0)
    if z_ != 1.0:
        gx = gx / z_
        gy = cam.pivot_y + (gy - cam.pivot_y) / z_
    o_w = gx.reshape(-1, 1) * cam.r + gy.reshape(-1, 1) * cam.u - cam.f * 300.0
    Yt = cam.Y.T
    O = o_w @ Yt.T                       # into model space
    Dm = Yt @ cam.f
    L = Yt @ cam.light
    n = len(O)
    t = np.full(n, 150.0)               # skip empty space quickly (body is near the origin)
    hit = np.zeros(n, bool)
    active = np.arange(n)
    for _ in range(220):
        if len(active) == 0:
            break
        P = O[active] + Dm * t[active, None]
        d = scene_sdf(prims, P)
        done = d < 0.01
        hit[active[done]] = True
        t[active] += np.maximum(d * 0.85, 0.01)
        keep = (~done) & (t[active] < 460)
        active = active[keep]
    out = np.zeros((n, 4))
    emis = np.zeros(n)
    posb = np.zeros((n, 3))
    matb = np.full(n, -1)
    idx = np.where(hit)[0]
    if len(idx):
        P = O[idx] + Dm * t[idx, None]
        d, col, mat = scene_sdf(prims, P, want_col=True)
        posb[idx] = P
        matb[idx] = mat
        e = 0.12
        N = np.zeros_like(P)
        for kx, ky, kz in ((1, -1, -1), (-1, -1, 1), (-1, 1, -1), (1, 1, 1)):
            kv = np.array([kx, ky, kz], float)
            N += kv * scene_sdf(prims, P + kv * e)[:, None]
        N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        # ambient occlusion
        ao = np.ones(len(P))
        for hh, w in ((0.8, 0.5), (1.8, 0.35), (3.5, 0.22), (6.0, 0.12)):
            dd = scene_sdf(prims, P + N * hh)
            ao -= w * SHADE["ao"] * np.clip((hh - dd) / hh, 0, 1)
        if SHADE["cavity"]:
            dd = scene_sdf(prims, P + N * 0.35)
            ao -= SHADE["cavity"] * np.clip((0.35 - dd) / 0.35, 0, 1)
        ao = np.clip(ao, 0.25 if SHADE["ao"] <= 1.0 else 0.12, 1.0)
        # soft shadow toward the light
        sh = np.ones(len(P))
        if shadows:
            tt = np.full(len(P), 0.6)
            Q0 = P + N * 0.3
            for _ in range(28):
                dd = scene_sdf(prims, Q0 + L * tt[:, None])
                sh = np.minimum(sh, np.clip(6.0 * dd / tt, 0, 1))
                tt += np.clip(dd, 0.4, 3.0)
            sh = SHADE["shadow"] + (1 - SHADE["shadow"]) * sh
        ndl = N @ L
        V = -Dm
        Hh = norm(L + V)
        ndh = np.clip(N @ Hh, 0, 1)
        res = np.zeros((len(P), 3))
        grain = noise3(P * 1.3) * 0.45 + noise3(P * 3.1) * 0.55
        for m, (amb, kd, ks, shin, gr, rim) in MAT.items():
            sel = mat == m
            if not sel.any():
                continue
            if m == FIRE:
                res[sel] = col[sel]
                emis[idx[sel]] = 1.0
                continue
            if m == STEEL:
                res[sel] = _steel(col[sel], N[sel], V, L, ndl[sel], ndh[sel], sh[sel], ao[sel])
                continue
            diff = np.clip((ndl[sel] + SHADE["wrap"]) / (1 + SHADE["wrap"]), 0, 1) * sh[sel] * SHADE["key"]
            c = col[sel] * (1.0 + gr * (grain[sel] - 0.5) * 2.0)[:, None]
            light = (amb + kd * diff) * ao[sel]
            spec = ks * ndh[sel] ** shin * sh[sel]
            rimv = rim * np.clip(1 - np.abs(N[sel] @ V), 0, 1) ** 3
            res[sel] = c * light[:, None] + spec[:, None] + rimv[:, None] * c
        gbuf = np.zeros((len(P), 3))
        if glow is not None:
            # one or several point lights (fireball, fire spiral, ruby, sparks - list since 20.10.2026)
            lights = glow if isinstance(glow, list) else [glow]
            occ = [p for p in prims if p["mat"] != FIRE]
            for gp, gr_, gcol in lights:
                gp = np.asarray(gp, float)
                dist = np.linalg.norm(P - gp, axis=1)
                lv = (gp - P) / np.maximum(dist[:, None], 1e-6)
                fall = np.clip(1 - dist / gr_, 0, 1) ** 1.5 * np.clip(np.sum(N * lv, 1) + 0.15, 0, 1)
                # the fire casts shadows (19.10.2026): march towards the light through everything but the fire
                lit = fall > 1e-3
                if lit.any() and occ:
                    Q0 = P[lit] + N[lit] * 0.35
                    lvl, dl = lv[lit], dist[lit]
                    tt = np.full(len(Q0), 0.4)
                    gs = np.ones(len(Q0))
                    for _ in range(24):
                        run = tt < dl - 1.2
                        if not run.any():
                            break
                        dd = scene_sdf(occ, Q0[run] + lvl[run] * tt[run, None])
                        gs[run] = np.minimum(gs[run], np.clip(5.0 * dd / tt[run], 0, 1))
                        tt[run] += np.clip(dd, 0.3, 2.0)
                    fall[lit] *= gs
                gbuf = gbuf + (fall[:, None] * np.asarray(gcol)) * (mat != FIRE)[:, None]
            if not glow_out:
                res += gbuf
        if glow_out:
            gfull = np.zeros((n, 3))
            gfull[idx] = gbuf
            globals()["LAST_GLOW"] = gfull.reshape(H, W, 3)
        out[idx, :3] = res
        out[idx, 3] = 1.0
    if glow_out and not len(idx):
        globals()["LAST_GLOW"] = np.zeros((H, W, 3))
    if extra:
        return out.reshape(H, W, 4), emis.reshape(H, W), posb.reshape(H, W, 3), matb.reshape(H, W)
    return out.reshape(H, W, 4), emis.reshape(H, W)


def center_samples(buf, ss):
    """Pick the centre sub-sample of each final pixel (keeps per-pixel surface data stable on the model)."""
    H, W = buf.shape[0] // ss, buf.shape[1] // ss
    c = ss // 2
    return buf[c:H * ss:ss, c:W * ss:ss]


def downsample(img, ss):
    """Premultiplied box filter, hard silhouette with darkened edge pixels (as tools/sprite3d/pipeline.py)."""
    H, W = img.shape[0] // ss, img.shape[1] // ss
    img = img[:H * ss, :W * ss]
    a = img[..., 3:4]
    rgbp = np.clip(img[..., :3], 0, 1.5) * a
    rgbp = rgbp.reshape(H, ss, W, ss, 3).mean(axis=(1, 3))
    a = a.reshape(H, ss, W, ss, 1).mean(axis=(1, 3))
    out = np.zeros((H, W, 4))
    nz = a[..., 0] > 1e-4
    out[..., :3][nz] = rgbp[nz] / a[nz]
    edge = (a[..., 0] > 0.4) & (a[..., 0] < 0.999)
    dark = np.clip(a[..., 0], 0.4, 1.0)[..., None]
    out[..., :3] = np.where(edge[..., None], out[..., :3] * (0.5 + 0.5 * dark), out[..., :3])
    out[..., 3] = (a[..., 0] > 0.4).astype(float)
    return out
