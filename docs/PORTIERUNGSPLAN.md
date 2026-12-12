# Portierungsplan: Freusburg in fheroes2

Stand: 12.12.2026 · Engine-Basis: fheroes2 `e591cc1` (07.12.2026), im Ordner `engine/`

## Entscheidungen (Gregor, 12.12.2026)

| Frage | Entscheidung |
|---|---|
| Technik | **Echtes 7. Volk** neben den sechs Originalvölkern (kein Ersetzen des Ritters wie in der Alpha `freusburger-fheroes2`) |
| Stufen | Heroes 2 hat 6 Behausungsstufen. **Drache oben, Ruby raus** (Zuordnung in `docs/STUFEN.md`) |
| Repository | neu, von Gregor angelegt; Engine als eingefrorener Quellstand im Repo, unsere Änderungen als eigene Commits darüber |
| Reihenfolge | erst Repository und Engine-Gerüst, danach Grafik |

## Was ein 7. Volk im Code bedeutet (Messung am Upstream-Stand)

fheroes2 hat keine Mod-Schnittstelle für Völker. Die sechs Völker stehen fest im C++-Code:

- `Race` ist eine **8-Bit-Bitmaske** (`kingdom/race.h`): KNGT 0x01 … NECR 0x20, MULT 0x40, RAND 0x80. Alle acht Bits
  sind belegt. Ein siebtes Volk braucht ein neuntes Bit, also einen breiteren Typ.
- Das **fh2m-Kartenformat** speichert Volksmasken als `uint8_t` (`maps/map_format_info.h`: `race`, `playerRace`)
  und sichert das mit `static_assert( Race::MULT == 1 << 6 )` ab. Ein neues Volk heißt: neue Kartenformat-Version
  mit 16-Bit-Feldern und Umwandlung alter Karten beim Laden.
- **Spielstände** speichern Volkswerte ebenfalls; der Fork bekommt eigene Spielstand-Versionen. Alte Spielstände
  bleiben ladbar, Freusburg-Spielstände laufen nicht im Original-fheroes2.
- **Original-Karten (.mp2)** kennen nur Volksindex 0–5. Freusburg erscheint dort nur über „zufällige Stadt“ und
  Spielerwahl im Startmenü; eigene Freusburg-Burgen setzt man mit dem fheroes2-Karteneditor (.fh2m).
- Fundstellen im Upstream-Code:

| Muster | Treffer | Dateien |
|---|---|---|
| `Race::WZRD` (Stellvertreter für „jedes Volk einzeln behandelt“) | 106 | 31 |
| `case Race::` | 373 | 24 |
| `Race::RAND` | 32 | 15 |

  Die meisten `switch`-Blöcke enden mit `assert( 0 ); // Did you add a new race?`. Ein Debug-Build zeigt deshalb
  jede vergessene Stelle beim ersten Aufruf. Schwerpunkte: `castle_building_info.cpp` (76 Fälle, Gebäudelage und
  -bilder), `monster.cpp` (72), `race.cpp` (40), `battle_interface.cpp` (24), `castle.cpp`, `captain.cpp`,
  `icn.cpp` (je 18).
- **Kreaturen** sind ein festes `enum MonsterType` (`monster/monster.h`); neue Einheiten kommen vor
  `MONSTER_COUNT`. Werte und Fähigkeiten stehen in `monster/monster_info.cpp`.
- **Animationen** der Originalkreaturen kommen aus den `*FRM.BIN`-Dateien der Originaldaten (`agg/bin_info.cpp`).
  Für Freusburg-Kreaturen liefern wir eigene Animationsdaten (Bildfolgen für Stehen, Laufen, Angriff, Treffer, Tod,
  Schuss) aus dem Repository.
- **Grafiken**: Die Engine arbeitet intern mit 8-Bit-Palettenbildern. Sie kann PNG laden (`fheroes2::Load`, mit
  SDL2_image) und besitzt mit `.h2d` ein eigenes Archivformat für zusätzliche Bilder (`files/data/resurrection.h2d`,
  Werkzeug `h2dmgr`). Freusburg bekommt ein eigenes Archiv `freusburg.h2d` mit allen Bildern, auf die
  Heroes-2-Palette gerechnet.

## Etappen

### 0 · Gerüst (diese Sitzung)
- Repository-Aufbau, Regeln (`CLAUDE.md`), Plan, Stufenzuordnung, Stil-Entwurf
- Werkzeuge: Palette aus der eigenen `HEROES2.AGG` lokal auslesen, Bilder auf die Palette rechnen
- Build unter Linux (CI) und Windows x64 (CI, wie in der Alpha)

