#!/usr/bin/env python3
"""Prüft tools/h2_original.py gegen den Dekoder der Engine (tools/engine_dump/dekoder_referenz.cpp).

Erzeugt zufällige, gültige ICN- und BIN-Dateien mit allen Kodierungen (Farbläufe, Sprünge, Schatten- und
Aufhellungsläufe, einfarbige Sprites) und vergleicht beide Dekoder Pixel für Pixel. Keine Originaldaten nötig.

  python3 tests/check_h2_original.py [BUILD-ORDNER]
"""
import os
import random
import struct
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import h2_original as O  # noqa: E402
import palette_tool as P  # noqa: E402


def row_ops(w, mono, rnd):
    """Kodiert eine Zeile der Breite w mit zufälligen Befehlen; bleibt innerhalb der Zeile."""
    out = bytearray()
    x = 0
    while x < w and rnd.random() < 0.92:
        left = w - x
        kind = rnd.choice(["skip", "px"] if mono else ["px", "skip", "shadow", "fill", "fill1"])
        if kind == "skip":
            n = rnd.randint(1, min(left, 0x3F if not mono else 0x7F))
            out.append(0x80 + n)
        elif kind == "px":
            n = rnd.randint(1, min(left, 0x7F))
            out.append(n)
            if not mono:
                out += bytes(rnd.randrange(256) for _ in range(n))
        elif kind == "shadow":
            n = rnd.randint(1, min(left, 255))
            t = rnd.randrange(16)          # Typ 2 … 17, die Engine übernimmt nur < 16
            flag = 0x40 if rnd.random() < 0.85 else 0
            if n <= 3 and rnd.random() < 0.6:
                out += bytes([0xC0, flag | (t << 2) | n])
            else:
                out += bytes([0xC0, flag | (t << 2), n])
        elif kind == "fill":
            n = rnd.randint(2, min(left, 0x3F)) if left >= 2 else 1
            if n < 2:
                out += bytes([0xC1, 1, rnd.randrange(256)])
            else:
                out += bytes([0xC0 + n, rnd.randrange(256)])
        else:
            n = rnd.randint(1, min(left, 255))
            out += bytes([0xC1, n, rnd.randrange(256)])
        x += n
    out.append(0x00)
    return out


def make_icn(rnd, count):
    """Aufbau wie im Original: Versätze zählen ab Byte 6 und schließen die Kopftabelle (13 Byte je Sprite) ein."""
    heads, blobs = [], []
    off = 13 * count
    for _ in range(count):
        w, h = rnd.randint(1, 40), rnd.randint(1, 40)
        ox, oy = rnd.randint(-60, 60), rnd.randint(-90, 10)
        mono = rnd.random() < 0.2
        frames = (0x20 if mono else 0) | rnd.randrange(0x20)
        body = bytearray()
        for _r in range(h):
            body += row_ops(w, mono, rnd)
        body.append(0x80)
        heads.append(struct.pack("<hhHHBI", ox, oy, w, h, frames, off))
        blobs.append(bytes(body))
        off += len(body)
    return struct.pack("<HI", count, off) + b"".join(heads) + b"".join(blobs)


def make_bin(rnd):
    b = bytearray(rnd.randrange(256) for _ in range(O.BIN_LENGTH))
    b[117] = rnd.randint(0, 5)
    for k in range(b[117]):
        struct.pack_into("<f", b, 118 + 4 * k, rnd.choice([0.0, 0.25, 0.5, 1.0, 0.125]))
    for k in range(len(O.ANIM_TYPES)):
        b[243 + k] = rnd.randint(1, 16)
    return bytes(b)


def build_reference(build):
    out = tempfile.mkdtemp()
    exe = os.path.join(out, "dekoder_referenz")
    src = os.path.join(ROOT, "engine", "src")
    inc = []
    for d in sorted(os.listdir(os.path.join(src, "fheroes2"))):
        if os.path.isdir(os.path.join(src, "fheroes2", d)):
            inc.append("-I" + os.path.join(src, "fheroes2", d))
    inc.append("-I" + os.path.join(src, "engine"))
    sdl_c = subprocess.check_output(["sdl2-config", "--cflags"], text=True).split()
    sdl_l = subprocess.check_output(["sdl2-config", "--libs"], text=True).split()
    objs = []
    for dp, _dn, fns in os.walk(os.path.join(build, "src", "fheroes2", "CMakeFiles", "fheroes2.dir")):
        objs += [os.path.join(dp, f) for f in fns if f.endswith(".o") and f != "fheroes2.cpp.o"]
    subprocess.check_call(["g++", "-std=c++17", "-O0", *inc, *sdl_c, "-c", os.path.join(ROOT, "tools", "engine_dump", "dekoder_referenz.cpp"),
                           "-o", exe + ".o"])
    subprocess.check_call(["g++", exe + ".o", *objs, os.path.join(build, "src", "engine", "libengine.a"),
                           os.path.join(build, "src", "thirdparty", "libsmacker.a"), *sdl_l, "-lSDL2_mixer", "-lSDL2_image", "-lz", "-o", exe])
    return exe


