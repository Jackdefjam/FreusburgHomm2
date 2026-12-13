# Grubenkobold im Heroes-2-Stil (Stufe 1)

**Status: STUDIE vom 12.12.2026, nicht eingebaut. Abnahme durch Gregor offen (★).** Auf Gregors Wunsch vor den
Schritten B2–C2 des Arbeitsplans vorgezogen.

| Datei | Inhalt |
|---|---|
| `art/kreaturen/grubenkobold/studie_stil_abc.png` | Stilstudie: dasselbe Standbild als A, B, C, 5-fach und in Spielgröße, neben dem Maß des Original-Bauern |
| `art/kreaturen/grubenkobold/sprite_tabelle.png` | Sprite-Tabelle: 34 Bilder in Gruppen, 3-fach, mit Boden, Fußpunkt, Laufversatz und Animationsabfolge |
| `art/kreaturen/grubenkobold/vorschau.gif` | Vorschau: Stehen, Schnuppern, Laufen über zwei Felder, drei Hiebe, Treffer, Tod |
| `art/kreaturen/grubenkobold/bilder/00–34.png` | Einzelbilder in Spielgröße (zugeschnitten, harte Alpha) |
| `art/kreaturen/grubenkobold/animation.json` | Bildliste mit Versatz zum Fußpunkt und Animationsabfolge (Grundlage für den Einbau) |

Bauen: `python3 tools/build_grubenkobold_h2.py` (etwa 4 Minuten; `--studie` nur A/B/C, `--nur-vorschau` Tabelle und
Vorschau aus den gespeicherten Einzelbildern).

## Grundlage

Figur und Bewegungen sind die **abgenommenen Entwürfe der VCMI-Mod** (Hauerling C2, Abnahmen 25./26.10.2026:
Stand, Mouse-over, Laufen, Überkopfhieb, Treffer, Tod mit fliegendem Helm; `freusburg-VCMI/docs/KALIBRIERUNG_STUFE1_GRUBENKOBOLD.md`).
Das Modell ist nach `tools/modell/` übernommen (Stand `freusburg-VCMI` a9a70ef, eigene Arbeit). Neu sind nur Darstellung,
Bildzahl und Aufbau.

## Was die Darstellung zu Heroes 2 macht (`tools/h2_sprite.py`)

- direkt in Spielgröße gerechnet, keine Verkleinerung eines großen Bildes; harte Pixelkanten, keine Halbtransparenz
- flache Grundfarben aus dem Modell (Schalter `textured=False`), kein Stoffkorn: große, klare Farbflächen
- vier Tonstufen je Fläche (tiefer Schatten, Schatten, Mittelton, Licht), Glanzpunkte nur auf Eisen und Gold
- Kerzenflamme bleibt Licht; das zum Betrachter gewandte Auge ist ein gelbes Pixel (Heroes-2-Regel „ein Pixel“)
- B: eine dunkle, warme Umrissfarbe; Innenlinien nur, wo ein Körperteil vor einem anderen liegt (Tiefensprung)
- Arbeitspalette je Material (58 Farben für alle Bilder), damit Flamme, Gold und rote Hosenträger nicht untergehen

Die Werte dafür (Tonstufen, Sättigung, Schwellen) sind Arbeitswerte.

## Bildliste

| Bild | Gruppe | Inhalt | Pose aus der VCMI-Mod |
|---|---|---|---|
| 0 | – | leer (wie im Original) | – |
| 1 | Stehen | Standbild | Ruhepose |
| 2–4 | Schnuppern | hebt die Schnauze, schnuppert, nickt | Mouse-over, Bild 3/5/7 von 10 |
| 5–12 | Laufen | 8 Schritte, Versatz 0, 6, 11, 16, 22, 28, 33, 38 px | Laufen, alle 8 Bilder |
| 13–15 | Treffer | zuckt zurück, ganz zurück, fängt sich | Treffer, **um 60 % verstärkt** |
| 16–18 | Ausholen | Hacke heben, senkrecht, über dem Kopf | Überkopfhieb Bild 3–5 von 12 (alle Richtungen gleich) |
| 19–21 | Hieb oben | Abwärtsschwung, Treffer, Nachschwung | Hieb oben Bild 7–9 |
| 22–24 | Hieb vorn | Abwärtsschwung, Treffer, Nachschwung | Hieb vorn Bild 7–9 |
| 25–26 | Hieb unten | Abwärtsschwung, Treffer (Nachschwung = Bild 24) | Hieb unten Bild 7–8 |
| 27–28 | Zurücknehmen | zurück in den Stand (alle Richtungen) | Überkopfhieb Bild 10–11 |
| 29–34 | Tod | taumelt, Helm fliegt los und Kerze erlischt, kippt, fällt, schlägt auf, liegt mit dem Helm auf der Schnauze | Tod Bild 2, 4–7, 9 von 9 |

