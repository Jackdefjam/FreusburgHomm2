# Arbeitsplan Freusburg für fheroes2

Stand: 12.12.2026 · Grundlage: `docs/PORTIERUNGSPLAN.md`, `docs/STUFEN.md`, `docs/STIL_H2.md`

Die Schritte bauen aufeinander auf und werden der Reihe nach abgearbeitet. Jeder Schritt hat ein prüfbares Ergebnis.
**★ = Abnahme durch Gregor**, erst danach geht es weiter. Technische Tests (Build, automatische Prüfungen) und
Spieltests werden getrennt berichtet.

## Die drei Ziele

1. **Neues Repository** – erledigt: `FreusburgHomm2` mit fheroes2 als Engine-Basis
2. **Alle Einheiten neu interpretiert** im Heroes-2-Stil: 12 Stadtkreaturen, 2 neutrale (Keilerkeuler, Keilerkrieger)
3. **Burgübersicht, Gebäude und Helden** im Heroes-2-Stil: Stadtbildschirm, alle Gebäude, Abenteuerkarte, Helden

Damit die Grafik eingebaut und im Spiel geprüft werden kann, braucht die Engine zuerst ein spielbares Volk mit
Platzhaltern (Phase A und B). Grafik entsteht ab Phase C, immer erst als Studie.

---

## Phase A · Volk in der Engine (Grundlage für alles Weitere)

| Nr. | Schritt | Ergebnis | Prüfung |
|---|---|---|---|
| A1 | Volk `FREU` im Code anlegen, versteckt hinter Schalter | erledigt (Branch `claude/etappe1-volk`) | Build ohne Fehler ✓ |
| A2 | Kartenformat und Spielstände: Freusburg speichern und laden (eigene Dateikennung, 16-Bit-Volkswerte) | erledigt 12.12.2026 | `tests/run_tests.sh`: 21 Prüfungen ✓, Karte ohne Freusburg byte-gleich mit Upstream ✓; Laden eines echten Spielstands folgt in A3 |
| A3 | Alle Stellen „Did you add a new race?“ mit Platzhaltern bedienen (Ritter-Grafik als Platzhalter) | Code erledigt 12.12.2026: 55 Fallunterscheidungen, Kostentabelle, Zufallsvolk, Karten-Burg; Testschalter `FREUSBURG_TESTVOLK=1` | `tools/audit_races.py` ✓, `tests/test_freusburg_placeholders.cpp` ✓ (30 Gebäude, 11 Behausungen wie Ritter); Spieltest Gregor 12.12.2026 ✓ |
| A4 | Schalter umlegen: Freusburg in Völkerwahl und Zufallsvolk | erledigt 12.12.2026, Testschalter entfernt | Test: Völkerwahl vor/zurück, Zufallsvolk gleich verteilt über 7 Völker ✓ |
| A5 | Testversion Windows x64 als Zip mit `Freusburg-LIESMICH.txt` | Paket aus Workflow „Windows x64“ | ★ Gregor 12.12.2026: „Test funktioniert“ ✓ |

## Phase B · Stadt, Kreaturen, Helden funktional (Platzhaltergrafik)

