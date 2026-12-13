#!/usr/bin/env python3
"""Eigene Sprites als Heroes-2-Daten packen (Arbeitsplan C2, Vorstufe vom 13.12.2026).

Schreibt ein Archiv im AGG-Format mit ICN-Bildern und BIN-Animationsdaten, wie sie die Engine liest
(engine/image_tool.cpp: decodeICNSprite, agg/bin_info.cpp, engine/agg_file.cpp). Die Engine sucht das Archiv als
data/freusburg_test.agg; seine Einträge haben Vorrang vor den Originalen (freusburg/freusburg_assets.h).

Testarchiv: Der Grubenkobold ersetzt den Bauern (PEASANT.ICN, PEAS_FRM.BIN), bis die eigenen Kreaturen in der
Engine stehen (Arbeitsplan B2). Das Archiv enthält nur eigene Bilder; die Takt- und Positionswerte der BIN-Datei kommen
aus dem Original des Bauern (gleiche Bauart), wenn HEROES2.AGG angegeben ist. Ausgabe nach data/original/testkampf/
(nur lokal, *.agg steht in .gitignore).

  python3 tools/h2_archiv.py [PFAD/HEROES2.AGG]
  dann: FHEROES2_DATA=<Ordner mit data/HEROES2.AGG und data/freusburg_test.agg> fheroes2 --testkampf
"""
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import h2_original as O  # noqa: E402
import palette_tool as P  # noqa: E402

UNIT = ROOT / "art" / "kreaturen" / "grubenkobold"
OUT = ROOT / "data" / "original" / "testkampf"
ARCHIVE = "freusburg_test.agg"
ICN_NAME = "PEASANT.ICN"            # Testplatz: Bauer
BIN_NAME = "PEAS_FRM.BIN"
SHADOW_ALPHA = 128                  # tools/h2_sprite.py: Bodenschatten
SHADOW_TRANSFORM = 2                # stärkstes Abdunkeln, wie alle Originale
WALK_STEP = 44 / 8                  # tools/build_grubenkobold_h2.py: ein Feld je Laufzyklus

# Werte, wenn keine HEROES2.AGG angegeben ist: gemessen am Bauern (PEAS_FRM.BIN, docs/STIL_H2.md Abschnitt 3)
DEFAULT_TIMING = dict(move_speed=465, shoot_speed=850, flight_speed=0, idle_delay=5850, troop_count=(0, -3),
                      unused_idle_delay=750, byte0=1)


# ---------------------------------------------------------------------------------------------------------------------
def palette_lookup():
    pal = json.loads((ROOT / "data" / "original" / "kb_palette.json").read_text())
    table = {}
    for i, c in enumerate(pal):
        if 214 <= i <= 241:          # Farbwechsel-Bereich: nie für Kreaturen
            continue
        table.setdefault(tuple(c), i)
    return table


def encode_row(kinds, idx):
    """Eine Bildzeile: kinds je Pixel 'T' durchsichtig, 'S' Schatten, 'P' deckend (idx = Palettenindex)."""
    out = bytearray()
    w = len(kinds)
    # Durchsichtiges am Zeilenende entfällt (0x00 heißt: Rest der Zeile durchsichtig)
    end = w
    while end > 0 and kinds[end - 1] == "T":
        end -= 1
    x = 0
    while x < end:
        k = kinds[x]
        n = 1
        while x + n < end and kinds[x + n] == k:
            n += 1
        if k == "T":
            left = n
            while left > 0:
                m = min(left, 0x3F)
                out.append(0x80 + m)
                left -= m
        elif k == "S":
            left = n
            while left > 0:
                m = min(left, 255)
                tv = 0x40 | ((SHADOW_TRANSFORM - 2) << 2)
                if m <= 3:
                    out += bytes([0xC0, tv | m])
                else:
                    out += bytes([0xC0, tv, m])
                left -= m
        else:
            seg = idx[x:x + n]
            j = 0
            while j < n:
                # gleiche Farbe ab 3 Pixeln als Füllung, sonst einzeln
                r = 1
                while j + r < n and seg[j + r] == seg[j] and r < 255:
                    r += 1
                if r >= 3:
                    if r <= 0x3F:
                        out += bytes([0xC0 + r, seg[j]])
                    else:
                        out += bytes([0xC1, r, seg[j]])
                    j += r
                    continue
                # einzelne Pixel bis zur nächsten Füllung sammeln
                start = j
                while j < n and j - start < 0x7F:
                    r = 1
                    while j + r < n and seg[j + r] == seg[j]:
                        r += 1
                    if r >= 3:
                        break
                    j += 1
                out.append(j - start)
                out += bytes(seg[start:j])
        x += n
    out.append(0x00)
    return out