Standbild 32 × 48 px. Die Bildzahl folgt dem Muster des Original-Bauern (PEAS_FRM.BIN: Stehen 4, Laufen 8, Treffer 3,
Angriffe mit gemeinsamem Ausholen, Tod; Maße aus der Alpha `freusburger-fheroes2`, gemessen an HEROES2.AGG).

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
Einheit im nächsten Feld. Nachgemessen an den fertigen Bildern: Der Standfuß bleibt in den Bildern 5→6 (x +3…+5) und
9→10 (x +25…+27) an derselben Stelle; dazwischen liegen die abgenommenen kleinen Hüpfer (beide Füße 2–3 px in der Luft).

## Abweichungen von der VCMI-Fassung

- flache Grundfarben statt Stofftextur (Heroes 2 lebt von Farbflächen)
- weniger Bilder: Angriff 12 → 3 gemeinsame + 2–3 je Richtung + 2 gemeinsame, Tod 9 → 6
- Treffer um 60 % verstärkt, weil er bei 48 px sonst kaum vom Stehen zu unterscheiden ist
- Mouse-over wird zum Leerlauf „Schnuppern“ (Heroes 2 kennt kein Mouse-over); Abwehr und Drehen entfallen (gibt es in
  Heroes 2 nicht)

## Arbeitswerte, offen bis zur Messung am Original

Ohne `HEROES2.AGG` konnte nichts am Original gemessen werden. Sobald die Datei lokal vorliegt (Arbeitsplan C1):

- **Größe:** 48 px hoch = etwa drei Viertel des Original-Bauern (64 px). Ziel „klein und quirlig wie der Imp“; zu
  prüfen am Kobold und Halbling der Originale. Zoom 1,03.
- **Kamera und Licht:** wie in der VCMI-Mod (Höhe 24°, Drehung 38°); Blickwinkel und Lichtrichtung der Heroes-2-Figuren
  messen.
- **Palette:** Arbeitspalette; Umrechnen auf KB.PAL mit `tools/palette_tool.py`, Farbwechsel-Bereiche gesperrt.
- **Takt:** Die Vorschau läuft mit 110 ms je Bild, nur zur Ansicht. Laufgeschwindigkeit, Leerlauf-Häufigkeit,
  Augenpunkt und Lage der Truppenzahl gehören in die Animationsdaten und werden beim Einbau an den Originalen
  ausgerichtet.
- **Bodenschatten:** noch keiner; an den Originalen prüfen, ob und wie Heroes 2 ihn zeichnet.

## Vergleich mit den Originalen (Gregors Auftrag 13.12.2026)

Vorbereitet, wartet auf `HEROES2.AGG`. Ablauf, sobald die Datei lokal vorliegt:

1. `python3 tools/vergleich_original.py PFAD/HEROES2.AGG` – Standbilder von Bauer, Kobold, Fee, Zentaur, Halbling,
   Skelett, Bogenschütze, Zwerg und Ork neben Grubenkobold B und C auf einer Fußlinie, dazu die Animationsfolgen von
   Bauer und Kobold aus den Original-Animationsdaten. Bilder nur unter `data/original/vergleich/` (nie committen).
2. Messwerte vergleichen: Höhe über dem Fuß, Breite, Farbzahl, Helligkeit, Kontrast, Sättigung, Umriss (Helligkeit
   und Anteil dunkler Randpixel), Pixelbüschel (mittlere Größe gleichfarbiger Flächen, Anteil Einzelpixel),
   Lichtrichtung, Bodenschatten, Bildzahlen und Laufversatz je Animationsart.
3. `tools/h2_sprite.py` danach einstellen. Vorbereitet, bis dahin aus: feste Grundfarben je Material
   (`derive_base_colors`) und Mehrheitsfilter auf den Tonstufen (`clean`).

Erste eigene Messung (ohne Originale): Die gleichfarbigen Flächen des Grubenkobolds sind im Mittel 2,1 px groß,
61 % davon Einzelpixel. Die Regeln der Alpha, abgeleitet aus 57 Original-Sprite-Sätzen, verlangen „harte Büschel“
und Stofffalten aus 1–3-px-Flächen statt Feinrauschen. Ob und wie weit das zu unruhig ist, zeigt der Vergleich.

## Zur Abnahme

1. Stilvariante: B (dunkler Umriss) oder C (ohne Umriss)? A ist nur der Vergleich.
2. Größe 48 px: passt die Wirkung, oder größer/kleiner?
3. Bildgruppen segmentweise („passt“-Liste): Stehen/Schnuppern, Laufen, Treffer, Ausholen, Hieb oben/vorn/unten,
   Zurücknehmen, Tod.