def main():
    build = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "build")
    exe = build_reference(os.path.abspath(build))
    rnd = random.Random(20261213)
    tmp = tempfile.mkdtemp()
    failures = 0
    sprites = 0
    for case in range(60):
        raw = make_icn(rnd, rnd.randint(1, 6))
        path = os.path.join(tmp, f"t{case}.icn")
        with open(path, "wb") as f:
            f.write(raw)
        ref = subprocess.check_output([exe, "icn", path], text=True).split("\n")
        mine = O.decode_icn(raw)
        for k, s in enumerate(mine):
            w, h, ox, oy = map(int, ref[3 * k].split())
            img = list(map(int, ref[3 * k + 1].split()))
            tr = list(map(int, ref[3 * k + 2].split()))
            sprites += 1
            ok = (w, h, ox, oy) == (s.w, s.h, s.ox, s.oy)
            # Bildindex zählt nur an deckenden Pixeln (die Engine lässt andere Stellen auf 0)
            ok = ok and tr == list(s.transform.reshape(-1))
            ok = ok and all(a == b for a, b, t in zip(img, s.index.reshape(-1), tr) if t == 0)
            if not ok:
                failures += 1
                print(f"FEHL ICN Fall {case}, Sprite {k}")
    bins = 0
    for case in range(40):
        raw = make_bin(rnd)
        path = os.path.join(tmp, f"t{case}.bin")
        with open(path, "wb") as f:
            f.write(raw)
        ref = dict()
        anims = {}
        for line in subprocess.check_output([exe, "bin", path], text=True).splitlines():
            parts = line.split()
            if parts[0] == "anim":
                anims[O.ANIM_TYPES[int(parts[1])]] = list(map(int, parts[2:]))
            else:
                ref[parts[0]] = parts[1:]
        d = O.read_bin(raw)
        bins += 1
        ok = tuple(map(int, ref["eye"])) == tuple(d["eye"])
        ok = ok and int(ref["idle_count"][0]) == d["idle_count"]
        ok = ok and [float(x) for x in ref["idle_priority"]] == [float(f"{x:.6g}") for x in d["idle_priority"]]
        ok = ok and int(ref["idle_delay"][0]) == d["idle_delay"]
        ok = ok and int(ref["move_speed"][0]) == d["move_speed"]
        ok = ok and int(ref["shoot_speed"][0]) == d["shoot_speed"]
        ok = ok and int(ref["flight_speed"][0]) == d["flight_speed"]
        ok = ok and tuple(map(int, ref["troop"])) == tuple(d["troop_count_offset"])
        ok = ok and anims == d["animations"]
        if not ok:
            failures += 1
            print(f"FEHL BIN Fall {case}")
    aggs = 0
    for case in range(10):
        names = sorted({"".join(rnd.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ_-0123456789") for _ in range(rnd.randint(3, 8))) + rnd.choice([".ICN", ".BIN", ".PAL"])
                        for _ in range(rnd.randint(2, 12))})
        blobs = [bytes(rnd.randrange(256) for _ in range(rnd.randint(0, 300))) for _ in names]
        table = b""
        off = 2 + 12 * len(names)
        for n, blob in zip(names, blobs):
            table += struct.pack("<III", P.agg_hash(n), off, len(blob))   # die Engine prüft den Namens-Hash
            off += len(blob)
        raw = struct.pack("<H", len(names)) + table + b"".join(blobs) + b"".join(n.encode().ljust(15, b"\0") for n in names)
        path = os.path.join(tmp, f"t{case}.agg")
        with open(path, "wb") as f:
            f.write(raw)
        mine = O.Agg(path)
        for n in names:
            res = subprocess.check_output([exe, "agg", path, n], text=True).split()
            if len(res) != 2:
                failures += 1
                print(f"FEHL AGG Fall {case}: Engine lehnt das Archiv ab ({' '.join(res)})")
                break
            size, sumv = res
            data = mine.read(n)
            h = 0
            for v in data:
                h = (h * 31 + v) & 0xFFFFFFFF
            aggs += 1
            if (int(size), int(sumv)) != (len(data), h):
                failures += 1
                print(f"FEHL AGG Fall {case}, {n}")
    print(f"{sprites} Sprites, {bins} Animationsdateien, {aggs} Archiveinträge verglichen: "
          + ("alles gleich" if failures == 0 else f"{failures} Abweichungen"))
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
