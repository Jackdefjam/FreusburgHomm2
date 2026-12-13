# Changelog

## 0.0.11 – 13.12.2026 (Branch claude/etappe1-volk)
- Arbeitsplan C2, Vorstufe: eigenes Archiv im AGG-Format, dessen Einträge Vorrang vor den Originalen haben
  (`freusburg/freusburg_assets.h`, Einhängepunkt in `agg/agg.cpp`); `tools/h2_archiv.py` packt Bilder als ICN und
  Animationsfolgen als BIN, mit Gegenprobe
- Testkampf ohne Menü: `fheroes2 --testkampf` oder `FREUSBURG_TESTKAMPF=1` (`freusburg/freusburg_testkampf.h`,
  Einhängepunkte in `game/fheroes2.cpp`, `game/game_mainmenu.cpp`, `battle/battle_main.cpp`)
- Grubenkobold im echten Kampf geprüft (auf dem Platz des Bauern): Laufen, Hieb mit Schweif, Treffer, Tod

## 0.0.10 – 13.12.2026 (Branch claude/etappe1-volk)
- Gregors Stilleitfaden für Heroes 2 als Grundlage aller grafischen Entscheidungen (`docs/STILLEITFADEN_H2.md`);
  `docs/STIL_H2.md` zeigt Regel für Regel die Umsetzung und wo die Originale abweichen
- Grubenkobold nach dem Leitfaden (Studie, Abnahme offen): höchstens 5 Töne je Material, schwarzer
  Umriss, innen keine schwarzen Linien, harte Glanzpixel auf Eisen und Gold, Bodenschatten unter den Füßen,
  leicht vergrößerte Erkennungsmerkmale (Kopf, Schnauze, Hauer, Hände, Hackenkopf), Kamera 30° statt 38° gedreht,
  weiß-hellblaue Schweife bei den Hieben; alle 34 Bilder, Sprite-Tabelle und Vorschau neu
- `tools/h2_sprite.py`: Stufengrenze je Material (`tone_groups`, `limit_steps`), Glanzpixel, Umrechnung auf KB.PAL
  ohne Schwarz im Inneren; Modellvariante C2H2 in `tools/modell/grubenkobold_model.py`; Schweife in
  `tools/build_grubenkobold_h2.py`

## 0.0.9 – 13.12.2026 (Branch claude/etappe1-volk)
- Arbeitsplan C1: Heroes-2-Originale gemessen (Stufe 1 und Vergleichseinheiten: Größe, Farben, Umriss, Pixelstruktur,
  Bodenschatten, Bildzahlen und Takt der Animationen); nur Zahlen in `docs/STIL_H2.md`, Bilder nur lokal
- Grubenkobold an den Originalen eingestellt (Studie, Abnahme offen): 60 px statt 48 px, Kamera 15° statt 24°,
  durchgehende Schattierung mit kräftigem Hauptlicht auf den Rampen der Heroes-2-Palette, Stoff- und Fellstruktur,
  fast schwarzer Umriss, Bodenschatten; alle 34 Bilder, Sprite-Tabelle und Vorschau neu; Vorher/nachher-Bild mit
  Messwerten
- `tools/h2_sprite.py`: Schattierungsart „glatt“ (Standard) neben „stufen“ (Stand 12.12.), Licht für Heroes 2,
  Bodenschatten (Alpha 128 = Transform-Stufe 2), Umrechnung auf KB.PAL, neutrale Farben bleiben neutral
- `tools/vergleich_original.py`: defekte Standbilder der Originale werden übersprungen (Halbling)

## 0.0.8 – 13.12.2026 (Branch claude/etappe1-volk)
- Vergleich mit Heroes-2-Originalen vorbereitet (Arbeitsplan C1): `tools/h2_original.py` liest Archiv, Palette, Sprites
  und Animationsdaten; `tools/vergleich_original.py` erzeugt Vergleichsblätter und Messwerte (nur lokal)
- `tests/check_h2_original.py` prüft die Leser bitgenau gegen den Dekoder der Engine (auch in der Linux-CI)
- `tools/h2_sprite.py`: Optionen für feste Grundfarben je Material und Mehrheitsfilter (aus, Einstellung nach der Messung)
- Dateinamen der Originalkreaturen aus der Engine: `data/engine/kreaturen_dateien.csv`

