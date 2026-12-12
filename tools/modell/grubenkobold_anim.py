# STUDY (python3 tools/grubenkobold_anim.py [group ...], frames go to ./frames, never into the mod).
# Study frames for all battle groups of the Grubenkobold (standard) and the Goldhauer (evo C), 25.10.2026.
# Frame counts, holds and amplitudes are working values for the review, not measured Heroes III values.
# VCMI moves a walking unit 8.8 screen px per frame (see AUSWERTUNG_GUNDOLF); with the camera yaw of 38 deg and
# zoom 1.2 a planted foot therefore slides back STEP model units per frame.
import sys, math, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import npsdf as S
import grubenkobold_model as G


def tone(a):
    a = a.copy()
    a[..., :3] = np.clip((np.clip(a[..., :3] * 1.18, 0, 1.5) - 0.30) * 1.10 + 0.30, 0, 1)
    return a


ZOOM = 1.2
STEP = 8.8 / math.cos(math.radians(38.0)) / ZOOM
WIN = (-62, 50, -8, 96)          # tall enough for the flying helmet
OUT = 'frames'
R0 = dict(G.ANIM_REST)

def P(**kw):
    q = dict(R0); q.update(kw); return q

def lerp(a, b, t):
    if isinstance(a, (tuple, list)):
        return tuple(lerp(x, y, t) for x, y in zip(a, b))
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return a + (b - a) * t
    return b if t >= 0.5 else a

def ease(t):
    return t * t * (3 - 2 * t)

def seq(keys, n_between):
    """keys: list of (pose, extra dict); n_between[i] frames from key i to key i+1 (last key included once)."""
    out = []
    for i in range(len(keys) - 1):
        a, b = keys[i], keys[i + 1]
        n = n_between[i]
        for j in range(n):
            t = ease(j / n)
            out.append({k: lerp(a.get(k, R0.get(k, 0.0)), b.get(k, R0.get(k, 0.0)), t) for k in set(a) | set(b)})
    out.append(dict(keys[-1]))
    return out

def rot2(v, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); return (v[0] * c - v[1] * s, v[0] * s + v[1] * c, 0.0)

# --- walk: quick tapping steps with little hops; one foot always planted, it slides back STEP per frame ----------
def walk():
    h = STEP / 2
    near = [(h, 0.0), (-h, 0.0), (-h * 0.45, 3.2), (h * 0.55, 2.2)]
    frames = []
    for i in range(8):
        n = near[i % 4]
        f = near[(i + 2) % 4]
        push = i % 2 == 1                                        # pushing off from the back foot -> little hop
        bob = 1.4 if push else -0.5
        sw = 4.0 * math.sin(math.pi * i / 2)                     # pick rocks with the steps
        frames.append(P(f_near=n, f_far=f, y=R0['y'] + bob, lean_add=6.0, head_tilt=-6 + (2 if push else -2),
                        haft_dir=rot2(R0['haft_dir'], sw), haft_base=(R0['haft_base'][0], R0['haft_base'][1] + bob, 9.0)))
    return frames

def move_start():
    return [P(y=R0['y'] - 1.0, lean_add=2.0), P(y=R0['y'] - 0.4, lean_add=6.0, f_near=(STEP / 2, 1.5))]

def move_end():
    return [P(y=R0['y'] - 1.0, lean_add=4.0, f_near=(4.0, 0.0)), P(y=R0['y'] - 0.3, lean_add=1.0)]

# --- attack: overhead blow, approved by Gregor on 26.10.2026 -----------------------------------------------------
# The far hand stays at the butt; the near hand slides to the middle of the haft for the lift and back down for the
# blow. Hands, haft angle and swing plane of every key were found by tools/archiv/grubenkobold_attack_solve.py (reach,
# arm/haft/head penetration, ground); the arms pick their elbow direction out of the body (auto_pole).
# The poses are stored complete in grubenkobold_attack_{front,up,down}.json.
_HERE = os.path.dirname(os.path.abspath(__file__))


