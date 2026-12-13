# Stilrichtung Heroes 2 – ENTWURF

> **Status: Entwurf, nicht abgenommen.** Seit dem 13.12.2026 an Originalen gemessen (Abschnitt 3); gilt erst nach
> Freigabe durch Gregor anhand der Studie am Grubenkobold (`docs/kreaturen/GRUBENKOBOLD.md`).

Die Motive (Wildschweine, Wappen mit drei Keilerköpfen, Burg über der Sieg, Kobolde, Geister, Drache mit blauen
Wächterflammen) kommen aus der VCMI-Mod und ihren abgenommenen Entwürfen. **Neu ist nur die Umsetzung**: Die
Bilder sollen zwischen den Originaleinheiten und -städten von Heroes 2 nicht auffallen.

## 1 · Technische Vorgaben (aus der Engine, nicht verhandelbar)

- Alle Bilder werden auf die **256-Farben-Palette** von Heroes 2 gerechnet. Die Palette stammt aus der eigenen
  `HEROES2.AGG` (`KB.PAL`) und wird nie ins Repository gelegt (lokal: `data/original/kb_palette.json`).
- **Farbwechsel-Bereiche** der Palette (Index 214–241: Wasser, Lava, Glut) nur dort verwenden, wo sich Farben
  bewegen sollen. Für normale Flächen sperren `tools/palette_tool.py` und `tools/h2_sprite.py` diese Indizes.
- Bildschirm 640 × 480; Stadtbildschirm **640 × 256**; Kampffeld-Sechseck 44 px breit.
- Schatten sind ein eigener halbdurchsichtiger Bildanteil (Transform-Ebene), keine gemalten Schwarzflächen.
  Gemessen: Die Bodenschatten der Kreaturen nutzen nur Transform-Stufe 2 (stärkstes Abdunkeln). In unseren
  RGBA-Einzelbildern steht dafür Alpha 128.

## 2 · Gestaltung

- **Größe:** Höhe und Breite jeder Einheit an Originalen **gleicher Stufe** messen, nicht schätzen. Stufe 1 ist
  59–68 px hoch (Abschnitt 3). 2-Feld-Einheiten neben Zentaur, Kavallerie, Einhorn; Drachen neben den
  Hexenmeister-Drachen. Die Sohlen des Standbilds stehen in Zeile −1 über dem Fußpunkt.
- **Umriss:** geschlossener, fast schwarzer Umriss (Variante B). Die H3-Regel „keine Konturlinien“ der VCMI-Mod gilt
  hier nicht: Bei allen gemessenen Originalen sind 80–100 % der Randpixel fast schwarz.
- **Schattierung und Pixelstruktur:** feine, gleichmäßige Farbrampen statt großer Flächen. Gleichfarbige Flächen sind
  bei den Originalen im Mittel nur 1,3–1,6 px groß (76–84 % Einzelpixel), weil jede Rundung in vielen kleinen
  Rampenschritten schattiert ist; Rauschen ist es nicht. Umsetzung: durchgehende Schattierung, auf die Rampen von
  KB.PAL gerechnet; kräftiges Hauptlicht, wenig Umgebungsverdeckung, kein Material-Rauschen; Stoff- und Fellstruktur
  des Modells an. Am Grubenkobold geprüft und verworfen: vier Tonstufen je Fläche (zu große Flächen, die frühere
  Annahme „größere Farbflächen mit wenigen Abstufungen“) und Tonstufen mit Struktur (Zahlen passen, wirkt verrauscht).
- **Farben:** 70–110 Farben je Bild; Helligkeit im Mittel 0,24–0,31, Kontrast 0,21–0,25. Bunte Einheiten haben
  eine Sättigung von 0,53–0,78, graue (Skelett, Zentaur) 0,22–0,23. KB.PAL kennt dunkle Töne nur als satte Rampen
  (je dunkler, desto satter) oder als Grau; gedeckte Brauntöne werden beim Umrechnen grau. `tools/h2_sprite.py`
  verstärkt deshalb die Farben vor dem Umrechnen, aber nur auf farbigen Flächen; weißes Hemd und Eisen bleiben neutral.
- **Licht:** Die Helligkeit nimmt bei den meisten Originalen nach oben zu; eine gemeinsame Seite (links oder
  rechts) gibt es nicht. Die Lichtrichtung der VCMI-Modelle bleibt; für Heroes 2 ist das Hauptlicht kräftiger und die
  Umgebungsverdeckung schwächer (`tools/h2_sprite.py`, `LIGHT`), damit die Formen hell und klar modelliert sind.
- **Bodenschatten:** jede Einheit hat einen. Er liegt hinter und um die Füße (Licht von vorn oben), kaum seitlich
  versetzt. Sichtbar (nicht von der Figur verdeckt) sind bei einfeldrigen Einheiten 59–214 Pixel, bei sieben von
  acht unter 140; beim zweifeldrigen Zentaur 295.
- **Blickwinkel:** fast seitlich. Im Vergleich stand der Grubenkobold mit Kamerahöhe 15° näher an den Originalen als
  mit den 24° der VCMI-Mod. Das ist eine Sichtprüfung, kein Messwert.
- **Animationen:** Bildzahl und Ablauf (Stehen, Laufen, Angriff oben/vorn/unten, Treffer, Tod, ggf. Schuss) an den
  Originalen derselben Bauart ausrichten; Zeitwerte aus den Originaldaten ablesen, nicht erfinden (Abschnitt 3).
- **Stadtbildschirm:** Panorama mit Vorder-, Mittel- und Hintergrund wie die Originalstädte, jedes Gebäude als eigenes
  Bild mit eigener Position, wenige Animationsbilder (Rauch, Wasserrad, Fahnen). Noch nicht gemessen.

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
