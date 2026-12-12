# Freusburg

Die Freusburg im Kreis Altenkirchen als neues, spielbares Volk für [fheroes2](https://github.com/ihhub/fheroes2),
die freie Neuauflage von Heroes of Might and Magic II – mit Stadt, Kreaturen, Gebäuden und Helden im Stil von
Heroes 2. Port der Heroes-3-Mod `freusburg-VCMI`.

**Stand 0.0.5 (12.12.2026):** Freusburg ist wählbar und spielbar, verhält sich aber noch wie der Ritter (Platzhalter).
Reihenfolge der Arbeit in `docs/ARBEITSPLAN.md`.

## Aufbau

| Ordner | Inhalt |
|---|---|
| `engine/` | fheroes2-Quellcode (GPL-2.0), Stand `engine/UPSTREAM_COMMIT`, mit unseren Änderungen |
| `art/` | Grafik-Quellen: Kreaturen, Stadt, Gebäude, Helden, Karte, Oberfläche |
| `tools/` | Werkzeuge (Palette, später Sprite- und Archiv-Bau) |
| `docs/` | Plan, Stufen, Stilrichtung |

## Bauen

```sh
cmake -S engine -B build -G Ninja -DCMAKE_BUILD_TYPE=Debug -DENABLE_IMAGE=ON
ninja -C build fheroes2
```

Benötigt SDL2, SDL2_mixer, SDL2_image und zlib. Windows x64: Workflow **Windows x64** im Actions-Tab starten.

Zum Spielen die eigene `HEROES2.AGG` (und optional `HEROES2X.AGG`) in den Ordner `data` legen.
Originaldaten von Heroes 2 sind nicht Teil dieses Repositorys.

## Palette

```sh
python3 tools/palette_tool.py extract PFAD/HEROES2.AGG      # einmalig, bleibt lokal
python3 tools/palette_tool.py quantize bild.png bild_h2.png --vorschau vorschau.png
```