def encode_sprite(rgba, lookup):
    h, w = rgba.shape[:2]
    data = bytearray()
    for y in range(h):
        kinds, idx = [], []
        for x in range(w):
            r, g, b, a = (int(v) for v in rgba[y, x])
            if a == 0:
                kinds.append("T"); idx.append(0)
            elif a == SHADOW_ALPHA:
                kinds.append("S"); idx.append(0)
            elif a == 255:
                i = lookup.get((r, g, b))
                if i is None:
                    raise ValueError(f"Farbe {(r, g, b)} ist keine Farbe der Heroes-2-Palette")
                kinds.append("P"); idx.append(i)
            else:
                raise ValueError(f"Alpha {a} ist weder deckend, durchsichtig noch Schatten")
        data += encode_row(kinds, idx)
    data.append(0x80)
    return bytes(data)


def make_icn(frames, lookup):
    """frames: Liste (rgba, ox, oy). Aufbau wie readIcnFromAgg(): Anzahl, Gesamtgröße, Köpfe, Daten."""
    blobs = [encode_sprite(rgba, lookup) for rgba, _, _ in frames]
    head_size = 13 * len(frames)
    heads, off = [], head_size
    for (rgba, ox, oy), blob in zip(frames, blobs):
        h, w = rgba.shape[:2]
        heads.append(struct.pack("<hhHHBI", ox, oy, w, h, 0, off))
        off += len(blob)
    return struct.pack("<HI", len(frames), off) + b"".join(heads) + b"".join(blobs)


def make_bin(anim, walk_dx, eye, timing):
    b = bytearray(O.BIN_LENGTH)
    b[0] = timing["byte0"]
    struct.pack_into("<hh", b, 1, *eye)
    move_main = O.ANIM_TYPES.index("MOVE_MAIN")
    for k, dx in enumerate(walk_dx[:16]):
        struct.pack_into("<b", b, 5 + move_main * 16 + k, dx)
    idles = [name for name in ("IDLE1", "IDLE2", "IDLE3", "IDLE4", "IDLE5") if anim.get(name)]
    b[117] = len(idles)
    for k in range(len(idles)):
        struct.pack_into("<f", b, 118 + 4 * k, 1.0 / len(idles))
        struct.pack_into("<I", b, 138 + 4 * k, timing["unused_idle_delay"])
    struct.pack_into("<I", b, 158, timing["idle_delay"])
    struct.pack_into("<III", b, 162, timing["move_speed"], timing["shoot_speed"], timing["flight_speed"])
    struct.pack_into("<ii", b, 235, *timing["troop_count"])
    for k, name in enumerate(O.ANIM_TYPES):
        seq = anim.get(name, [])
        if len(seq) > 16:
            raise ValueError(f"{name}: {len(seq)} Bilder, höchstens 16")
        b[243 + k] = len(seq)
        b[277 + k * 16: 277 + k * 16 + len(seq)] = bytes(seq)
    return bytes(b)


def make_agg(entries):
    names = list(entries)
    table, blobs = b"", []
    off = 2 + 12 * len(names)
    for n in names:
        blob = entries[n]
        table += struct.pack("<III", P.agg_hash(n), off, len(blob))   # die Engine prüft den Namens-Hash
        blobs.append(blob)
        off += len(blob)
    return struct.pack("<H", len(names)) + table + b"".join(blobs) + b"".join(n.encode().ljust(15, b"\0") for n in names)


