# Grubenkobold im Heroes-2-Stil (Stufe 1)

**Status: STUDIE vom 12.12.2026, am 13.12.2026 an den Heroes-2-Originalen eingestellt; nicht eingebaut. Abnahme
durch Gregor offen (★).** Auf Gregors Wunsch vor den Schritten B2–C2 des Arbeitsplans vorgezogen.

| Datei | Inhalt |
|---|---|
| `art/kreaturen/grubenkobold/stil_vorher_nachher.png` | Standbild vom 12.12. neben der eingestellten Fassung, 5-fach und in Spielgröße, mit den Messwerten gegen die Originale (nur Zahlen, keine Originalgrafik) |
| `art/kreaturen/grubenkobold/sprite_tabelle.png` | Sprite-Tabelle: 34 Bilder in Gruppen, 3-fach, mit Boden, Fußpunkt, Laufversatz und Animationsabfolge |
| `art/kreaturen/grubenkobold/vorschau.gif` | Vorschau: Stehen, Schnuppern, Laufen über zwei Felder, drei Hiebe, Treffer, Tod |
| `art/kreaturen/grubenkobold/bilder/00–34.png` | Einzelbilder in Spielgröße, zugeschnitten; Alpha 255 = Figur, Alpha 128 = Bodenschatten |
| `art/kreaturen/grubenkobold/animation.json` | Bildliste mit Versatz zum Fußpunkt und Animationsabfolge (Grundlage für den Einbau) |
| `art/kreaturen/grubenkobold/studie_stil_abc.png` | Stilstudie A/B/C vom 12.12.2026 (Stand vor der Messung, bleibt zum Nachvollziehen) |

Bauen: `python3 tools/build_grubenkobold_h2.py` (etwa 13 Minuten; `--studie` nur das Vorher/nachher-Bild,
`--nur-vorschau` Tabelle und Vorschau aus den gespeicherten Einzelbildern). Die Heroes-2-Palette liest das Skript aus
`data/original/kb_palette.json` (nur lokal, anlegen mit `python3 tools/palette_tool.py extract PFAD/HEROES2.AGG`);
fehlt sie, nimmt es eine Arbeitspalette je Material.

## Grundlage

Figur und Bewegungen sind die **abgenommenen Entwürfe der VCMI-Mod** (Hauerling C2, Abnahmen 25./26.10.2026:
Stand, Mouse-over, Laufen, Überkopfhieb, Treffer, Tod mit fliegendem Helm; `freusburg-VCMI/docs/KALIBRIERUNG_STUFE1_GRUBENKOBOLD.md`).
Das Modell ist nach `tools/modell/` übernommen (Stand `freusburg-VCMI` a9a70ef, eigene Arbeit). Neu sind nur Darstellung,
Bildzahl und Aufbau; Motiv, Farben der Kleidung und Bewegungen sind unverändert.

## Was die Darstellung zu Heroes 2 macht (`tools/h2_sprite.py`)

- direkt in Spielgröße gerechnet, keine Verkleinerung eines großen Bildes; harte Pixelkanten
- durchgehende Schattierung (Mittel der Unterabtastungen je Pixel), auf die Farbrampen der Heroes-2-Palette gerechnet:
  feine, gleichmäßige Rampen wie bei den Originalen
- Licht für Heroes 2: kräftiges Hauptlicht, wenig Umgebungsverdeckung, kein Material-Rauschen; Stoff- und
  Fellstruktur des Modells an
- kräftigere Farben nur auf farbigen Flächen, weißes Hemd und Eisen bleiben neutral
- Kerzenflamme bleibt Licht; das zum Betrachter gewandte Auge ist ein gelbes Pixel (Heroes-2-Regel „ein Pixel“)
- fast schwarzer, geschlossener Umriss (Variante B); Innenlinien nur, wo ein Körperteil vor einem anderen liegt
- Heroes-2-Palette KB.PAL, Farbwechsel-Bereich 214–241 gesperrt
- Bodenschatten wie bei den Originalen: Licht von vorn oben, der Schatten liegt hinter und um die Füße; im Bild als
  Alpha 128 (wird beim Einbau Transform-Stufe 2, das stärkste Abdunkeln der Engine)
- Kamera 15° statt 24° (fast seitlich wie die Originale), Zoom 1,27 = 60 px über dem Fuß

## Bildliste