def attack(kind):
    poses = json.load(open(os.path.join(_HERE, f'grubenkobold_attack_{kind}.json')))
    return [P(**{k: (tuple(v) if isinstance(v, list) else v) for k, v in p.items()}) for p in poses]


# --- stand and mouse-over (approved 25.10.2026, re-rendered with the arm hold of 25.10.2026) ----------------------
def stand_loop(n=8):
    """springy bob on the balls of the feet, the head nods against it, the pick rocks a little"""
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        y = -0.9 * (0.5 - 0.5 * math.cos(a))
        out.append(P(y=R0['y'] + y, head_tilt=R0['head_tilt'] + 2.5 * math.sin(a),
                     haft_dir=rot2(R0['haft_dir'], 1.5 * math.sin(a + 0.8)),
                     haft_base=(R0['haft_base'][0], R0['haft_base'][1] + y, R0['haft_base'][2])))
    return out


def mouse_over(n=10):
    """rises on the toes, snout up sniffing (two quick nods), pick hopped up and caught again"""
    out = []
    for i in range(n):
        t = i / (n - 1)
        env = math.sin(math.pi * t)
        sniff = 3.0 * math.sin(4 * math.pi * t) * env
        y = 0.9 * env
        out.append(P(y=R0['y'] + y, head_tilt=R0['head_tilt'] - 14.0 * env + sniff,
                     haft_dir=rot2(R0['haft_dir'], -10.0 * env),
                     haft_base=(R0['haft_base'][0], R0['haft_base'][1] + y + 2.0 * env, R0['haft_base'][2])))
    return out


CLIMAX = 7          # 0-based impact frame of the attack groups (VCMI attackClimaxFrame = CLIMAX + 1)

def hit():
    a = P(lean_add=-12.0, head_tilt=-16.0, y=R0['y'] - 0.4, haft_dir=rot2(R0['haft_dir'], 12), f_far=(-7.0, 0.0))
    return seq([P(), a, P()], [1, 2])

REST_LEAD = (0.36, -0.93, 0.0)      # where the pick head points in the rest pose


def defence():
    """He ducks and holds the pick in front of him (Gregor 26.10.2026): knees bent, head pulled in, the haft upright
    before his chest, the pick head across in front of his face like a shield."""
    duck = P(y=R0['y'] - 3.2, lean_add=10.0, hunch_add=8.0, head_tilt=14.0, twist=-25.0,
             haft_base=(6.5, 8.0, 6.5), haft_dir=(0.18, 0.98, 0.0), pick_lead=(0.0, 0.0, 1.0),
             grip_a=0.50, grip_b=0.28, far_z=0.0, f_near=(7.0, 0.0), f_far=(-5.5, 0.0))
    brace = dict(duck, y=R0['y'] - 3.6, head_tilt=16.0)
    r = P(pick_lead=REST_LEAD)
    return seq([r, duck, brace, duck, r], [2, 1, 1, 2])

def death():
    """Staggers back, knees buckle, falls on his back. The helmet flies up with a back-flip, the candle goes out,
    and it lands on his snout so the helmet covers the face (Gregor 25.10.2026). Last frame = DEAD group.
    Returns (pose, fall angle, helmet flight 0..1 or None)."""
    fr = seq([P(), P(lean_add=-15.0, head_tilt=-18.0, f_far=(-8.0, 0.0)),
              P(lean_add=-20.0, y=R0['y'] - 2.5, head_tilt=-22.0, f_far=(-8.0, 0.0), f_near=(5.0, 2.0))], [1, 1])
    out = [(fr[0], 0.0, None), (fr[1], 0.0, None), (fr[2], 0.0, 0.0)]
    for i, (ang, s_) in enumerate(((22.0, 0.2), (48.0, 0.4), (70.0, 0.6), (82.0, 0.8), (86.0, 1.0), (86.0, 1.0))):
        out.append((dict(fr[-1], lean_add=-20.0 - 6 * min(i, 4), f_near=(6.0, 3.0 + min(i, 4))), ang, s_))
    return out

