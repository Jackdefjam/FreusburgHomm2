# Stilrichtung Heroes 2

> **Grundlage ist Gregors Stilleitfaden vom 13.12.2026 (`docs/STILLEITFADEN_H2.md`).** Über ihn werden die grafischen
> Entscheidungen getroffen. Dieses Dokument hält fest, wie jede Regel umgesetzt wird, und wo die Messung an den
> Originalen (Abschnitt 3) abweicht. Erste Umsetzung: Grubenkobold (`docs/kreaturen/GRUBENKOBOLD.md`), Abnahme offen.

Die Motive (Wildschweine, Wappen mit drei Keilerköpfen, Burg über der Sieg, Kobolde, Geister, Drache mit blauen
Wächterflammen) kommen aus der VCMI-Mod und ihren abgenommenen Entwürfen. **Neu ist nur die Umsetzung**: Die
Bilder sollen zwischen den Originaleinheiten und -städten von Heroes 2 nicht auffallen.

## 1 · Technische Vorgaben (aus der Engine, nicht verhandelbar)

- Alle Bilder werden auf die **256-Farben-Palette** von Heroes 2 gerechnet. Die Palette stammt aus der eigenen
  `HEROES2.AGG` (`KB.PAL`) und wird nie ins Repository gelegt (lokal: `data/original/kb_palette.json`).
- **Farbwechsel-Bereiche** der Palette (Index 214–241: Wasser, Lava, Glut) nur dort verwenden, wo sich Farben
  bewegen sollen. Für normale Flächen sperren `tools/palette_tool.py` und `tools/h2_sprite.py` diese Indizes.
- Bildschirm 640 × 480; Stadtbildschirm **640 × 256**; Kampffeld-Sechseck 44 px breit (`Battle::Cell::widthPx`;
  `heightPx` 52 mit Überlappung).
- Schatten sind ein eigener halbdurchsichtiger Bildanteil (Transform-Ebene), keine gemalten Schwarzflächen.
  Gemessen: Die Bodenschatten der Kreaturen nutzen nur Transform-Stufe 2 (stärkstes Abdunkeln). In unseren
  RGBA-Einzelbildern steht dafür Alpha 128.

## 2 · Umsetzung des Stilleitfadens

Nummern wie im Leitfaden. „Messung“ bezieht sich auf Abschnitt 3; Werkzeug ist `tools/h2_sprite.py` mit dem
Bauskript der Einheit (für den Grubenkobold `tools/build_grubenkobold_h2.py`).