### 1 · Engine: Volk ohne Inhalt

**Stand 12.12.2026 (Etappe 1a erledigt, Debug-Build ohne Fehler und Warnungen):**
- `Race::FREU = 0x100` in `kingdom/race.h`, `Race::ALL` schließt Freusburg ein
- `kingdom/race.cpp`: Name „Freusburg“, Zweizeiler, Index 8, gut, Magie-Klasse (Steinweiser), Platzhalter-Symbol
  (Ritter), Reihenfolge in der Völkerwahl Nekromant → Freusburg → Zufall
- Schalter `Freusburg::isRaceSelectable` (`freusburg/freusburg.h`) steht auf `false`: Das Volk ist im Code, aber
  nicht wählbar und nicht im Zufallsvolk. Das Spiel verhält sich bis zum Umlegen wie Upstream.
- auf 16 Bit verbreitert: `BuildingStats::allowedRaces`, `World::addCastle`, zwei lokale Variablen im Editor

**Stand 12.12.2026 (Arbeitsplan A2 erledigt): Karten und Spielstände speichern Freusburg.**
- Im Speicher sind alle Volkswerte 16 Bit breit: `HeroMetadata::race`, `BaseMapFormat::playerRace`,
  `Maps::FileInfo::races` und die Umwandlungen in `world_loadmap.cpp` und `heroes.cpp`.
- In Dateien entscheidet eine **eigene Kennung** über die Breite (`freusburg/freusburg_format.h`). Upstream-
  Versionsnummern bleiben unverändert, der Fork kann neue Upstream-Stände ohne Nummernkonflikt übernehmen:
  - Karten ohne Freusburg: Upstream-Kennung `h2map`, 8 Bit, **byte-gleich mit Upstream** (getestet)
  - Karten mit Freusburg: Kennung `h2frb`, 16 Bit; das normale fheroes2 lehnt sie sauber ab
  - Spielstände: immer Kennung `0xF503`, 16 Bit; Upstream-Spielstände (`0xFF03`) bleiben ladbar
  - Rückgängig-Speicher im Editor: immer 16 Bit
- Prüfung: `tests/run_format_tests.sh` (auch in der Linux-CI)
- Die Erkennung „mehrere Völker pro Spieler“ im Editor berücksichtigt Freusburg.
- Namen, Startmenü-Auswahl, Zufallsvolk, Volksfarben und -symbole mit Platzhaltern
- Alle `assert`-Stellen mit Platzhaltern bedienen, bis ein Spiel mit Freusburg startet, ohne abzustürzen

### 2 · Engine: Stadt und Kreaturen funktional
- 12 Kreaturen (6 Stufen × Grund/Aufwertung) plus 2 neutrale (Keilerkeuler, Keilerkrieger) im `MonsterType`,
  Werte aus `docs/STUFEN.md`
- Gebäude, Abhängigkeiten, Kosten, Sonderbauten (Brauerei als Horde-Gebäude, Mühle als Einkommensbau)
- Heldenklasse Steinweiser (Magie) und Helden, KI-Bauplanung, Karteneditor
- Ziel: vollständig spielbar mit Platzhaltergrafik

### 3 · Grafik im Heroes-2-Stil (Abnahme jeweils durch Gregor)
1. Stilstudie: eine Kreatur (Grubenkobold) als A/B/C neben Heroes-2-Einheiten gleicher Stufe
2. Kreaturen Stufe 1–6, Kampfanimationen, Porträts, Kartenfiguren
3. Stadtbildschirm (640 × 256) mit allen Gebäuden, Bauzuständen und Gebäudesymbolen
4. Abenteuerkarte: Burg, Behausungen, Heldenfiguren und Fahnen
5. Helden-Porträts (groß und klein), Volkssymbole, Oberflächenteile

### 4 · Feinschliff
- Ausgleich der Werte im Spiel, KI-Verhalten, Übersetzungen (Deutsch zuerst, Englisch)
- Musik und Klänge nach Version 1.0 (wie bei der VCMI-Mod)

## Risiken

- **Upstream-Aktualisierungen**: Je tiefer der Fork, desto aufwendiger das Nachziehen neuer fheroes2-Stände.
  Deshalb bleiben Änderungen möglichst in eigenen Dateien (`engine/src/fheroes2/freusburg/`), in fremden Dateien nur
  kurze Einhängepunkte.
- **Kartenformat**: fh2m-Karten mit Freusburg laufen nur im Fork.
- **Kampagnen** bleiben unverändert; Freusburg ist ein Volk für Einzelszenarien und Zufallskarten.
