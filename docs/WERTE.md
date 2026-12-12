# Kreaturenwerte (Arbeitsplan B1)

**Status: abgenommen von Gregor am 12.12.2026** („Ja, das passt“): Werte, Ersatz-Fähigkeiten und die zwei neuen
Fähigkeiten (Goldhauer, Schatzdrache), die in Arbeitsplan B3 programmiert werden. Ersetzt den Werte-Entwurf in
`docs/STUFEN.md`.

## Methode

- Grundlage ist die **Stärkeformel der Engine** (`monster_info.cpp: getMonsterBaseStrength`, `monster.cpp:
  GetMonsterStrength`). Die KI bewertet Armeen damit, und sie ist der beste vorhandene Maßstab für „gleich stark“.
  Sie berücksichtigt Angriff, Verteidigung, Schaden, Trefferpunkte, Tempo, Schüsse und bekannte Fähigkeiten.
- `tools/werte_kalibrierung.py` rechnet die Formel nach und prüft sie zuerst an allen **66 Originalkreaturen**
  (Daten aus der Engine: `data/engine/kreaturen_upstream.csv`, erzeugt mit `tools/engine_dump/run.sh dump_monsters`).
  Größte Abweichung: 0,00005. Erst danach werden die Freusburg-Werte berechnet.
- Ziel je Kreatur: Stärke innerhalb der Spanne der sechs Originalvölker gleicher Stufe (Grundformen eher in der
  Mitte, Aufwertungen in der oberen Hälfte) und **Gold je Stärke nahe am Median der Stufe**.
- Wachstum aus VCMI übertragen wie Heroes 2 zu Heroes 3: 14 → 10, 9 → 8, 6 → 5, 4 → 3, 2 → 2, 1 → 1.
- Nicht in der Formel: Fähigkeiten, die die Engine nicht kennt (unten „neu“). Sie machen die Kreatur etwas stärker,
  als die Zahl zeigt.

## Werte

„→“ = Aufwertung. Kristall wird für den Vergleich mit 500 Gold angesetzt.

| Kreatur | St. | Ang. | Vert. | Schaden | TP | Tempo | Schuss | Kosten | Wachstum | Stärke | Stufe: min / Median / max | Gold je Stärke (Median Stufe) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Grubenkobold | 1 | 3 | 2 | 1–2 | 3 | durchschnittlich | – | 40 | 10 | **3.0** | 0.9 / 4.0 / 5.2 | 13.5 (13.3) |
| → Goldhauer | 1 | 4 | 2 | 1–3 | 4 | schnell | – | 60 | 10 | **4.5** | 0.9 / 4.0 / 5.2 | 13.5 (13.3) |
| Gundolf | 2 | 5 | 3 | 2–3 | 10 | langsam | 12 | 150 | 8 | **10.7** | 7.8 / 11.5 / 16.3 | 14.0 (15.4) |
| → Flammenweiser | 2 | 6 | 4 | 2–4 | 12 | durchschnittlich | 24 | 225 | 8 | **16.2** | 7.8 / 11.5 / 16.3 | 13.9 (15.4) |
| Wurzelhüter | 3 | 5 | 8 | 3–4 | 20 | langsam | – | 225 | 5 | **17.5** | 14.1 / 19.9 / 27.6 | 12.9 (13.9) |
| → Wappenhüter | 3 | 6 | 10 | 3–4 | 20 | durchschnittlich | – | 300 | 5 | **23.6** | 14.1 / 19.9 / 27.6 | 12.7 (13.9) |
| Schließergeist | 4 | 7 | 7 | 4–6 | 22 | schnell | – | 350 | 3 | **35.5** | 24.0 / 39.2 / 63.5 | 9.9 (10.7) |
| → Wächtergeist | 4 | 8 | 8 | 5–7 | 26 | sehr schnell | – | 500 | 3 | **46.7** | 24.0 / 39.2 / 63.5 | 10.7 (10.7) |
| Keilerkater | 5 | 10 | 9 | 7–12 | 45 | schnell | – | 500 | 2 | **53.2** | 40.4 / 58.6 / 71.3 | 9.4 (11.1) |
| → Sir Sid | 5 | 11 | 10 | 7–13 | 48 | sehr schnell | – | 700 | 2 | **70.1** | 40.4 / 58.6 / 71.3 | 10.0 (11.1) |
| Gewölbedrache | 6 | 12 | 12 | 25–45 | 200 | schnell | – | 3000 + 1 Kristall | 1 | **346.4** | 102.7 / 237.5 / 504.3 | 10.1 (9.3) |
| → Schatzdrache | 6 | 14 | 14 | 30–50 | 260 | sehr schnell | – | 4000 + 2 Kristall | 1 | **484.8** | 102.7 / 237.5 / 504.3 | 10.3 (9.3) |
| Keilerkeuler | 4 | 9 | 9 | 5–9 | 40 | durchschnittlich | – | 450 | 4 | **39.3** | 24.0 / 39.2 / 63.5 | 11.4 (10.7) |
| → Keilerkrieger | 5 | 10 | 10 | 6–10 | 40 | schnell | 8 | 650 | 3 | **64.8** | 40.4 / 58.6 / 71.3 | 10.0 (11.1) |

Keilerkeuler und Keilerkrieger sind neutral (ohne Behausung in der Stadt), verglichen mit Stufe 4 und 5.

## Gegenprobe: ganze Stadt pro Woche