| Regel | Umsetzung | Messung an den Originalen |
|---|---|---|
| 1 Hohe Sättigung, Märchen-Kontrast | Farben vor dem Umrechnen kräftiger, nur auf farbigen Flächen (`SATURATION` 1,8); kräftiges Hauptlicht, wenig Umgebungsverdeckung (`LIGHT`) | bunte Einheiten Sättigung 0,53–0,78; KB.PAL hat dunkle Töne nur als satte Rampen oder als Grau |
| 1 Fraktions- und Upgrade-Codierung | Grundton Freusburg nach dem Wappen (VCMI-Mod, ART_DIRECTION §3a): Schwarz/Weiß dominant, Gold als Akzent, Rot sparsam. Upgrades durch Farbwechsel und Detail-Akzente (Goldhauer: Gold und Edelsteine) | – |
| 1 Begrenzte Farbrampen | nur Rampen der Heroes-2-Palette (Grau, Braun, Gelb, Rot, Orange, Grün, Blau, Violett, Türkis); Farbwechsel-Bereich gesperrt | – |
| 2 Geschlossene Außenlinie | 1 px, Schwarz | alle neun Originale: Umriss in Index 36 (Schwarz) |
| 2 Sel-Outlining innen | Innenlinien, wo ein Körperteil vor einem anderen liegt, als dunklerer Ton der Materialfarbe; innen nie Schwarz (Farbwert ≥ 0,08) | Bauer, Halbling und Zwerg setzen für tiefe Schatten ein sehr dunkles Violett (Index 151) statt Schwarz |
| 3 Licht von oben vorn, leicht seitlich | Lichtrichtung der Modelle (von links oben vorn) bleibt | Helligkeit nimmt bei den meisten Originalen nach oben zu; Seite uneinheitlich |
| 3 Glattes Shading, 3–5 Stufen je Material | durchgehende Schattierung ohne Rasterung, danach höchstens **5 Töne je Material**, über alle Bilder einer Einheit gleich (`MAX_STEPS`, `tone_groups`, `limit_steps`). Material im Sinne des Zeichners: Materialart des Modells und Farbfamilie seiner Grundfarbe (weißes Hemd und braune Hose sind beide Stoff, aber zwei Materialien) | **Abweichung:** Die Originale nutzen je Rampe deutlich mehr Töne (Bauer 26 Grau- und 23 Brauntöne, Ork 25 Braun- und 22 Grüntöne) und 72–110 Farben je Bild. Wir folgen dem Leitfaden (Grubenkobold: 37 Farben im Standbild, gleichfarbige Flächen 3,0 px statt 1,3–1,6 px); `MAX_STEPS` lässt sich lockern |
| 3 Harte Glanzlichter | einzelne weiße Pixel auf Eisen, hellgelbe auf Gold, an den örtlich hellsten Stellen | – |
| 3 Bodenschatten unter den Füßen | Transform-Stufe 2 (Alpha 128), steiles Licht von vorn oben: Schatten liegt unter und knapp hinter den Füßen | alle Originale Stufe 2; Schwerpunkt 21–26 px unter dem der Figur |
| 4 Kein Anti-Aliasing nach außen | harte Alpha, nur deckende und durchsichtige Pixel | – |
| 4 Lesbarkeit vor Realismus | Erkennungsmerkmale leicht vergrößert: Hackenkopf +12 %, Hauer +28 % (Modellvariante C2H2). Abspreizen der Waffe hieße abgenommene Posen ändern: offen, zur Abnahme | – |
| 4 Comic-hafte Proportionen | Kopf +5 %, Schnauze +8 %, Hände +19 %, Schultern +7 % (C2H2) | – |
| 5 Größe 1-Feld 35–55 × 45–75 px | Höhe wie die Originale gleicher Stufe | Stufe 1: 31–38 × 59–68 px |
| 5 Seitenansicht, leichte 3/4-Drehung | Kamera Drehung 30° (VCMI-Mod 38°), Höhe 15° | Sichtprüfung |
| 6 Frame-by-Frame | jedes Bild einzeln aus einer abgenommenen Pose gerechnet; die Engine rechnet keine Zwischenbilder | – |
| 6 Bildzahlen | Leerlauf 2–5, Laufen 6–8, Nahkampf 5–8 je Richtung, Treffer 2–3, Tod 4–6 | Originale: Laufen 7–8, Leerlauf 1–5 je Art, Treffer 2–4 + 1–3, Angriff 3–8 + 1–5, Tod 4–10 |
| 6 Smear-Frames | Abwärtsschwung und Treffer jeder Hiebrichtung: weiß-hellblaue Sichel, die der äußere Teil der führenden Waffenspitze überstrichen hat, nur in freien Pixeln | – |

Stadtbildschirm (noch nicht gemessen, vor E1): Panorama mit Vorder-, Mittel- und Hintergrund wie die Originalstädte,
jedes Gebäude als eigenes Bild mit eigener Position, wenige Animationsbilder (Rauch, Wasserrad, Fahnen).

Geprüft und verworfen (Grubenkobold, 12./13.12.2026): vier feste Tonstufen auf flachen Farben (zu große, stumpfe
Flächen), Tonstufen mit Stoffstruktur (verrauscht), feste Farbrampe je Grundfarbe mit fünf Stufen (flach, Fell und
Leder verschwimmen, Schnauze verliert das Rosa).

## 3 · Messwerte der Originale (13.12.2026)

Gemessen mit `tools/vergleich_original.py` an der eigenen `HEROES2.AGG`, jeweils am Standbild. Hier stehen nur Zahlen;
die Vergleichsbilder liegen nur lokal unter `data/original/vergleich/` und werden nie committet.

