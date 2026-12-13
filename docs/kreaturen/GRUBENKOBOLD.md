# Grubenkobold im Heroes-2-Stil (Stufe 1)

**Status: STUDIE, gestaltet nach Gregors Stilleitfaden vom 13.12.2026 (`docs/STILLEITFADEN_H2.md`); nicht eingebaut.
Abnahme durch Gregor offen (★).** Verlauf: 12.12. erste Studie (0.0.7); 13.12. an den Originalen eingestellt (0.0.9);
13.12. nach dem Stilleitfaden (0.0.10). Auf Gregors Wunsch vor den Schritten B2–C2 des Arbeitsplans vorgezogen.

| Datei | Inhalt |
|---|---|
| `art/kreaturen/grubenkobold/stil_vorher_nachher.png` | Standbild vom 12.12. neben der Fassung nach dem Leitfaden, 5-fach und in Spielgröße, mit den Messwerten gegen die Originale (nur Zahlen, keine Originalgrafik) |
| `art/kreaturen/grubenkobold/sprite_tabelle.png` | Sprite-Tabelle: 34 Bilder in Gruppen, 3-fach, mit Boden, Fußpunkt, Laufversatz und Animationsabfolge |
| `art/kreaturen/grubenkobold/vorschau.gif` | Vorschau: Stehen, Schnuppern, Laufen über zwei Felder, drei Hiebe, Treffer, Tod |
| `art/kreaturen/grubenkobold/bilder/00–34.png` | Einzelbilder in Spielgröße, zugeschnitten; Alpha 255 = Figur, Alpha 128 = Bodenschatten |
| `art/kreaturen/grubenkobold/animation.json` | Bildliste mit Versatz zum Fußpunkt und Animationsabfolge (Grundlage für den Einbau) |
| `art/kreaturen/grubenkobold/studie_stil_abc.png` | Stilstudie A/B/C vom 12.12.2026 (bleibt zum Nachvollziehen) |

Bauen: `python3 tools/build_grubenkobold_h2.py` (etwa 16 Minuten; `--studie` nur das Vorher/nachher-Bild,
`--nur-vorschau` Tabelle und Vorschau aus den gespeicherten Einzelbildern). Die Heroes-2-Palette liest das Skript aus
`data/original/kb_palette.json` (nur lokal, anlegen mit `python3 tools/palette_tool.py extract PFAD/HEROES2.AGG`);
fehlt sie, nimmt es eine Arbeitspalette je Material und lässt die Stufengrenze weg.

## Grundlage

Figur und Bewegungen sind die **abgenommenen Entwürfe der VCMI-Mod** (Hauerling C2, Abnahmen 25./26.10.2026:
Stand, Mouse-over, Laufen, Überkopfhieb, Treffer, Tod mit fliegendem Helm; `freusburg-VCMI/docs/KALIBRIERUNG_STUFE1_GRUBENKOBOLD.md`).
Das Modell ist nach `tools/modell/` übernommen (Stand `freusburg-VCMI` a9a70ef, eigene Arbeit). Neu sind Darstellung,
Bildzahl und Aufbau sowie nach dem Leitfaden leicht vergrößerte Erkennungsmerkmale (Modellvariante C2H2). Motiv,
Farben der Kleidung und Bewegungen sind unverändert.

## Umsetzung des Stilleitfadens

Regel für Regel mit Messbefund an den Originalen: `docs/STIL_H2.md` Abschnitt 2. Am Grubenkobold:

- **Farbe:** Heroes-2-Palette, Farbwechsel-Bereich gesperrt; kräftigere Farben auf farbigen Flächen, weißes Hemd und
  Eisen bleiben neutral. Die Fraktionsfarben passen schon: weißes Hemd, Eisenhelm, Goldbeschläge, Rot nur an den
  Hosenträgern.
- **Konturen:** geschlossener Umriss, 1 px Schwarz. Innen keine schwarzen Linien: Wo ein Körperteil vor einem anderen
  liegt, trennt ein dunklerer Ton derselben Materialfarbe (Sel-Outlining).
