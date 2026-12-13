#!/usr/bin/env python3
"""Heroes-2-Originaldaten lesen (NUR LOKAL, Arbeitsplan C1): AGG-Archiv, Palette, ICN-Sprites, BIN-Animationsdaten.

Die Formate folgen fheroes2 (engine/agg_file.cpp, engine/image_tool.cpp: decodeICNSprite, agg/bin_info.cpp).
Originaldaten und alles daraus Gewonnene bleiben unter data/original/ (in .gitignore) und kommen nie ins Repository.

  h2_original.py liste PFAD/HEROES2.AGG [MUSTER]       Einträge im Archiv
  h2_original.py export PFAD/HEROES2.AGG DATEI.ICN     Sprites als PNG nach data/original/icn/DATEI/
"""
import struct
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
LOCAL = ROOT / "data" / "original"
AGG_NAME_SIZE = 15

# MonsterAnimInfo::ANIM_TYPE (agg/bin_info.h), Reihenfolge wie in der BIN-Datei
ANIM_TYPES = ["MOVE_START", "MOVE_TILE_START", "MOVE_MAIN", "MOVE_TILE_END", "MOVE_STOP", "MOVE_ONE", "TEMPORARY", "STATIC",
              "IDLE1", "IDLE2", "IDLE3", "IDLE4", "IDLE5", "DEATH", "WINCE_UP", "WINCE_END", "ATTACK1", "ATTACK1_END",
              "DOUBLEHEX1", "DOUBLEHEX1_END", "ATTACK2", "ATTACK2_END", "DOUBLEHEX2", "DOUBLEHEX2_END", "ATTACK3",
              "ATTACK3_END", "DOUBLEHEX3", "DOUBLEHEX3_END", "SHOOT1", "SHOOT1_END", "SHOOT2", "SHOOT2_END", "SHOOT3",
              "SHOOT3_END"]
BIN_LENGTH = 821

# Transform-Ebene (decodeICNSprite): 0 deckend, 1 durchsichtig, 2 (stark) … 5 (schwach) abdunkeln, 6 … 10 aufhellen
TRANSPARENT = 1


class Agg:
    """AGG-Archiv: 16-Bit-Anzahl, je Eintrag (Hash, Versatz, Größe) als 32 Bit, Dateinamen zu je 15 Byte am Ende."""

    def __init__(self, path):
        self.path = Path(path)
        self.data = self.path.read_bytes()
        count = struct.unpack_from("<H", self.data, 0)[0]
        names_start = len(self.data) - count * AGG_NAME_SIZE
        self.entries = {}
        for i in range(count):
            raw = self.data[names_start + i * AGG_NAME_SIZE: names_start + (i + 1) * AGG_NAME_SIZE]
            name = raw.split(b"\0", 1)[0].decode("ascii", "replace").upper()
            _h, offset, size = struct.unpack_from("<III", self.data, 2 + i * 12)
            self.entries[name] = (offset, size)

    def names(self):
        return sorted(self.entries)

    def __contains__(self, name):
        return name.upper() in self.entries

    def read(self, name):
        offset, size = self.entries[name.upper()]
        return self.data[offset: offset + size]


def open_archives(*paths):
    """Wie die Engine: HEROES2X.AGG (Erweiterung) vor HEROES2.AGG, wenn beide angegeben sind."""
    return [Agg(p) for p in paths if p and Path(p).exists()]


def read_any(archives, name):
    for a in archives:
        if name in a:
            return a.read(name)
    raise KeyError(name)


def palette(archives):
    raw = read_any(archives, "KB.PAL")
    if len(raw) != 768:
        raise ValueError(f"KB.PAL hat {len(raw)} Byte statt 768")
    return np.array([[min(255, v * 4) for v in raw[i * 3: i * 3 + 3]] for i in range(256)], np.uint8)


class Sprite:
    def __init__(self, w, h, ox, oy):
        self.w, self.h, self.ox, self.oy = w, h, ox, oy
        self.index = np.zeros((h, w), np.uint8)
        self.transform = np.full((h, w), TRANSPARENT, np.uint8)

    @property
    def opaque(self):
        return self.transform == 0

    @property
    def shadow(self):
        return (self.transform >= 2) & (self.transform <= 5)