## 0.0.7 – 12.12.2026 (Branch claude/etappe1-volk)
- B1 abgenommen (Gregor 12.12.2026): Werte, Ersatz-Fähigkeiten; die zwei neuen Fähigkeiten kommen in B3
- Studie Grubenkobold im Heroes-2-Stil (auf Gregors Wunsch vorgezogen): Stilstudie A/B/C, Sprite-Tabelle mit 34 Bildern
  und Animationsabfolge nach den Animationsarten der Engine, Vorschau, Einzelbilder mit Versatz (`art/kreaturen/grubenkobold/`)
- Werkzeuge: `tools/h2_sprite.py` (Heroes-2-Darstellung), `tools/build_grubenkobold_h2.py`; Modell und Animationen aus
  der VCMI-Mod in `tools/modell/`

## 0.0.6 – 12.12.2026 (Branch claude/etappe1-volk)
- Arbeitsplan B1 (Vorschlag): Kreaturenwerte in `docs/WERTE.md`, kalibriert mit der Stärkeformel der Engine an allen
  66 Originalkreaturen (`tools/werte_kalibrierung.py`, Daten `data/engine/kreaturen_upstream.csv`)

## 0.0.5 – 12.12.2026 (Branch claude/etappe1-volk) – Phase A abgeschlossen
- Arbeitsplan A4: Freusburg dauerhaft in der Völkerwahl (zwischen Nekromant und Zufall) und beim Zufallsvolk
- Testschalter `FREUSBURG_TESTVOLK` und `Freusburg-Test.bat` entfernt; Spieltest Gregor 12.12.2026 bestanden

## 0.0.4 – 12.12.2026 (Branch claude/etappe1-volk)
- Arbeitsplan A3: Freusburg verhält sich überall wie der Ritter (Platzhalter), 55 Fallunterscheidungen, Gebäudekosten,
  Zufallsvolk, Burg auf der Abenteuerkarte; Helden bis B7 aus anderen Völkern
- Testschalter `FREUSBURG_TESTVOLK=1` (Startdatei `Freusburg-Test.bat`): Freusburg in der Völkerwahl, ohne den Standard zu ändern
- Fehler behoben: Das Zufallsvolk konnte schon bei ausgeschaltetem Schalter Freusburg ziehen (seit 0.0.2)
- Prüfskript `tools/audit_races.py` und Platzhalter-Test, beide in der Linux-CI
- Windows-Paket mit Startdatei und Testliste (`dist/windows/`)

## 0.0.3 – 12.12.2026 (Branch claude/etappe1-volk)
- Arbeitsplan A2: Karten (.fh2m) und Spielstände speichern Freusburg; eigene Dateikennungen, 16-Bit-Volkswerte
- Karten ohne Freusburg bleiben byte-gleich mit Upstream; Upstream-Spielstände bleiben ladbar
- Formattests `tests/run_tests.sh`, in der Linux-CI

## 0.0.2 – 12.12.2026 (Branch claude/etappe1-volk)
- Engine: Volk `Race::FREU` (Bit 8) mit Namen, Index, Reihenfolge; noch nicht wählbar (Schalter `Freusburg::isRaceSelectable`)
- Volksmasken in Gebäudetabelle und `World::addCastle` auf 16 Bit
- Beschlüsse: Keilerkeuler/Keilerkrieger neutral, Magier und Dampfhammer entfallen, alle 6 Stufen mit Aufwertung, Heldenklasse Steinweiser (Magie)

## 0.0.1 – 12.12.2026
- Repository angelegt: fheroes2 `e591cc1` als Engine-Basis in `engine/`
- Portierungsplan, Stufenzuordnung (Drache oben, Ruby raus), Stil-Entwurf Heroes 2
- Werkzeug `tools/palette_tool.py`: Palette aus eigener HEROES2.AGG lesen, Bilder auf die Palette rechnen
- CI: Linux-Build bei jedem Push, Windows x64 auf Knopfdruck
