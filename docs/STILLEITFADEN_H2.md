# Stilleitfaden Heroes of Might and Magic II

> **Vorgabe von Gregor, 13.12.2026.** Grundlage aller grafischen Entscheidungen im Projekt. Der Text ist unverändert
> übernommen, nur als Markdown gegliedert. Wie die Regeln umgesetzt werden und wo Messungen an den Originalen
> abweichen, steht in `docs/STIL_H2.md`.

## 1. Farbe und Palette

- **Hohe Sättigung und Märchen-Kontrast:** Die Farbgebung ist kräftig, warm und bewusst nicht fotorealistisch.
  Selbst düstere Fraktionen wie die Nekropolis nutzen helle Knochenweiß-, Violett-, Gold- und leuchtende Türkistöne
  statt eines reinen Schwarz-in-Schwarz-Schemas.
- **Fraktions- und Upgrade-Codierung:** Jede Fraktion besitzt einen wiedererkennbaren Grundton, während
  Einheiten-Upgrades (z. B. Dwarf zu Battle Dwarf oder Green Dragon zu Red/Black Dragon) primär über markante
  Farbwechsel der Rüstung, Haut oder Schuppen sowie zusätzliche Detail-Akzente differenziert werden.
- **Begrenzte Farbrampen:** Bedingt durch die gemeinsame 256-Farben-Systempalette teilen sich viele Sprites dieselben
  Grundfarbrampen (z. B. für Haut, Stahl, Gold, Holz und Leder).

## 2. Outlines (Konturen)

- **Geschlossene Außenlinien:** Fast alle Kampf-Sprites besitzen eine durchgehende, 1 Pixel breite dunkle Außenkontur
  (meist tiefes Schwarz oder sehr dunkles Braun/Blau). Diese trennt die Figur scharf von den oft detailreichen,
  grasgrünen oder sandigen Schlachtfeld-Hintergründen.
- **Sel-Outlining im Inneren:** Innerhalb der Silhouette werden keine harten schwarzen Linien verwendet. Stattdessen
  trennen abgedunkelte Varianten der jeweiligen Materialfarbe (Sel-Outlining) Muskelpartien, Rüstungsplatten und
  Faltenwürfe voneinander.

## 3. Schattierung und Lichtsetzung

- **Konsistente Lichtquelle:** Das Licht fällt standardmäßig von oben vorne (leicht seitlich versetzt) auf die Figuren.
- **Glattes Shading statt starkem Dithering:** Statt großflächiger Schachbrettmuster (Dithering) nutzen die Künstler
  weiche, mehrstufige Farbabstufungen (3 bis 5 Helligkeitsstufen pro Material). Das verleiht Rüstungen, Muskeln und
  Flügeln ein fast gemaltes, plastisches Volumen.
- **Glanzlichter (Specular Highlights):** Metallische Oberflächen (Rüstungen der Paladine, Titanen oder Kreuzritter)
  erhalten harte, einzelne weiße oder hellgelbe Glanzpixel an den Kanten.
- **Bodenschatten:** Jede Einheit wirft einen halbtransparenten, dunkelgrauen Schatten direkt unter ihre Füße, der sie
  visuell auf dem Hexfeld verankert.

## 4. Pixel-Technik und Detailgrad

- **Manuelles Pixel-Placement:** Jeder Pixel ist gezielt gesetzt; es gibt kein automatisches Anti-Aliasing
  (Kantenglättung) nach außen, da die Sprites gegen unterschiedliche Hintergründe freigestellt werden müssen.
- **Lesbarkeit vor Realismus:** Wichtige Erkennungsmerkmale wie Waffen, Flügel, Hörner oder Zauberstäbe sind leicht
  vergrößert und vom Körper abgespreizt, damit die Silhouette auf einen Blick erfassbar bleibt.
