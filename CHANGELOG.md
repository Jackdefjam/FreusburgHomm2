# Changelog

## 0.0.3 – 12.12.2026 (Branch claude/etappe1-volk)
- Arbeitsplan A2: Karten (.fh2m) und Spielstände speichern Freusburg; eigene Dateikennungen, 16-Bit-Volkswerte
- Karten ohne Freusburg bleiben byte-gleich mit Upstream; Upstream-Spielstände bleiben ladbar
- Formattests `tests/run_format_tests.sh`, in der Linux-CI

## 0.0.2 – 12.12.2026 (Branch claude/etappe1-volk)
- Engine: Volk `Race::FREU` (Bit 8) mit Namen, Index, Reihenfolge; noch nicht wählbar (Schalter `Freusburg::isRaceSelectable`)
- Volksmasken in Gebäudetabelle und `World::addCastle` auf 16 Bit
- Beschlüsse: Keilerkeuler/Keilerkrieger neutral, Magier und Dampfhammer entfallen, alle 6 Stufen mit Aufwertung, Heldenklasse Steinweiser (Magie)

## 0.0.1 – 12.12.2026
- Repository angelegt: fheroes2 `e591cc1` als Engine-Basis in `engine/`
- Portierungsplan, Stufenzuordnung (Drache oben, Ruby raus), Stil-Entwurf Heroes 2
- Werkzeug `tools/palette_tool.py`: Palette aus eigener HEROES2.AGG lesen, Bilder auf die Palette rechnen
- CI: Linux-Build bei jedem Push, Windows x64 auf Knopfdruck