| Nr. | Schritt | Ergebnis | Prüfung |
|---|---|---|---|
| B1 | **Werte festlegen**: Entwurf aus `STUFEN.md` plus Werte für Keilerkeuler/Keilerkrieger | `docs/WERTE.md`, an 66 Originalen kalibriert | ★ Gregor 12.12.2026 ✓ |
| B2 | 14 Kreaturen im Code: Werte, Fähigkeiten, Kosten, Wachstum | Kreaturen anwerbbar | Anwerben, Aufwerten, Kampf |
| B3 | Neue Fähigkeiten, die Heroes 2 nicht kennt (Wurzelgriff, Durchdringen, Wächterflammen …) oder Ersatz durch vorhandene | Fähigkeiten im Kampf | Kampftest je Fähigkeit |
| B4 | **Aufwertung Stufe 1**: Heroes 2 hat für Stufe 1 kein Aufwertungsgebäude, und alle 32 Gebäude-Bits sind belegt. Gebäudemaske erweitern | Goldhauer per Gebäude erhältlich | Bauen, Aufwerten, Speichern/Laden |
| B5 | Gebäudebaum: Behausungen, Burg, Magiergilde, Taverne (Burglädchen), Markt, Brunnen, Werft, Sonderbauten (Brauerei als Horde-Gebäude, Mühle als Einkommensbau), Kosten, Abhängigkeiten | vollständiger Bauplan | ★ Gregor (Gebäudeliste und Wirkungen) |
| B6 | Heldenklasse **Steinweiser**: Startwerte, Wahrscheinlichkeiten für Fähigkeiten und Zauber | Klasse im Spiel | Helden anwerben, aufsteigen |
| B7 | **Helden auswählen**: Heroes 2 hat 9 Helden pro Volk; Auswahl aus den 19 VCMI-Helden, Namen, Texte | Heldenliste | ★ Gregor |
| B8 | KI: Bauplanung, Anwerben, Kampf mit Freusburg-Kreaturen | KI spielt Freusburg | KI gegen KI auf Zufallskarte |
| B9 | Karteneditor: Freusburg-Burg, Behausungen, Helden setzen | Editor kann Freusburg | Testkarte bauen |
| B10 | Neutrale Keiler auf der Karte (Wächter, Wanderhaufen, Zufallsmonster) | Keiler erscheinen | Zufallskarte |
| B11 | Testversion 0.1 „spielbar mit Platzhaltern“ | Zip | ★ Spieltest Gregor |

## Phase C · Stil festlegen (vor jeder Serienarbeit)

> **Vorgezogen auf Gregors Wunsch (12.12.2026):** C3 Stilstudie und die Sprite-Tabelle des Grubenkobolds (Teil von D1)
> entstanden zuerst ohne Originaldaten. Am 13.12.2026 hat Gregor `HEROES2.AGG` bereitgestellt; C1 (Messen am Original)
> ist erledigt und der Grubenkobold daran eingestellt. Ergebnis: `docs/kreaturen/GRUBENKOBOLD.md`, Messwerte in
> `docs/STIL_H2.md` Abschnitt 3.

| Nr. | Schritt | Ergebnis | Prüfung |
|---|---|---|---|
| C1 | Palette aus eigener `HEROES2.AGG` lokal auslesen; Originale messen: Größen je Stufe, Farbbereiche, Bildzahlen der Animationen, Stadtbild-Aufbau | Kreaturen gemessen (13.12.2026): Stufe 1 und drei Vergleichseinheiten, Größe, Farben, Umriss, Pixelstruktur, Bodenschatten, Bildzahlen und Takt der Animationen (`docs/STIL_H2.md` Abschnitt 3); Palette lokal in `data/original/`. Werkzeuge `tools/h2_original.py`, `tools/vergleich_original.py`. **Stadtbild-Aufbau noch offen** (vor E1) | `tests/check_h2_original.py`: Leser bitgenau gleich dem Dekoder der Engine (223 Sprites, 40 Animationsdateien, 52 Archiveinträge) ✓ |
| C2 | Werkzeuge: Sprite-Bau (Bildfolgen, Ankerpunkte, Schatten), Archiv `freusburg.h2d`, Engine lädt eigene Bilder statt Platzhalter | Kette vom Quellbild bis ins Spiel. **Vorstufe 13.12.2026:** `tools/h2_archiv.py` packt Bilder und Animationsdaten als ICN/BIN in ein eigenes AGG-Archiv, dessen Einträge in der Engine Vorrang haben (`freusburg/freusburg_assets.h`); Testarchiv setzt den Grubenkobold auf den Platz des Bauern; `fheroes2 --testkampf` zeigt einen Kampf ohne Menü (`freusburg/freusburg_testkampf.h`). Eigene Namen und Kreaturen-IDs folgen mit B2 | Grubenkobold läuft, schlägt und stirbt im echten Kampf ✓ (13.12.2026, `docs/kreaturen/GRUBENKOBOLD.md`) |
| C3 | **Stilstudie Grubenkobold** A/B/C neben drei Originaleinheiten gleicher Stufe, vergrößert und in Spielgröße | Studie 12.12.2026, am 13.12.2026 an den Originalen eingestellt und nach Gregors Stilleitfaden gestaltet (`docs/STILLEITFADEN_H2.md`, Umsetzung `docs/STIL_H2.md`): `docs/kreaturen/GRUBENKOBOLD.md` | ★ Gregor nimmt ab (offen) |
| C4 | `STIL_H2.md` nach der Abnahme festschreiben | Stilleitfaden liegt vor (13.12.2026); Umsetzung und Abweichungen in `STIL_H2.md` | ★ Gregor |