- **Schattierung:** durchgehend gerechnet, ohne Rasterung, dann **höchstens 5 Töne je Material**, in allen 34 Bildern
  dieselben (sonst flackern die Farben). Material heißt hier: Materialart des Modells und Farbfamilie seiner Grundfarbe,
  z. B. Fell, weißes Hemd, braune Hose, Leder, rote Hosenträger, Eisen, Gold, Holz.
- **Glanzlichter:** einzelne harte weiße Pixel auf Helm und Hacke, hellgelbe auf Gold, an den örtlich hellsten Stellen.
- **Bodenschatten:** halbdurchsichtig unter den Füßen (steiles Licht von vorn oben); im Bild Alpha 128, beim Einbau
  Transform-Stufe 2 wie bei allen Originalen.
- **Lesbarkeit und Proportionen (Modellvariante C2H2):** Kopf +5 %, Schnauze +8 %, Hauer +28 %, Hände +19 %,
  Schultern +7 %, Hackenkopf +12 %. Die Posen sind unverändert (siehe „Offen nach dem Leitfaden“).
- **Perspektive:** Seitenansicht mit leichter 3/4-Drehung: Kamera um 30° gedreht (VCMI-Mod 38°), Höhe 15°.
- **Smear-Frames:** In den Abwärtsschwüngen (19, 22, 25) und Treffern (20, 23, 26) zeigt eine weiß-hellblaue Sichel
  die Fläche, die der äußere Teil der führenden Hackenspitze seit dem vorigen Bild überstrichen hat. Sie liegt nur in
  freien Pixeln, nie über der Figur.
- **Kein Anti-Aliasing:** harte Alpha. Das zum Betrachter gewandte Auge ist ein gelbes Pixel, die Kerzenflamme bleibt
  Licht.

## Bildliste

| Bild | Gruppe | Inhalt | Pose aus der VCMI-Mod |
|---|---|---|---|
| 0 | – | leer (wie im Original) | – |
| 1 | Stehen | Standbild | Ruhepose |
| 2–4 | Schnuppern | hebt die Schnauze, schnuppert, nickt | Mouse-over, Bild 3/5/7 von 10 |
| 5–12 | Laufen | 8 Schritte über ein Feld (Versatz siehe `animation.json`) | Laufen, alle 8 Bilder |
| 13–15 | Treffer | zuckt zurück, ganz zurück, fängt sich | Treffer, **um 60 % verstärkt** |
| 16–18 | Ausholen | Hacke heben, senkrecht, über dem Kopf | Überkopfhieb Bild 3–5 von 12 (alle Richtungen gleich) |
| 19–21 | Hieb oben | Abwärtsschwung (Schweif), Treffer (Schweif), Nachschwung | Hieb oben Bild 7–9 |
| 22–24 | Hieb vorn | Abwärtsschwung (Schweif), Treffer (Schweif), Nachschwung | Hieb vorn Bild 7–9 |
| 25–26 | Hieb unten | Abwärtsschwung (Schweif), Treffer (Schweif); Nachschwung = Bild 24 | Hieb unten Bild 7–8 |
| 27–28 | Zurücknehmen | zurück in den Stand (alle Richtungen) | Überkopfhieb Bild 10–11 |
| 29–34 | Tod | taumelt, Helm fliegt los und Kerze erlischt, kippt, fällt, schlägt auf, liegt mit dem Helm auf der Schnauze | Tod Bild 2, 4–7, 9 von 9 |

Standbild 42 × 61 px (ohne Schatten); 37 Farben im Standbild, 48 in allen Bildern. Die Bildzahlen erfüllen den
Leitfaden (Leerlauf 2–5, Laufen 6–8, Nahkampf 5–8 je Richtung, Treffer 2–3, Tod 4–6) und liegen in den Spannen der
Originale (`docs/STIL_H2.md` Abschnitt 3).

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
Einheit im nächsten Feld. Der Schritt ist auf Zoom und Kameradrehung umgerechnet, damit der Standfuß am Boden stehen
bleibt. Nachgemessen an den fertigen Bildern: Bodenkontakt in Bild 5 bei x −2…6 und in Bild 6 bei −1…7, in Bild 9 bei
20…28 und in Bild 10 bei 21…29 (je 1 px Rutschen). Dazwischen liegen die abgenommenen kleinen Hüpfer.

