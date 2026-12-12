# Kreaturen: Zuordnung auf 6 Heroes-2-Stufen

Beschluss vom 12.12.2026: **Drache oben, Ruby raus.** Grundlage sind die Kreaturen der VCMI-Mod 1.0.2
(`freusburg-VCMI`, `Freusburg/content/config/freusburg/creatures/`).

| H2-Stufe | Grundform → Aufwertung | VCMI-Stufe | Behausung (VCMI) | H2-Vergleich gleicher Stufe |
|---|---|---|---|---|
| 1 | Grubenkobold → Goldhauer | 1 | Erzstollen | Bauer, Kobold, Halbling |
| 2 | Gundolf → Flammenweiser (Schützen) | 2 | Bettlerkate | Bogenschütze, Ork, Wildschwein |
| 3 | Wurzelhüter → Wappenhüter | 3 | Wurzelhain | Pikenier, Wolf, Eisengolem |
| 4 | Schließergeist → Wächtergeist (fliegt) | 4 | Gewölbekapelle | Schwertkämpfer, Druide, Vogel Roch |
| 5 | Keilerkater → Sir Sid | 6 | Rittergut | Kavallerie, Einhorn, Magier |
| 6 | Gewölbedrache → Schatzdrache | 7 | Schatzgewölbe | Paladin, Phönix, Drachen, Titan |

**Fallen heraus:** Ruby/Mecha-Ruby (Beschluss). Offen: Keilerkeuler → Keilerkrieger (VCMI-Stufe 5),
Magier und Dampfhammer (in VCMI nur über Heldenspezialisierung; Heroes 2 kennt keine Aufwertung durch Helden).

## Werte: Entwurf auf Heroes-2-Maßstab

Heroes 2 rechnet mit kleineren Zahlen als Heroes 3 (Drachen um 200–300 Trefferpunkte, Stufe 1 mit 1–3). Die Werte
unten sind ein **Entwurf** aus den VCMI-Werten, umgerechnet an den Originaleinheiten gleicher Stufe. Sie werden im
Spieltest angepasst und erst dann in `monster_info.cpp` festgeschrieben.

| Kreatur | Ang. | Vert. | Schaden | TP | Tempo | Kosten | Wachstum/Woche | Fähigkeiten (fheroes2-Entsprechung) |
|---|---|---|---|---|---|---|---|---|
| Grubenkobold | 2 | 2 | 1–2 | 3 | langsam | 40 | 10 | – |
| Goldhauer | 3 | 2 | 1–3 | 4 | durchschnittlich | 60 | 10 | durchdringt 20 % Verteidigung (neu) |
| Gundolf | 5 | 3 | 2–3 | 10 | langsam | 150 | 8 | Schütze, 12 Schuss |
| Flammenweiser | 7 | 4 | 2–4 | 12 | durchschnittlich | 225 | 8 | Schütze, 24 Schuss, kein Entfernungsabzug, immun gegen Feuer |
| Wurzelhüter | 5 | 8 | 3–4 | 18 | sehr langsam | 225 | 5 | Wurzelgriff: Ziel kann sich nicht bewegen (neu) |
| Wappenhüter | 6 | 10 | 3–5 | 22 | langsam | 275 | 5 | Wurzelgriff, zweimal Vergeltung |
| Schließergeist | 7 | 7 | 4–6 | 22 | schnell | 300 | 4 | fliegt, Lebensentzug |
| Wächtergeist | 8 | 8 | 5–7 | 26 | sehr schnell | 375 | 4 | fliegt, Lebensentzug, immun gegen Feuer |
| Keilerkater | 10 | 9 | 6–11 | 40 | schnell | 450 | 3 | 2 Felder groß |
| Sir Sid | 11 | 10 | 7–13 | 48 | sehr schnell | 600 | 3 | 2 Felder groß, unbegrenzte Vergeltung |
| Gewölbedrache | 12 | 12 | 25–45 | 200 | schnell | 3000 + 1 Kristall | 1 | Drache: fliegt, 2 Felder, Odem, immun gegen Magie |
| Schatzdrache | 14 | 14 | 30–50 | 260 | sehr schnell | 4000 + 2 Kristall | 1 | wie oben, blaue Wächterflammen (Odem mit Brand) |

„Neu“ heißt: Diese Fähigkeit gibt es in Heroes 2 nicht; sie wird als eigene `MonsterAbilityType` im Fork ergänzt
oder durch eine vorhandene ersetzt. Das entscheidet Gregor beim Bau der Etappe 2.

## Offene Fragen

1. Bleibt Keilerkeuler → Keilerkrieger als **neutrale** Kreatur (wie Geist, Medusa, Elementare) im Spiel?
2. Magier und Dampfhammer: neutral, ganz raus, oder später?
3. Welche Stufen haben eine Aufwertung? Im Original haben nicht alle Behausungen eine (Ritter 5 von 6,
   Hexenmeister mit zwei Drachen-Aufwertungen). Der Entwurf oben gibt allen sechs Stufen eine Aufwertung.
4. Heldenklasse: Heroes 2 kennt **eine** Klasse pro Volk. Burgvogt (Macht) oder Steinweiser (Magie)?