FALL_PIVOT = np.array([-8.0, 0.0, 0.0])

def fall_xf(ang):
    return S.rot_z(math.radians(ang)), np.array([0.0, -0.02 * ang, 0.0])

def _xf_point(p, ang):
    R, sh = fall_xf(ang)
    return FALL_PIVOT + R @ (np.asarray(p, float) - FALL_PIVOT) + sh

def drop_progress(ang):
    """The pick slips from his hands as he topples (from 22 deg) and lies flat on the ground at 70 deg."""
    if ang < 20.0:
        return None
    return min(1.0, (ang - 20.0) / 50.0)


def _quat(R):
    w = math.sqrt(max(1e-12, 1 + R[0, 0] + R[1, 1] + R[2, 2])) / 2
    return np.array([w, (R[2, 1] - R[1, 2]) / (4 * w), (R[0, 2] - R[2, 0]) / (4 * w), (R[1, 0] - R[0, 1]) / (4 * w)])


def _mat(q):
    w, x, y, z = q / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def _slerp(q0, q1, t):
    if np.dot(q0, q1) < 0:
        q1 = -q1
    d = min(1.0, float(np.dot(q0, q1)))
    th = math.acos(d)
    if th < 1e-4:
        return q0
    return (math.sin((1 - t) * th) * q0 + math.sin(t * th) * q1) / math.sin(th)


def drop_pick(pick, frame, ang, t):
    """Move the pick from the hands (pose at the start of the fall) to lying flat on the ground in front."""
    hb, d, perp = frame
    F0 = np.column_stack([d, perp, np.cross(d, perp)])
    Rf, sh = fall_xf(20.0)
    Fs = Rf @ F0                                             # in the hands, as he starts to topple
    ps = FALL_PIVOT + Rf @ (hb - FALL_PIVOT) + sh
    d1, p1 = np.array([0.96, 0.0, -0.28]), np.array([0.0, 0.0, 1.0])
    p1 = p1 - d1 * np.dot(p1, d1); p1 /= np.linalg.norm(p1)
    F1 = np.column_stack([d1, p1, np.cross(d1, p1)])          # lying flat, head turned sideways
    pe = np.array([-14.0, 1.6, 9.0])
    te = ease(t)
    Ft = _mat(_slerp(_quat(Fs), _quat(F1), te))
    pt = ps * (1 - te) + pe * te + np.array([0.0, 6.0 * math.sin(math.pi * te), 0.0])
    W = Ft @ F0.T
    for p in pick:
        p['c'] = pt + W @ (p['c'] - hb)
        p['Rt'] = p['Rt'] @ W.T


_LAND = {}

def helmet_landing(evo):
    """Where the helmet comes to rest: centred over the snout of the lying kobold (last death frame)."""
    if evo not in _LAND:
        pose, ang, _ = death()[-1]
        kob = KOB[evo]
        kob.build(dict(pose, upgrade=True, evo=evo))
        a, b = kob.face
        base = _xf_point(a, ang)
        _LAND[evo] = base + np.array([-0.8, 4.0, 0.0])      # the dome swallows the snout, the rim lies on the face
    return _LAND[evo]

def turn():
    return [0.0, 30.0, 60.0]

