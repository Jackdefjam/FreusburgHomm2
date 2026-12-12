#!/usr/bin/env python3
"""Heroes-2-Palette: aus der eigenen HEROES2.AGG lesen und Bilder darauf rechnen.

Die Palette ist Teil der Originaldaten und bleibt lokal (data/original/, in .gitignore).

  palette_tool.py extract PFAD/HEROES2.AGG            -> data/original/kb_palette.json
  palette_tool.py quantize EINGABE.png AUSGABE.png     -> Palettenbild (8 Bit, Transparenz = Index 0)
      [--erlaube-farbwechsel]  Indizes 214-241 (Wasser/Lava/Glut) zulassen
      [--vorschau VORSCHAU.png] zusaetzlich RGB-Vorschau, 4-fach vergroessert
"""
import argparse
import json
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PALETTE_JSON = ROOT / "data" / "original" / "kb_palette.json"
CYCLING = set(range(214, 242))  # engine/src/engine/pal.cpp: 214+4, 218+4, 231+5, 238+4
AGG_NAME_SIZE = 15


def agg_hash(name: str) -> int:
    h = 0
    s = 0
    for c in reversed(name.upper().encode("ascii")):
        h = ((h << 5) + (h >> 25)) & 0xFFFFFFFF
        s = (s + c) & 0xFFFFFFFF
        h = (h + s + c) & 0xFFFFFFFF
    return h


def read_agg_entry(agg_path: Path, wanted: str) -> bytes:
    data = agg_path.read_bytes()
    count = struct.unpack_from("<H", data, 0)[0]
    names_start = len(data) - count * AGG_NAME_SIZE
    for i in range(count):
        raw = data[names_start + i * AGG_NAME_SIZE: names_start + (i + 1) * AGG_NAME_SIZE]
        name = raw.split(b"\0", 1)[0].decode("ascii", "replace")
        if name.upper() != wanted.upper():
            continue
        _h, offset, size = struct.unpack_from("<III", data, 2 + i * 12)
        return data[offset: offset + size]
    raise SystemExit(f"{wanted} nicht in {agg_path} gefunden")


def extract(agg: str) -> None:
    raw = read_agg_entry(Path(agg), "KB.PAL")
    if len(raw) != 768:
        raise SystemExit(f"KB.PAL hat {len(raw)} Bytes statt 768")
    # Werte liegen als 6-Bit-VGA-Farben (0-63) vor.
    pal = [[min(255, v * 4) for v in raw[i * 3: i * 3 + 3]] for i in range(256)]
    PALETTE_JSON.parent.mkdir(parents=True, exist_ok=True)
    PALETTE_JSON.write_text(json.dumps(pal))
    print(f"Palette gespeichert: {PALETTE_JSON} (nur lokal, nicht committen)")


def load_palette():
    if not PALETTE_JSON.exists():
        raise SystemExit("Palette fehlt. Zuerst: palette_tool.py extract PFAD/HEROES2.AGG")
    return json.loads(PALETTE_JSON.read_text())


def quantize(src: str, dst: str, allow_cycling: bool, preview: str | None) -> None:
    import numpy as np
    from PIL import Image

    pal = np.array(load_palette(), dtype=np.int32)
    usable = [i for i in range(1, 256) if allow_cycling or i not in CYCLING]
    cand = pal[usable]

    img = np.array(Image.open(src).convert("RGBA"), dtype=np.int32)
    rgb = img[..., :3].reshape(-1, 3)
    alpha = img[..., 3].reshape(-1)

    # Gewichtete Abstandsrechnung (Grün stärker, wie das Auge), blockweise gegen Speicherbedarf.
    w = np.array([2, 4, 3], dtype=np.int32)
    out = np.zeros(rgb.shape[0], dtype=np.uint8)
    for start in range(0, rgb.shape[0], 65536):
        block = rgb[start:start + 65536]
        d = (((block[:, None, :] - cand[None, :, :]) ** 2) * w).sum(axis=2)
        out[start:start + 65536] = np.array(usable, dtype=np.uint8)[d.argmin(axis=1)]
    out[alpha < 128] = 0
    out = out.reshape(img.shape[:2])

    flat = [c for rgbv in pal.tolist() for c in rgbv]
    res = Image.fromarray(out, mode="P")
    res.putpalette(flat)
    res.save(dst, transparency=0)
    print(f"{dst}: {len(np.unique(out))} Farben")

    if preview:
        prev = Image.fromarray(pal[out].astype(np.uint8), mode="RGB")
        prev = prev.resize((prev.width * 4, prev.height * 4), Image.NEAREST)
        prev.save(preview)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("extract")
    e.add_argument("agg")
    q = sub.add_parser("quantize")
    q.add_argument("src")
    q.add_argument("dst")
    q.add_argument("--erlaube-farbwechsel", action="store_true")
    q.add_argument("--vorschau")
    a = ap.parse_args()
    if a.cmd == "extract":
        extract(a.agg)
    else:
        quantize(a.src, a.dst, a.erlaube_farbwechsel, a.vorschau)
    return 0


if __name__ == "__main__":
    sys.exit(main())