def _decode(data, w, h, ox, oy, frames):
    """Nachbau von fheroes2::decodeICNSprite (engine/image_tool.cpp)."""
    s = Sprite(w, h, ox, oy)
    img = s.index.reshape(-1)
    tr = s.transform.reshape(-1)
    row = 0
    x = 0
    i = 0
    n = len(data)
    mono = bool(frames & 0x20)

    def put(count, value=None):
        nonlocal x
        a = row * w + x
        b = a + count
        if value is not None:
            img[a:b] = value
        tr[a:b] = 0
        x += count

    while i < n:
        c = data[i]
        if mono:
            if c == 0:
                row += 1
                x = 0
                i += 1
            elif c < 0x80:
                put(c)
                i += 1
            elif c == 0x80:
                break
            else:
                x += c - 0x80
                i += 1
            continue
        if c == 0:
            row += 1
            x = 0
            i += 1
        elif c < 0x80:
            i += 1
            if i + c > n:
                break
            a = row * w + x
            img[a:a + c] = np.frombuffer(data[i:i + c], np.uint8)
            tr[a:a + c] = 0
            i += c
            x += c
        elif c == 0x80:
            break
        elif c < 0xC0:
            x += c - 0x80
            i += 1
        elif c == 0xC0:
            i += 1
            tv = data[i]
            cnt = tv & 0x03
            if cnt == 0:
                i += 1
                cnt = data[i]
            if tv & 0x40:
                t = ((tv & 0x3C) >> 2) + 2
                if t < 16:
                    a = row * w + x
                    tr[a:a + cnt] = t
            x += cnt
            i += 1
        else:
            if c == 0xC1:
                i += 1
                cnt = data[i]
            else:
                cnt = c - 0xC0
            i += 1
            put(cnt, data[i])
            i += 1
    return s


def decode_icn(raw):
    """Alle Sprites einer ICN-Datei: 16-Bit-Anzahl, 32-Bit-Gesamtgröße, je Sprite 13 Byte Kopf, dann Daten."""
    count, total = struct.unpack_from("<HI", raw, 0)
    heads = []
    for k in range(count):
        ox, oy, w, h, frames, off = struct.unpack_from("<hhHHBI", raw, 6 + k * 13)
        heads.append((ox, oy, w, h, frames, off))
    out = []
    base = 6
    for k, (ox, oy, w, h, frames, off) in enumerate(heads):
        end = heads[k + 1][5] if k + 1 < count else total
        out.append(_decode(raw[base + off: base + end], w, h, ox, oy, frames))
    return out


def read_bin(raw):
    """Animationsdaten einer Kreatur (agg/bin_info.cpp, ohne die kreaturspezifischen Korrekturen der Engine)."""
    if len(raw) != BIN_LENGTH:
        raise ValueError(f"BIN hat {len(raw)} Byte statt {BIN_LENGTH}")
    d = {}
    d["eye"] = struct.unpack_from("<hh", raw, 1)
    d["frame_x_offset"] = [list(struct.unpack_from("<16b", raw, 5 + m * 16)) for m in range(7)]
    idle = min(raw[117], 5)
    d["idle_count"] = idle
    d["idle_priority"] = list(struct.unpack_from(f"<{idle}f", raw, 118)) if idle else []
    d["idle_delay"] = struct.unpack_from("<I", raw, 158)[0]
    d["move_speed"], d["shoot_speed"], d["flight_speed"] = struct.unpack_from("<III", raw, 162)
    d["troop_count_offset"] = struct.unpack_from("<ii", raw, 235)
    anims = {}
    for k, name in enumerate(ANIM_TYPES):
        cnt = min(raw[243 + k], 16)
        anims[name] = list(raw[277 + k * 16: 277 + k * 16 + cnt])
    d["animations"] = anims
    return d


def to_rgba(sprite, pal, shadow=True):
    """RGBA zur Ansicht: deckende Pixel aus der Palette, Schatten als halbdurchsichtiges Schwarz (Stärke 2 … 5)."""
    out = np.zeros((sprite.h, sprite.w, 4), np.uint8)
    op = sprite.opaque
    out[op, :3] = pal[sprite.index[op]]
    out[op, 3] = 255
    if shadow:
        for t, a in ((2, 150), (3, 120), (4, 90), (5, 60)):
            sel = sprite.transform == t
            out[sel] = (0, 0, 0, a)
    return out


def creature_files():
    """Dateinamen je Kreatur aus der Engine (data/engine/kreaturen_dateien.csv)."""
    import csv
    rows = {}
    with open(ROOT / "data" / "engine" / "kreaturen_dateien.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter=";"):
            rows[r["name"]] = r
    return rows


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 1
    cmd, agg = sys.argv[1], Agg(sys.argv[2])
    if cmd == "liste":
        pat = sys.argv[3].upper() if len(sys.argv) > 3 else ""
        for n in agg.names():
            if pat in n:
                print(n, agg.entries[n][1])
    elif cmd == "export":
        from PIL import Image
        name = sys.argv[3].upper()
        pal = palette([agg])
        out = LOCAL / "icn" / Path(name).stem
        out.mkdir(parents=True, exist_ok=True)
        for k, s in enumerate(decode_icn(agg.read(name))):
            Image.fromarray(to_rgba(s, pal)).save(out / f"{k:03d}.png")
        print(f"{name}: nach {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