Voll ausgebaute Burg, je Stufe die stärkste Kreatur, ohne Sonderbauten (Brauerei, Brunnen).

| Volk | Stärke pro Woche | Kosten pro Woche | Gold je Stärke |
|---|---|---|---|
| **Freusburg** | 1057 | 11800 | 11.2 |
| Hexenmeister | 1012 | 10980 | 10.9 |
| Zauberer | 915 | 11300 | 12.3 |
| Barbar | 866 | 9400 | 10.9 |
| Nekromant | 765 | 8250 | 10.8 |
| Ritter | 747 | 7415 | 9.9 |
| Zauberin | 689 | 7300 | 10.6 |

Freusburg liegt 4 % über dem Hexenmeister, bei mittleren Kosten je Stärke. Der Vorsprung kommt vor allem aus der
Aufwertung auf Stufe 1 (Goldhauer), die keine Originalstadt hat. Die Erzquell-Brauerei (+8 Grubenkobolde) kommt in B5
dazu; dort wird sie gegen die Sonderbrunnen der Originalvölker abgeglichen.

## Fähigkeiten

| Kreatur | VCMI-Fähigkeit | Vorschlag Heroes 2 | Art |
|---|---|---|---|
| Goldhauer | übergeht 20 % Verteidigung | übergeht 20 % Verteidigung | **neu** (B3) |
| Gundolf | Schütze | Schütze, 12 Schuss | vorhanden |
| Flammenweiser | kein Entfernungsabzug | **kein Nahkampfabzug** (Heroes 2 kennt keinen Entfernungsabzug, nur Mauer- und Nahkampfabzug) | Ersatz, vorhanden (wie Magier) |
| Flammenweiser, Wächtergeist | immun gegen Feuer | immun gegen Feuerzauber | vorhanden |
| Wurzelhüter, Wappenhüter | Wurzelgriff: hält das Ziel fest | **Lähmen mit 20 %** (Ziel setzt aus, wie der Blick des Zyklopen) | Ersatz, vorhanden |
| Wappenhüter | zusätzliche Vergeltung | **unbegrenzte Vergeltung** (Heroes 2 kennt nur „einmal“ oder „unbegrenzt“) | Ersatz, vorhanden (wie Greif) |
| Schließergeist, Wächtergeist | fliegen, Lebensentzug | fliegen, Lebensentzug | vorhanden (wie Vampirfürst) |
| Schließergeist, Wächtergeist | Geisterleib (weniger Schaden) | entfällt | – |
| Keilerkater, Sir Sid | Sturmangriff | 2 Felder groß; Sturmangriff entfällt (gibt es in Heroes 2 nicht) | vorhanden |
| Sir Sid | immun gegen Sturmangriff | **unbegrenzte Vergeltung** | Ersatz, vorhanden |
| Gewölbe-, Schatzdrache | fliegen, Odem, Drachennatur, immun gegen Magie | Drache: fliegt, 2 Felder, Odem trifft 2 Felder, immun gegen Magie | vorhanden (wie Hexenmeister-Drachen) |
| Schatzdrache | blaue Wächterflammen | blaue Wächterflammen | **neu** (B3) |
| Keilerkrieger | Blitzkugeln (Schuss), zusätzliche Vergeltung, standhaft | Schütze, 8 Schuss; Rest entfällt | vorhanden |

## Änderungen gegenüber dem ersten Entwurf (`STUFEN.md`)

| Kreatur | vorher | jetzt | Grund |
|---|---|---|---|
| Grubenkobold | Ang. 2, langsam | Ang. 3, durchschnittlich | lag unter dem Kobold der Barbaren; „klein und quirlig“ |
| Goldhauer | Ang. 3, durchschnittlich | Ang. 4, schnell | Abstand zur Grundform |
| Flammenweiser | Ang. 7 | Ang. 6 | sonst stärkster Schütze der Stufe |
| Wurzelhüter | 18 TP, sehr langsam | 20 TP, langsam | lag am unteren Rand der Stufe |
| Wappenhüter | 3–5 Schaden, 22 TP, langsam, 275 Gold | 3–4, 20 TP, durchschnittlich, 300 Gold | mit unbegrenzter Vergeltung sonst stärker als der Greif |
| Schließergeist | 300 Gold, Wachstum 4 | 350 Gold, Wachstum 3 | zu billig für seine Stärke; Wachstum nach Umrechnung |
| Wächtergeist | 375 Gold, Wachstum 4 | 500 Gold, Wachstum 3 | wie oben |
| Keilerkater | 6–11, 40 TP, 450 Gold, Wachstum 3 | 7–12, 45 TP, 500 Gold, Wachstum 2 | lag am unteren Rand; Wachstum aus VCMI (2) |
| Sir Sid | 600 Gold, Wachstum 3 | 700 Gold, Wachstum 2 | zu billig; Wachstum aus VCMI (2) |

## Abnahme (12.12.2026)

1. Werte-Tabelle: übernommen.
2. Ersatz-Fähigkeiten (Lähmen statt Festhalten, kein Nahkampfabzug statt kein Entfernungsabzug, unbegrenzte statt
   zusätzlicher Vergeltung; Geisterleib und Sturmangriff entfallen): übernommen.
3. Die zwei neuen Fähigkeiten (Goldhauer „übergeht 20 % Verteidigung“, Schatzdrache „blaue Wächterflammen“) werden in
   B3 programmiert (Gregors „Ja“ so verstanden; bei Bedarf korrigieren).