| Einheit | Höhe über dem Fuß | Breite | Farben | Helligkeit | Kontrast | Sättigung | Umriss-Helligkeit | Flächen Ø / Einzelpixel | Schatten |
|---|---|---|---|---|---|---|---|---|---|
| Bauer | 62 | 34 | 76 | 0,26 | 0,21 | 0,61 | 0,05 | 1,39 px / 80 % | 60 px |
| Kobold | 65 | 32 | 81 | 0,24 | 0,24 | 0,60 | 0,03 | 1,35 px / 80 % | 103 px |
| Fee | 64 | 31 | 88 | 0,31 | 0,25 | 0,78 | 0,07 | 1,37 px / 80 % | 135 px |
| Zentaur | 64 | 57 | 81 | 0,22 | 0,22 | 0,22 | 0,08 | 1,60 px / 76 % | 295 px |
| Halbling | 59 | 33 | 72 | 0,31 | 0,22 | 0,72 | 0,02 | 1,44 px / 77 % | 59 px |
| Skelett | 68 | 38 | 86 | 0,39 | 0,34 | 0,23 | 0,05 | 1,28 px / 83 % | 214 px |
| Bogenschütze (2) | 64 | 32 | 98 | 0,26 | 0,22 | 0,74 | 0,10 | 1,34 px / 83 % | 94 px |
| Zwerg (2) | 62 | 37 | 89 | 0,23 | 0,25 | 0,53 | 0,02 | 1,50 px / 78 % | 63 px |
| Ork (2) | 66 | 36 | 110 | 0,27 | 0,23 | 0,72 | 0,02 | 1,38 px / 84 % | 91 px |

Helligkeit und Kontrast: Mittelwert und Streuung der Luma (0–1) über alle deckenden Pixel. Umriss: mittlere
Helligkeit der Randpixel. Flächen: zusammenhängende gleichfarbige Pixel (4er-Nachbarschaft). Schatten: Pixel mit
Transform-Stufe 2; ihr Schwerpunkt liegt 21–26 px unter dem Schwerpunkt der Figur und seitlich −3 bis +8 px daneben.

Animationsdaten (aus den BIN-Dateien der Engine-Zuordnung, `data/engine/kreaturen_dateien.csv`):

| Einheit | Laufen | Leerlauf (Arten: Bilder) | Treffer | Angriff vorn | Tod | Laufgeschwindigkeit | Leerlauf-Pause |
|---|---|---|---|---|---|---|---|
| Bauer | 8 | 3: 1/1/1 | 3 + 1 | 7 + 2 | 7 | 465 | 5850 |
| Kobold | 7 (+ Start, Stopp) | 3: 3/3/2 | 2 + 1 | 5 + 2 | 5 | 418 | 3600 |
| Fee | 4 (+ 2 Start, 3 Stopp) | 3: 4/5/4 | 2 + 1 | 4 + 3 | 6 | 351 | 9000 |
| Halbling | 8 | 3: 1/1/1 | 4 + 2 | 3 + 1 | 4 | 465 | 9000 |
| Skelett | 7 (+ 2 Start, Stopp) | 2: 3/2 | 3 + 2 | 5 + 2 | 10 | 465 | 8100 |
| Zwerg | 8 | 3: 5/1/3 | 4 + 2 | 5 + 5 | 8 | 697 | 9000 |

Laufgeschwindigkeit und Leerlauf-Pause sind die Rohwerte der BIN-Dateien (Byte 162 und 158, `agg/bin_info.cpp`);
sie werden beim Einbau (C2) für eigene Einheiten aus den Originalen gleicher Bauart übernommen.

## 4 · Arbeitsweise

1. Messen: Größen, Farbbereiche und Bildzahlen an Originalen (nur lokal, Vergleichsbilder nie committen).
2. Studie neben Originalen, vergrößert und in Spielgröße; Messwerte der eigenen Figur gegen Abschnitt 3.
3. Abnahme durch Gregor („passt“-Liste), erst dann vollständige Animationsreihen.
4. Einbau, Spieltest, Bericht getrennt nach technischem Test und Spieltest.