## Vergleich mit den Originalen

Gemessen mit `tools/vergleich_original.py` an Bauer, Kobold, Fee, Zentaur, Halbling, Skelett (Stufe 1) sowie
Bogenschütze, Zwerg und Ork; alle Zahlen in `docs/STIL_H2.md` Abschnitt 3. Die Vergleichsbilder mit Originalgrafik
liegen nur lokal unter `data/original/vergleich/`.

| Messwert (Standbild) | Originale Stufe 1 | 12.12. (0.0.7) | an Originalen (0.0.9) | Leitfaden (0.0.10) |
|---|---|---|---|---|
| Höhe über dem Fuß | 59–68 px | 48 px | 60 px | 61 px |
| Farben im Bild | 72–88 (alle 72–110) | 57 | 94 | 37 |
| Helligkeit | 0,22–0,39 | 0,32 | 0,29 | 0,28 |
| Kontrast | 0,21–0,34 | 0,21 | 0,22 | 0,23 |
| Sättigung | 0,22–0,78 | 0,39 | 0,46 | 0,45 |
| Umriss-Helligkeit | 0,02–0,08 | 0,10 | 0,08 | 0,02 |
| gleichfarbige Flächen Ø / Einzelpixel | 1,28–1,6 px / 76–83 % | 2,08 px / 65 % | 1,56 px / 71 % | 3,0 px / 54 % |
| Bodenschatten | 59–295 px | keiner | 170 px | 164 px |

Was sich aus der Messung ergab und weiter gilt:

- **Größe:** Mit 48 px war der Grubenkobold kleiner als jede Originaleinheit seiner Stufe (die kleinste, der
  Halbling, hat 59 px). Mit 61 px steht er am unteren Rand: weiterhin der Kleine, aber nicht mehr fremd. Weicht vom
  Arbeitswert „klein wie der Imp“ ab, deshalb zur Abnahme.
- **Umriss:** Alle Originale haben einen schwarzen Umriss (Index 36). Variante C (ohne Umriss) entfällt.
- **Farben:** Die Heroes-2-Palette kennt dunkle Töne nur als satte Rampen oder als Grau. Die gedeckten Brauntöne der
  VCMI-Fassung werden deshalb vor dem Umrechnen kräftiger, sonst würden Fell und Leder grau. Die Sättigung liegt
  zwischen den grauen (Skelett, Zentaur 0,22–0,23) und den bunten Einheiten (0,53–0,78), weil weißes Hemd, Eisenhelm
  und Hacke neutral sind. Das ist Motiv, keine Stilfrage; deshalb nicht verändert.
- **Schattierung:** Die vier festen Tonstufen vom 12.12. ergaben große, stumpfe Flächen; Tonstufen mit Stoffstruktur
  wirkten verrauscht; eine feste Farbrampe je Grundfarbe flach. Die durchgehende Schattierung mit kräftigem Hauptlicht
  (0.0.9) bleibt die Grundlage; der Leitfaden begrenzt sie jetzt auf 5 Töne je Material.

## Offen nach dem Leitfaden

- **Tonzahl gegen Messung:** Mit 5 Tönen je Material hat das Standbild 37 Farben und größere gleichfarbige Flächen
  (3,0 px, 54 % Einzelpixel) als die Originale (72–110 Farben, 1,3–1,6 px, 76–84 %). Die Originale nutzen je Rampe
  deutlich mehr Töne (`docs/STIL_H2.md`). Gebaut ist nach dem Leitfaden; die Grenze lässt sich mit `MAX_STEPS` in
  `tools/h2_sprite.py` lockern (z. B. 8), wenn Gregor näher an die Originale will.
- **Waffe abspreizen:** Der Leitfaden will Waffen „vom Körper abgespreizt“. Im Stand hält der Grubenkobold die Hacke
  dicht vor Brust und Schnauze. Abspreizen hieße die abgenommenen Posen ändern (Stand, Schnuppern, Treffer und die
  Übergänge); das ist eine Motivfrage und bleibt bis zu Gregors Entscheidung unverändert.