| Bild | Gruppe | Inhalt | Pose aus der VCMI-Mod |
|---|---|---|---|
| 0 | – | leer (wie im Original) | – |
| 1 | Stehen | Standbild | Ruhepose |
| 2–4 | Schnuppern | hebt die Schnauze, schnuppert, nickt | Mouse-over, Bild 3/5/7 von 10 |
| 5–12 | Laufen | 8 Schritte über ein Feld (Versatz siehe `animation.json`) | Laufen, alle 8 Bilder |
| 13–15 | Treffer | zuckt zurück, ganz zurück, fängt sich | Treffer, **um 60 % verstärkt** |
| 16–18 | Ausholen | Hacke heben, senkrecht, über dem Kopf | Überkopfhieb Bild 3–5 von 12 (alle Richtungen gleich) |
| 19–21 | Hieb oben | Abwärtsschwung, Treffer, Nachschwung | Hieb oben Bild 7–9 |
| 22–24 | Hieb vorn | Abwärtsschwung, Treffer, Nachschwung | Hieb vorn Bild 7–9 |
| 25–26 | Hieb unten | Abwärtsschwung, Treffer (Nachschwung = Bild 24) | Hieb unten Bild 7–8 |
| 27–28 | Zurücknehmen | zurück in den Stand (alle Richtungen) | Überkopfhieb Bild 10–11 |
| 29–34 | Tod | taumelt, Helm fliegt los und Kerze erlischt, kippt, fällt, schlägt auf, liegt mit dem Helm auf der Schnauze | Tod Bild 2, 4–7, 9 von 9 |

Standbild 39 × 60 px (ohne Schatten), 109 Farben der Heroes-2-Palette in allen Bildern. Die Bildzahlen liegen in den Spannen der
Originale (`docs/STIL_H2.md` Abschnitt 3): Laufen 7–8, Treffer 2–4 + 1–3, Angriff je Richtung 3–8 + 1–5, Tod 4–10.

## Animationsabfolge (Animationsarten der Engine, `agg/bin_info.h`)

| Animationsart | Bilder | Bedeutung |
|---|---|---|
| STATIC | 1 | Stehen |
| IDLE1 | 2 3 4 3 2 | Leerlauf: Schnuppern (die Engine spielt Leerlauf gelegentlich, zufällig) |
| MOVE_MAIN | 5–12 | Laufen, je Feld ein Zyklus |
| MOVE_ONE | 5–12 | Laufen über genau ein Feld |
| WINCE_UP / WINCE_END | 13 14 / 15 | Treffer |
| ATTACK1 / ATTACK1_END | 16 17 18 19 20 / 21 27 28 | Angriff nach oben |
| ATTACK2 / ATTACK2_END | 16 17 18 22 23 / 24 27 28 | Angriff nach vorn |
| ATTACK3 / ATTACK3_END | 16 17 18 25 26 / 24 27 28 | Angriff nach unten |
| DEATH | 29–34 | Tod; das letzte Bild bleibt als liegender Körper |

Treffer im Ziel ist jeweils das letzte Bild von ATTACKn (20, 23, 26).

## Laufen wie in Heroes 2

Die Engine verschiebt laufende Einheiten nicht (`battle_interface.cpp`: der Versatz muss im Bild selbst stecken).
Die acht Laufbilder wandern deshalb selbst um ein Feld (44 px, `Battle::Cell::widthPx`) nach vorn; danach steht die
Einheit im nächsten Feld. Der Schritt ist auf den neuen Zoom umgerechnet, damit der Standfuß am Boden stehen bleibt.
Nachgemessen an den fertigen Bildern: Bodenkontakt in Bild 5 bei x −2…5 und in Bild 6 bei −1…6, in Bild 9 bei 20…27
und in Bild 10 bei 21…28 (je 1 px Rutschen). Dazwischen liegen die abgenommenen kleinen Hüpfer.

## Vergleich mit den Originalen (Gregors Auftrag 13.12.2026)

Gemessen mit `tools/vergleich_original.py` an Bauer, Kobold, Fee, Zentaur, Halbling, Skelett (Stufe 1) sowie
Bogenschütze, Zwerg und Ork; alle Zahlen in `docs/STIL_H2.md` Abschnitt 3. Die Vergleichsbilder mit Originalgrafik
liegen nur lokal unter `data/original/vergleich/`.