def scene(pose, evo, rot=None, helm=None):
    """Primitives and lights of one animation frame (rest-bound colours, helmet flight, fall, turn)."""
    kob = KOB[evo]
    q = dict(pose, upgrade=True, evo=evo)
    if q.pop('swing', False) and q.get('pick_lead') is None:
        d = np.asarray(q['haft_dir'], float)
        q['pick_lead'] = tuple(np.cross([0.0, 1.0, 0.0], d / np.linalg.norm(d)))     # the point leads the swing
    glow = None
    if rot is not None and rot[0] == 'fall':
        prims, glow = G.build_anim(kob, q)                     # untransformed; helmet handled apart
        ang = rot[1]
        h0, h1 = kob.helm_range
        k0, k1 = kob.pick_range
        drop = drop_progress(ang)
        idx_body = [i for i in range(len(prims)) if not (h0 <= i < h1) and not (drop is not None and k0 <= i < k1)]
        body = [prims[i] for i in idx_body]
        helmet = prims[h0:h1]
        pick = prims[k0:k1] if drop is not None else []
        if pick:
            drop_pick(pick, kob.pick_frame, ang, drop)
        R, sh = fall_xf(ang)
        G.transform(body, None, R, FALL_PIVOT, sh)
        if helm is None:
            G.transform(helmet, None, R, FALL_PIVOT, sh)
            glow = [(_xf_point(g[0], ang), g[1], g[2]) for g in glow] if glow else None
        else:
            # flight: launched from the head of frame 2, a back-flip on a parabola, lands on the snout
            s_ = helm
            hc, Rh = kob.helm_c, kob.head_R
            p0 = _xf_point(hc, 0.0)
            p1 = helmet_landing(evo)
            pos = p0 + (p1 - p0) * s_ + np.array([0.0, 26.0 * 4 * s_ * (1 - s_), 0.0])
            phi0 = math.atan2(Rh[1, 0], Rh[0, 0])
            phi = phi0 * (1 - s_) + (2 * math.pi + 0.30) * s_      # lands tipped towards the head
            W = S.rot_z(phi) @ Rh.T
            for p in helmet:
                p['c'] = pos + W @ (p['c'] - hc)
                p['Rt'] = p['Rt'] @ W.T
            helmet = [p for p in helmet if p['mat'] != S.FIRE]  # the candle goes out
            glow = None
        prims = body + helmet + pick
    elif rot is not None:
        prims, glow = G.build_anim(kob, q, rot=S.rot_y(-math.radians(rot[1])))
    else:
        prims, glow = G.build_anim(kob, q)
    return prims, glow


def render(pose, tag, name, evo, rot=None, helm=None):
    prims, glow = scene(pose, evo, rot, helm)
    img, em = S.render(prims, S.Camera(zoom=ZOOM), WIN, ss=3, glow=glow)
    a = tone(S.downsample(img, 3))
    Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA').save(f'{OUT}/{tag}_{name}.png')

KOB = {None: G.Grubenkobold('C2'), 'C': G.Grubenkobold('C2')}

def groups():
    g = {'walk': [(f, None) for f in walk()], 'move_start': [(f, None) for f in move_start()],
         'move_end': [(f, None) for f in move_end()], 'stand': [(P(), None)],
         'idle': [(f, None) for f in stand_loop()], 'mouse_over': [(f, None) for f in mouse_over()]}
    for k in ('front', 'up', 'down'):
        g['attack_' + k] = [(f, None) for f in attack(k)]
    g['hit'] = [(f, None) for f in hit()]
    g['defence'] = [(f, None) for f in defence()]
    g['death'] = [(f, ('fall', a), h) for f, a, h in death()]
    g['turn'] = [(P(), ('turn', a)) for a in turn()]
    return g

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[1:]
    man = {}
    units = ((None, 'S'), ('C', 'C'))
    if os.environ.get('UNITS'):
        units = tuple(u for u in units if u[1] in os.environ['UNITS'])
    for evo, tag in units:
        for name, fr in groups().items():
            if only and name not in only:
                continue
            man[f'{tag}_{name}'] = []
            for i, item in enumerate(fr):
                pose, rot = item[0], item[1]
                helm = item[2] if len(item) > 2 else None
                fn = f'{name}_{i:02d}'
                render(pose, tag, fn, evo, rot, helm)
                man[f'{tag}_{name}'].append(f'{tag}_{fn}.png')
            print(tag, name, len(fr), flush=True)
    old = json.load(open(f'{OUT}/manifest.json')) if os.path.exists(f'{OUT}/manifest.json') else {}
    old.update(man)
    json.dump(old, open(f'{OUT}/manifest.json', 'w'), indent=1)