- **Comic-hafte Proportionen:** Figuren weisen leicht überzeichnete, heroische oder karikaturhafte Proportionen auf
  (breite Schultern, markante Gesichtszüge, kräftige Hände), was den eigenständigen Charme gegenüber späteren Teilen
  ausmacht.

## 5. Größe, Perspektive und Proportionen

- **Auflösung und Raster:** Das Spiel läuft nativ in 640×480 Pixeln. Ein einzelnes Hexfeld auf dem Schlachtfeld ist
  ca. 44–45 Pixel breit und etwa 42 Pixel hoch.
- **Sprite-Dimensionen:**
  - 1-Feld-Einheiten (z. B. Peasant, Sprite, Dwarf): ca. 35–55 Pixel breit und 45–75 Pixel hoch (sie ragen deutlich
    über die obere Grenze ihres Hexfelds hinaus).
  - 2-Feld-Einheiten (z. B. Cavalry, Hydra, Dragons, Titans): ca. 75–110 Pixel breit und 75–105 Pixel hoch.
- **Perspektive:** Die Kampfsprites stehen in einer klassischen Seitenansicht mit leichter 3/4-Drehung zum Betrachter,
  während das Hexfeld selbst in einer steilen Vogelperspektive (ca. 45 Grad) dargestellt ist. Auf der Abenteuerkarte
  sind die Sprites deutlich kleiner (ca. 32×32 bis 48×48 Pixel) und stärker abstrahiert.

## 6. Animationen

- **Handgezeichnete Frame-by-Frame-Animation:** Jede Bewegungsphase wurde einzeln gepixelt, ohne
  Skelett-Interpolation.
- **Feste Animationszustände:** Ein typisches Kampf-Sprite umfasst mehrere klar getrennte Sets (wie im Sprite-Sheet des
  Battle Dwarf erkennbar):
  - Idle / Fidget (2–5 Frames): Subtiles Atmen, Wippen oder kurzes Ausholen mit der Waffe in Warteposition.
  - Bewegung / Fliegen (6–8 Frames): Flüssiger Lauf- oder Flugzyklus; bei fliegenden Einheiten wird zusätzlich ein
    Abhebe- und Lande-Übergang animiert.
  - Nahkampf-Angriff (5–8 Frames): Unterteilt in horizontale, leicht nach oben gerichtete und leicht nach unten
    gerichtete Schläge, passend zu den angrenzenden Hexfeldern.
  - Fernkampf / Zauber (4–6 Frames): Eigenständige Aushol- und Abschussbewegung (z. B. Bogen spannen oder Blitz
    schleudern), ergänzt durch separate Projektil-Sprites.
  - Trefferreaktion (2–3 Frames) & Tod (4–6 Frames): Kurzes Zurückzucken bei Schaden sowie eine dramatische Fall- oder
    Auflösungsanimation beim Besiegen der Einheit.
- **Smear-Frames:** Schnelle Waffen- oder Krallenhiebe nutzen gezielte Bewegungsunschärfe-Pixel (weiße oder hellblaue
  Schweife), um trotz niedriger Bildrate Wucht und Geschwindigkeit zu vermitteln.

## Zusammenfassende Stil-Merkmale

| Merkmal | Ausprägung in Heroes of Might and Magic II |
|---|---|
| Farbpalette | 256-Farben-VGA, hochgesättigt, kontrastreich, märchenhaft |
| Konturen | Durchgehende 1-px schwarze/dunkle Außenlinie + Sel-Outlining innen |
| Shading | Weiche 3–5-stufige Farbrampen, kaum Dithering, harte Glanzpunkte |
| Größe (Kampf) | ~40×65 px (1-Hex-Einheiten) bis ~100×100 px (2-Hex-Einheiten) |
| Perspektive | 3/4-Seitenansicht der Figuren auf einer 45°-Hexfeld-Ebene |
| Animation | Traditionelle Frame-by-Frame-Pixelanimation inkl. Richtungsangriffen |