| Messwert (Standbild) | Originale Stufe 1 | Grubenkobold 12.12. | Grubenkobold 13.12. |
|---|---|---|---|
| Höhe über dem Fuß | 59–68 px | 48 px | 60 px |
| Farben im Bild | 72–88 (alle 72–110) | 57 | 94 |
| Helligkeit | 0,22–0,39 | 0,32 | 0,29 |
| Kontrast | 0,21–0,34 | 0,21 | 0,22 |
| Sättigung | 0,22–0,78 | 0,39 | 0,46 |
| Umriss-Helligkeit | 0,02–0,08 | 0,10 | 0,08 |
| gleichfarbige Flächen Ø / Einzelpixel | 1,28–1,6 px / 76–83 % | 2,08 px / 65 % | 1,56 px / 71 % |
| Bodenschatten | 59–295 px | keiner | 170 px |

Was sich daraus ergab:

- **Größe:** Mit 48 px war der Grubenkobold deutlich kleiner als jede Originaleinheit seiner Stufe (die kleinste,
  der Halbling, hat 59 px). Mit 60 px steht er jetzt am unteren Rand, so groß wie der Halbling: weiterhin der
  Kleine, aber nicht mehr fremd. Weicht vom Arbeitswert „klein wie der Imp“ ab, deshalb zur Abnahme.
- **Schattierung:** Die Originale sind in feinen, gleichmäßigen Rampen schattiert (gleichfarbige Flächen im Mittel
  1,3–1,6 px). Die vier Tonstufen vom 12.12. ergaben zu große Flächen. Ein Zwischenstand mit Tonstufen und
  Stoffstruktur traf die Zahlen (1,45 px, 77 % Einzelpixel), wirkte nah am Original aber verrauscht und dunkel.
  Gewählt: durchgehende Schattierung mit kräftigem Hauptlicht, auf die Rampen der Heroes-2-Palette gerechnet. Sie ist
  etwas glatter als die Originale (71 % statt 76–84 % Einzelpixel), steht in Spielgröße aber am besten dazwischen.
- **Umriss:** Bei allen Originalen ist der Rand fast schwarz (80–100 % der Randpixel). Variante C (ohne Umriss)
  entfällt deshalb; Variante B hat jetzt einen fast schwarzen statt eines braunen Umrisses.
- **Bodenschatten:** Jede Originaleinheit hat einen, als Transform-Stufe 2, hinter und um die Füße. Der Grubenkobold
  hat jetzt denselben Aufbau. Mit 170 px ist er größer als bei den meisten einfeldrigen Originalen (59–135 px, Skelett
  214 px), weil der Grubenkobold breitbeinig steht und die Hacke hält; über die Lichtrichtung ließe er sich verkleinern.
- **Blickwinkel:** Die Originale sind fast von der Seite gesehen; mit 15° statt 24° Kamerahöhe passt der Grubenkobold
  sichtbar besser dazwischen (Sichtprüfung, kein Messwert).
- **Farben:** Die Heroes-2-Palette kennt dunkle Töne nur als satte Rampen oder als Grau. Die gedeckten Brauntöne der
  VCMI-Fassung werden deshalb vor dem Umrechnen kräftiger, sonst würden Fell und Leder grau. Die Sättigung liegt mit
  0,46 zwischen den grauen (Skelett, Zentaur 0,22–0,23) und den bunten Einheiten (0,53–0,78), weil weißes Hemd,
  Eisenhelm und Hacke neutral sind. Das ist Motiv, keine Stilfrage; deshalb nicht verändert.
- **Animationen:** Bildzahlen und Aufbau liegen in den Spannen der Originale; keine Änderung nötig.

## Noch offen (beim Einbau, C2)

- **Takt:** Die Vorschau läuft mit 110 ms je Bild, nur zur Ansicht. Laufgeschwindigkeit und Leerlauf-Pause werden aus
  einem Original gleicher Bauart übernommen (Bauer und Halbling: 465 / 5850 bzw. 9000; Kobold: 418 / 3600).
- **Augenpunkt und Lage der Truppenzahl:** gehören in die Animationsdaten, werden beim Einbau gesetzt.
- **Schatten im Archiv:** Alpha 128 wird beim Schreiben der Bilddatei zu Transform-Stufe 2.

## Zur Abnahme

1. **Größe 60 px** (wie der Halbling, untere Grenze der Stufe 1) statt 48 px: passt die Wirkung?
2. **Kamera 15°** statt 24° der VCMI-Mod: passt der Blickwinkel?
3. **Schattierung, Farben, fast schwarzer Umriss, Bodenschatten** (Variante B, eingestellt an den Originalen): passt der Stil?
4. Bildgruppen segmentweise („passt“-Liste): Stehen/Schnuppern, Laufen, Treffer, Ausholen, Hieb oben/vorn/unten,
   Zurücknehmen, Tod.