- **Schattengröße:** 164 px, mehr als bei den meisten einfeldrigen Originalen (59–135 px), weil der Grubenkobold
  breitbeinig steht und die Hacke hält.

## Spieltest im Kampf (13.12.2026)

So läuft er: `python3 tools/h2_archiv.py PFAD/HEROES2.AGG` packt die 35 Bilder als ICN und die Animationsfolgen als
BIN in das Testarchiv `data/original/testkampf/freusburg_test.agg`, auf den Platz des Bauern (`PEASANT.ICN`,
`PEAS_FRM.BIN`). Liegt das Archiv neben `HEROES2.AGG` im Datenordner, startet `fheroes2 --testkampf` (oder
`FREUSBURG_TESTKAMPF=1`) sofort einen Kampf auf Gras: links drei Trupps Grubenkobolde (Freusburg), rechts Kobolde,
Halblinge und Zwerge als Originale zum Vergleich, beide Seiten von der KI geführt. Danach endet das Spiel. Auch ohne
`--testkampf` erscheinen mit dem Archiv überall Grubenkobolde statt Bauern, z. B. in „Battle Only“.

Technischer Test:

- Archiv: ICN und BIN mit dem eigenen Leser zurückgelesen, alle Bilder pixelgleich mit den PNG-Dateien (Farben,
  Schatten als Transform-Stufe 2, Versatz), alle Animationsfolgen gleich `animation.json`.
- Engine (Linux, Debug-Build mit Prüfungen): lädt das Archiv, der Kampf lief rund 30 Sekunden ohne Fehler und ohne
  ausgelöste Prüfung. Gesehen: Laufen über mehrere Felder, Überkopfhieb mit Schweif, Treffer, Tod mit fliegendem Helm,
  liegender Körper; Bodenschatten als Abdunkelung, Truppenzahl unter der Figur.
- Takt, Lage der Truppenzahl und Augenpunkt stammen vom Bauern (gleiche Bauart): Laufgeschwindigkeit 465,
  Leerlauf-Pause 5850; das Auge sitzt beim Grubenkobold bei (11, −42).

Eindruck im Kampf (Sichtprüfung): Der Grubenkobold steht zwischen den Originalen, ohne aufzufallen; so groß wie der
Halbling, kleiner als der Zwerg; der schwarze Umriss trennt ihn klar vom Gras; der Schweif ist beim Hieb zu sehen, die
Todespose ist lesbar. Die Statuszeile nennt ihn noch „peasants“, weil er auf dem Platz des Bauern steht.

Kampfbilder und -filme enthalten Originalgrafik und liegen nur lokal unter `data/original/testkampf/bilder/`.

## Noch offen (beim Einbau, C2)

- **Eigener Platz:** eigene Kreaturen-ID, Name, Bildnamen und Animationsdatei statt des Bauern (mit B2).
- **Weitere Bilder:** Porträt im Kreaturenfenster und kleine Symbole (heute noch die des Bauern).
- **Takt:** vorerst vom Bauern übernommen (465 / 5850); nach Gregors Eindruck anpassen.

## Zur Abnahme

1. **Töne:** 5 je Material wie im Leitfaden, oder mehr (näher an den Originalen)?
2. **Proportionen C2H2:** Kopf, Schnauze, Hauer, Hände, Schultern und Hackenkopf leicht vergrößert – passt das?
3. **Blickwinkel:** Drehung 30° (statt 38°), Höhe 15° – passt die Seitenansicht?
4. **Schweife** bei den Hieben: passen Form und Farbe?
5. **Waffe abspreizen:** Sollen die Posen dafür angepasst werden?
6. **Größe 61 px** statt 48 px: passt die Wirkung?
7. Bildgruppen segmentweise („passt“-Liste): Stehen/Schnuppern, Laufen, Treffer, Ausholen, Hieb oben/vorn/unten,
   Zurücknehmen, Tod.