## Phase D · Kreaturen (Ziel 2)

Reihenfolge nach Stufe. Je Kreatur: Standbild-Studie ★ → animierte Vorschau („passt“-Liste) ★ → vollständige
Animationen (Stehen, Laufen, Angriff oben/vorn/unten, Treffer, Tod, ggf. Schuss) → Porträt → kleines Symbol →
Kartenfigur → Einbau → Kampftest.

| Nr. | Kreaturen |
|---|---|
| D1 | Grubenkobold → Goldhauer · Grubenkobold: Sprite-Tabelle mit 34 Bildern und Animationsabfolge als Studie (12.12.2026, an den Originalen eingestellt 13.12.2026), Abnahme offen; Goldhauer folgt |
| D2 | Gundolf → Flammenweiser (Schuss-Animation und Feuerball) |
| D3 | Wurzelhüter → Wappenhüter |
| D4 | Schließergeist → Wächtergeist |
| D5 | Keilerkater → Sir Sid (2 Felder) |
| D6 | Gewölbedrache → Schatzdrache (2 Felder, blaue Wächterflammen) |
| D7 | Keilerkeuler → Keilerkrieger (neutral) |
| D8 | Testversion 0.2 „alle Kreaturen“ ★ |

## Phase E · Burgübersicht, Gebäude, Helden (Ziel 3)

| Nr. | Schritt | Ergebnis |
|---|---|---|
| E1 | **Stadtbildschirm** 640 × 256: Skizze der Anordnung aller Gebäude am Burgberg über der Sieg ★, dann Hintergrund (Himmel, Berg, Fluss) ★ | Panorama |
| E2 | **Gebäude** im Stadtbild, je mit Bauzustand und wenigen Animationsbildern: Burg (Zelt → Burg), Türme, Graben, 6 Behausungen + 6 Aufwertungen, Magiergilde 1–5 (Steinweisenturm), Taverne, Diebesgilde, Markt, Statue, Brunnen und Sonderbrunnen, Werft mit Boot, Sondergebäude, Hauptmannsquartier | alle Gebäudebilder, in Gruppen ★ |
| E3 | Gebäudesymbole für das Baumenü und Ratshallen-Ansicht | Symbole |
| E4 | Magiergilden-Bild, Burg-Hintergrund der Königreichsübersicht, Volkssymbole in Menüs | Oberflächenbilder ★ |
| E5 | **Abenteuerkarte**: Burg und Stadt (mit Schatten, auf allen Geländearten), 6 Behausungen, Fahnen | Kartenobjekte ★ |
| E6 | **Belagerung**: Burgmauern und Türme im Kampf, Hauptmann | Belagerungsbilder ★ |
| E7 | **Helden**: Kampffigur des Steinweisers, Heldenfigur auf der Karte (8 Richtungen, auch Boot), große und kleine Porträts der 9 Helden | Heldenbilder, Porträts einzeln ★ |
| E8 | Testversion 0.3 „vollständige Grafik“ ★ |

## Phase F · Feinschliff bis 1.0

| Nr. | Schritt |
|---|---|
| F1 | Ausgleich der Werte nach Spieltests, KI-Feinschliff |
| F2 | Texte: Kreaturen-, Gebäude- und Heldenbeschreibungen Deutsch, dann Englisch |
| F3 | Abschlussprüfung: Spiel auf allen Kartengrößen, Speichern/Laden, Editor; Windows-Paket |
| F4 | Version 1.0 ★ |
| F5 | Nach 1.0: Musik und Kreaturenklänge |

---

## Offene Entscheidungen und wann sie fallen

| Entscheidung | spätestens bei |
|---|---|
| Endgültige Werte aller 14 Kreaturen | B1 |
| Fähigkeiten ohne Heroes-2-Gegenstück: neu programmieren oder ersetzen | B3 |
| Gebäudeliste, Sondergebäude und ihre Wirkung | B5 |
| Welche 9 Helden, welche Spezialisierungen (Heroes 2 kennt keine Heldenspezialisierung) | B7 |
| Stilvariante | C3 |
