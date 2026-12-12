# Changelog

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