# ---------------------------------------------------------------------------------------------------------------------
def original_timing(agg_path):
    if not agg_path:
        return dict(DEFAULT_TIMING), "Standardwerte (gemessen am Bauern)"
    raw = O.read_any(O.open_archives(agg_path), BIN_NAME)
    t = dict(DEFAULT_TIMING)
    t["byte0"] = raw[0]
    t["move_speed"], t["shoot_speed"], t["flight_speed"] = struct.unpack_from("<III", raw, 162)
    t["idle_delay"] = struct.unpack_from("<I", raw, 158)[0]
    t["troop_count"] = struct.unpack_from("<ii", raw, 235)
    t["unused_idle_delay"] = struct.unpack_from("<I", raw, 138)[0]
    return t, f"Takt und Truppenzahl-Lage aus {BIN_NAME} der eigenen HEROES2.AGG"


def eye_position(frame1, tl, lookup):
    """Auge = das gelbe Pixel im Kopfbereich des Standbilds (tools/build_grubenkobold_h2.py stempelt es)."""
    rgba = frame1
    h = rgba.shape[0]
    best = None
    for y in range(int(h * 0.4)):
        for x in range(rgba.shape[1]):
            r, g, b, a = (int(v) for v in rgba[y, x])
            if a == 255 and r > 180 and g > 150 and b < 110 and r - b > 120:
                if best is None or x > best[0]:
                    best = (x, y)
    if best is None:
        return (0, -h * 3 // 4)
    return (tl[0] + best[0], tl[1] + best[1])


def main(argv):
    agg_path = argv[1] if len(argv) > 1 else None
    doc = json.loads((UNIT / "animation.json").read_text())
    lookup = palette_lookup()
    frames = []
    for b in sorted(doc["bilder"], key=lambda e: e["nr"]):
        rgba = np.array(Image.open(UNIT / b["datei"]).convert("RGBA"))
        frames.append((rgba, b["x"], b["y"]))
    icn = make_icn(frames, lookup)
    walk = doc["animationen"]["MOVE_MAIN"]
    walk_dx = [round(WALK_STEP * k) for k in range(len(walk))]
    timing, source = original_timing(agg_path)
    eye = eye_position(frames[1][0], (frames[1][1], frames[1][2]), lookup)
    binary = make_bin(doc["animationen"], walk_dx, eye, timing)
    archive = make_agg({ICN_NAME: icn, BIN_NAME: binary})

    # Gegenprobe mit dem eigenen Leser (gleiche Regeln wie die Engine)
    sprites = O.decode_icn(icn)
    assert len(sprites) == len(frames)
    pal = np.array(json.loads((ROOT / "data" / "original" / "kb_palette.json").read_text()), np.uint8)
    for (rgba, ox, oy), s in zip(frames, sprites):
        back = O.to_rgba(s, pal, shadow=True)
        assert (s.ox, s.oy, s.w, s.h) == (ox, oy, rgba.shape[1], rgba.shape[0])
        assert ((back[..., 3] == 255) == (rgba[..., 3] == 255)).all(), "deckende Pixel weichen ab"
        assert (back[..., :3][rgba[..., 3] == 255] == rgba[..., :3][rgba[..., 3] == 255]).all(), "Farben weichen ab"
        assert ((s.transform == SHADOW_TRANSFORM) == (rgba[..., 3] == SHADOW_ALPHA)).all(), "Schatten weicht ab"
    info = O.read_bin(binary)
    for name, seq in doc["animationen"].items():
        assert info["animations"][name] == seq, name

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / ARCHIVE).write_bytes(archive)
    print(f"{OUT / ARCHIVE}: {len(archive)} Byte; {ICN_NAME} {len(frames)} Bilder ({len(icn)} Byte), {BIN_NAME} "
          f"{len(binary)} Byte; Auge {eye}, Laufversatz {walk_dx}; {source}. Gegenprobe: alles gleich.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
