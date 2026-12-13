# Hinweise für Claude

Freusburg als **eigenes Volk** neben den sechs Originalvölkern in einem Fork von fheroes2, grafisch im Stil von Heroes of Might and Magic II.
Vorgänger: `freusburg-VCMI` (Heroes-3-Mod, Motive und abgenommene Entwürfe) und `freusburger-fheroes2`
(Alpha, ersetzte nur den Ritter).

## Zuerst lesen

- `docs/ARBEITSPLAN.md` – Schritt-für-Schritt-Plan (Phasen A–F), Reihenfolge verbindlich
- `docs/PORTIERUNGSPLAN.md` – Entscheidungen, Etappen, Stand
- `docs/STUFEN.md` – Kreaturen auf 6 Stufen, Entscheidungen
- `docs/WERTE.md` – Kreaturenwerte und Fähigkeiten (kalibriert mit `tools/werte_kalibrierung.py`)
- `docs/STILLEITFADEN_H2.md` – Gregors Stilleitfaden (13.12.2026): Grundlage aller grafischen Entscheidungen
- `docs/STIL_H2.md` – Umsetzung des Leitfadens Regel für Regel, Messwerte der Originale, Abweichungen
- `docs/kreaturen/` – je Kreatur: Grundlage, Bildliste, Animationsabfolge, Abnahmestand (zuerst `GRUBENKOBOLD.md`)

## Rahmenbedingungen

- **Heroes-2-Originaldaten nie ins Repository** (`HEROES2.AGG`, `HEROES2X.AGG`, `KB.PAL`, daraus gewonnene
  Bilder). Sie liegen nur lokal unter `data/original/` (in `.gitignore`). Vergleichsbilder mit Originalgrafik
  ebenfalls nie committen.
- Grafiken sind Eigenarbeit; freie Modelle nur mit CC0 oder CC-BY, Eintrag in `CREDITS.md`.
  Keine Modelle geschützter Figuren.
- Privates Projekt, keine Veröffentlichung. Keine realen Personennamen.
- Keine Motivänderungen ohne Rückfrage; Studien als Studien kennzeichnen; erst Abnahme, dann vollständiger Bau.

## Engine

- `engine/` ist fheroes2 (GPL-2.0) auf dem Stand aus `engine/UPSTREAM_COMMIT`. Der Import-Commit bleibt
  unverändert; unsere Änderungen sind eigene Commits darüber.
- Neuer Code möglichst in `engine/src/fheroes2/freusburg/`; in Upstream-Dateien nur kurze Einhängepunkte mit
  Kommentar `// FREUSBURG`, damit spätere Upstream-Stände nachgezogen werden können.
- Debug-Build zum Testen: fehlende Volks-Fälle melden sich als `assert( 0 ); // Did you add a new race?`.

## Arbeitsablauf

- Entwicklung auf Branches `claude/...`, Zusammenführen nach `main` durch Gregor.
- Build: `cmake -S engine -B build -G Ninja -DCMAKE_BUILD_TYPE=Debug -DENABLE_IMAGE=ON && ninja -C build fheroes2`
- Versionsnummer in `VERSION` und `CHANGELOG.md` pflegen.
- Originaldaten nur mit `tools/h2_original.py` / `tools/vergleich_original.py` lesen; Ausgaben landen in
  `data/original/` (in `.gitignore`). Leser-Prüfung: `python3 tests/check_h2_original.py build`.
- Testkampf: `python3 tools/h2_archiv.py PFAD/HEROES2.AGG` baut `data/original/testkampf/freusburg_test.agg`
  (Grubenkobold auf dem Platz des Bauern). Liegt es neben `HEROES2.AGG` im Datenordner, zeigt `fheroes2 --testkampf`
  sofort einen Kampf, beide Seiten von der KI geführt. Kampfbilder enthalten Originalgrafik: nie committen.
