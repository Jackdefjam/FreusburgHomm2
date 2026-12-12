# Stilrichtung Heroes 2 – ENTWURF

> **Status: Entwurf, nicht abgenommen.** Gilt erst nach Freigabe durch Gregor anhand der Stilstudie
> (Etappe 3.1). Bis dahin sind alle Punkte Arbeitshypothesen, die an Originalbildern geprüft werden.

Die Motive (Wildschweine, Wappen mit drei Keilerköpfen, Burg über der Sieg, Kobolde, Geister, Drache mit blauen
Wächterflammen) kommen aus der VCMI-Mod und ihren abgenommenen Entwürfen. **Neu ist nur die Umsetzung**: Die
Bilder sollen zwischen den Originaleinheiten und -städten von Heroes 2 nicht auffallen.

## 1 · Technische Vorgaben (aus der Engine, nicht verhandelbar)

- Alle Bilder werden auf die **256-Farben-Palette** von Heroes 2 gerechnet. Die Palette stammt aus der eigenen
  `HEROES2.AGG` (`KB.PAL`) und wird nie ins Repository gelegt.
- **Farbwechsel-Bereiche** der Palette (Index 214–241: Wasser, Lava, Glut) nur dort verwenden, wo sich Farben
  bewegen sollen. Für normale Flächen sperrt `tools/palette_tool.py` diese Indizes.
- Bildschirm 640 × 480; Stadtbildschirm **640 × 256**; Kampffeld-Sechseck 44 px breit.
- Schatten sind ein eigener halbdurchsichtiger Bildanteil (Transform-Ebene), keine gemalten Schwarzflächen.

## 2 · Gestaltung (zu prüfen an der Stilstudie)

- Heroes 2 wirkt **heller, wärmer und märchenhafter** als Heroes 3: kräftige Grundfarben, freundlicher Himmel,
  weichere Formen, weniger Detailrauschen.
- Kreaturen: klare, gut lesbare Silhouette in kleiner Größe, größere Farbflächen mit wenigen Abstufungen,
  Licht von oben links. Ob und wie stark dunkle Umrisse eingesetzt werden, wird an Originaleinheiten gemessen
  (die H3-Regel „keine Konturlinien“ der VCMI-Mod gilt hier **nicht** automatisch).
- Größen: Höhe und Breite jeder Einheit an zwei bis drei Originaleinheiten **gleicher Stufe** messen, nicht schätzen.
  1-Feld-Einheiten neben Bauer, Ork, Pikenier; 2-Feld-Einheiten neben Kavallerie, Einhorn; Drachen neben den
  Hexenmeister-Drachen.
- Animationen: Bildzahl und Ablauf (Stehen, Laufen, Angriff oben/vorn/unten, Treffer, Tod, ggf. Schuss) an den
  Originalen derselben Bauart orientieren; keine Zeitwerte erfinden, sondern aus den Originaldaten ablesen.
- Stadtbildschirm: Panorama mit Vorder-, Mittel- und Hintergrund wie die Originalstädte, jedes Gebäude als eigenes
  Bild mit eigener Position, wenige Animationsbilder (Rauch, Wasserrad, Fahnen).

## Umsetzung als Studie (12.12.2026)

Erste Umsetzung am Grubenkobold: `docs/kreaturen/GRUBENKOBOLD.md` (Werkzeug `tools/h2_sprite.py`, Varianten A/B/C).
Die Punkte oben bleiben Entwurf, bis Gregor die Variante gewählt hat und die Messung am Original (C1) vorliegt.

## 3 · Arbeitsweise

1. Messen: Größen, Farbbereiche und Bildzahlen an Originalen (nur lokal, Vergleichsbilder nie committen).
2. Studie A/B/C neben Originalen, vergrößert und in Spielgröße.
3. Abnahme durch Gregor („passt“-Liste), erst dann vollständige Animationsreihen.
4. Einbau, Spieltest, Bericht getrennt nach technischem Test und Spieltest.
