#!/usr/bin/env python3
"""Kalibriert die Freusburg-Kreaturenwerte an den Originalkreaturen (Arbeitsplan B1).

Rechnet die Stärkeformel der Engine nach (monster_info.cpp: getMonsterBaseStrength, monster.cpp:
GetMonsterStrength) und prüft sie zuerst an allen Originalkreaturen aus data/engine/kreaturen_upstream.csv
(erzeugt mit tools/engine_dump/run.sh dump_monsters). Danach Vergleich der Freusburg-Vorschläge je Stufe.

  tools/werte_kalibrierung.py            Tabelle ausgeben
  tools/werte_kalibrierung.py --markdown Tabelle für docs/WERTE.md
  tools/werte_kalibrierung.py --woche    Wochenvergleich der Städte für docs/WERTE.md
"""
import csv
import math
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSV = ROOT / "data" / "engine" / "kreaturen_upstream.csv"

# MonsterAbilityType (monster_info.h)
DOUBLE_HEX, FLYING, DRAGON = 1, 2, 3
DOUBLE_SHOOTING, DOUBLE_MELEE, DOUBLE_DAMAGE_TO_UNDEAD = 10, 11, 12
MAGIC_RESISTANCE, FIRE_SPELL_IMMUNITY, SPELL_CASTER = 13, 16, 21
TWO_CELL_MELEE, UNLIMITED_RETALIATION, ALL_ADJACENT, NO_MELEE_PENALTY, NO_ENEMY_RETALIATION, HP_DRAIN, AREA_SHOT = 23, 24, 25, 26, 27, 28, 29
ENEMY_HALVING, SOUL_EATER = 31, 32
# Spell-IDs (spell.h): Blenden 14, Lähmen 31, Versteinern 72 zählen voll; Fluch 19 und Bannen 24 nur ein Zehntel
STRONG_SPELLS = {14, 31, 72, "paralyze"}
SPEED = {"kriechend": 1, "sehr langsam": 2, "langsam": 3, "durchschnittlich": 4, "schnell": 5, "sehr schnell": 6, "ultraschnell": 7}
SPEED_NAME = {v: k for k, v in SPEED.items()}


def base_strength(c):
    ab = c["abilities"]
    effective_hp = c["hp"] * (1.4 if NO_ENEMY_RETALIATION in ab else 1)
    archer = c["shots"] > 0
    dmg = (c["dmin"] + c["dmax"]) / 2
    if DOUBLE_SHOOTING in ab:
        dmg *= 2
    elif DOUBLE_MELEE in ab:
        dmg *= 2 if NO_ENEMY_RETALIATION in ab else 1.75
    if DOUBLE_DAMAGE_TO_UNDEAD in ab:
        dmg *= 1.15
    if TWO_CELL_MELEE in ab:
        dmg *= 1.2
    if UNLIMITED_RETALIATION in ab:
        dmg *= 1.25
    if ALL_ADJACENT in ab or AREA_SHOT in ab:
        dmg *= 1.3
    special = 1.0
    if archer:
        special += 0.5 if NO_MELEE_PENALTY in ab else 0.4
    if FLYING in ab:
        special += 0.3
    if ENEMY_HALVING in ab:
        special += 1
    if SOUL_EATER in ab:
        special += 2
    if HP_DRAIN in ab:
        special += 0.3
    if SPELL_CASTER in ab:
        pct, spell = c["spell"]
        special += pct / 100 if spell in STRONG_SPELLS else pct / 1000
    diff = c["speed"] - 4
    special += diff * 0.1 if diff < 0 else diff * 0.05
    return math.sqrt(dmg * effective_hp) * special


def strength(c):
    return (1 + c["attack"] * 0.1 + c["defense"] * 0.05) * base_strength(c)


def load_originals():
    out = []
    for r in csv.DictReader(CSV.open(encoding="utf-8"), delimiter=";"):
        abilities, spell = set(), (0, 0)
        for a in filter(None, r["abilities"].split(",")):
            t, p, v = map(int, a.split(":"))
            abilities.add(t)
            if t == SPELL_CASTER:
                spell = (p, v)
        c = {k: int(r[k]) for k in ("level", "attack", "defense", "dmin", "dmax", "hp", "speed", "shots", "gold", "growth")}
        c.update(name=r["name"], race=r["race"].replace("race|", ""), abilities=abilities, spell=spell, engine=float(r["strength"]))
        c["rare"] = sum(int(r[k]) for k in ("wood", "mercury", "ore", "sulfur", "crystal", "gems"))
        out.append(c)
    return out


def F(name, level, a, d, dmin, dmax, hp, speed, shots, gold, growth, abilities=(), spell=(0, 0), rare=0, upgrade=False, note=""):
    return dict(name=name, level=level, attack=a, defense=d, dmin=dmin, dmax=dmax, hp=hp, speed=SPEED[speed], shots=shots, gold=gold,
                growth=growth, abilities=set(abilities), spell=spell, rare=rare, upgrade=upgrade, note=note)


# Vorschlag B1 (Stand 12.12.2026). Fähigkeiten mit fheroes2-Gegenstück; "neu" = muss in B3 programmiert werden,
# geht nicht in die Stärkeformel ein (die Engine kennt sie nicht).
FREUSBURG = [
    F("Grubenkobold", 1, 3, 2, 1, 2, 3, "durchschnittlich", 0, 40, 10),
    F("Goldhauer", 1, 4, 2, 1, 3, 4, "schnell", 0, 60, 10, upgrade=True, note="neu: übergeht 20 % Verteidigung"),
    F("Gundolf", 2, 5, 3, 2, 3, 10, "langsam", 12, 150, 8),
    F("Flammenweiser", 2, 6, 4, 2, 4, 12, "durchschnittlich", 24, 225, 8, [NO_MELEE_PENALTY, FIRE_SPELL_IMMUNITY], upgrade=True),
    F("Wurzelhüter", 3, 5, 8, 3, 4, 20, "langsam", 0, 225, 5, [SPELL_CASTER], spell=(20, "paralyze")),
    F("Wappenhüter", 3, 6, 10, 3, 4, 20, "durchschnittlich", 0, 300, 5, [SPELL_CASTER, UNLIMITED_RETALIATION], spell=(20, "paralyze"), upgrade=True),
    F("Schließergeist", 4, 7, 7, 4, 6, 22, "schnell", 0, 350, 3, [FLYING, HP_DRAIN]),
    F("Wächtergeist", 4, 8, 8, 5, 7, 26, "sehr schnell", 0, 500, 3, [FLYING, HP_DRAIN, FIRE_SPELL_IMMUNITY], upgrade=True),
    F("Keilerkater", 5, 10, 9, 7, 12, 45, "schnell", 0, 500, 2, [DOUBLE_HEX]),
    F("Sir Sid", 5, 11, 10, 7, 13, 48, "sehr schnell", 0, 700, 2, [DOUBLE_HEX, UNLIMITED_RETALIATION], upgrade=True),
    F("Gewölbedrache", 6, 12, 12, 25, 45, 200, "schnell", 0, 3000, 1, [DRAGON, DOUBLE_HEX, FLYING, MAGIC_RESISTANCE, TWO_CELL_MELEE], rare=1),
    F("Schatzdrache", 6, 14, 14, 30, 50, 260, "sehr schnell", 0, 4000, 1, [DRAGON, DOUBLE_HEX, FLYING, MAGIC_RESISTANCE, TWO_CELL_MELEE], rare=2,
      upgrade=True, note="neu: blaue Wächterflammen"),
    # neutral (ohne Behausung in der Stadt), Stufe nach Heroes-2-Neutralen
    F("Keilerkeuler", 4, 9, 9, 5, 9, 40, "durchschnittlich", 0, 450, 4),
    F("Keilerkrieger", 5, 10, 10, 6, 10, 40, "schnell", 8, 650, 3, upgrade=True, note="Blitzkugeln als Schuss"),
]

# Neutrale Originale stehen in der Engine unter "Neutral"; Vergleich je Stufe nur mit Stadtkreaturen.
TOWN_RACES = {"Knight", "Barbarian", "Sorceress", "Warlock", "Wizard", "Necromancer"}


def band(originals, level):
    vals = sorted(c for c in originals if c["level"] == level and c["race"] in TOWN_RACES)
    return vals


def weekly(originals):
    """Stärke und Kosten einer voll ausgebauten Burg pro Woche (je Stufe die stärkste Kreatur, ohne Sonderbauten)."""
    out = {}
    groups = {race: [c for c in originals if c["race"] == race] for race in TOWN_RACES}
    groups["Freusburg"] = [c for c in FREUSBURG if c["name"] not in ("Keilerkeuler", "Keilerkrieger")]
    for race, cs in groups.items():
        tot = gold = 0.0
        for lvl in range(1, 7):
            best = max((c for c in cs if c["level"] == lvl), key=strength)
            tot += best["growth"] * strength(best)
            gold += best["growth"] * (best["gold"] + 500 * best["rare"])
        out[race] = (tot, gold)
    return out


def main() -> int:
    originals = load_originals()
    worst = max(abs(strength(c) - c["engine"]) for c in originals)
    if worst > 0.01:
        print(f"Formel stimmt nicht mit der Engine überein (Abweichung {worst:.3f})")
        return 1

    md = "--markdown" in sys.argv
    if not md and "--woche" not in sys.argv:
        print(f"Formel geprüft an {len(originals)} Originalkreaturen, größte Abweichung {worst:.5f}\n")

    rows = []
    for c in FREUSBURG:
        lvl = c["level"]
        same = [o for o in originals if o["level"] == lvl and o["race"] in TOWN_RACES]
        s = [strength(o) for o in same]
        st = strength(c)
        rank = sum(1 for v in s if v < st)
        gps = (c["gold"] + 500 * c["rare"]) / st
        gps_orig = statistics.median((o["gold"] + 500 * o["rare"]) / strength(o) for o in same)
        rows.append((c, st, min(s), statistics.median(s), max(s), rank, len(s), gps, gps_orig))

    week = weekly(originals)
    if "--woche" in sys.argv:
        print("| Volk | Stärke pro Woche | Kosten pro Woche | Gold je Stärke |")
        print("|---|---|---|---|")
        for race, (t, g) in sorted(week.items(), key=lambda x: -x[1][0]):
            name = {"Knight": "Ritter", "Barbarian": "Barbar", "Sorceress": "Zauberin", "Warlock": "Hexenmeister", "Wizard": "Zauberer",
                    "Necromancer": "Nekromant"}.get(race, "**Freusburg**")
            print(f"| {name} | {t:.0f} | {g:.0f} | {g / t:.1f} |")
        return 0

    if md:
        print("| Kreatur | St. | Ang. | Vert. | Schaden | TP | Tempo | Schuss | Kosten | Wachstum | Stärke | Stufe: min / Median / max | Gold je Stärke (Median Stufe) |")
        print("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
        for c, st, lo, med, hi, rank, n, gps, gpo in rows:
            cost = f"{c['gold']}" + (f" + {c['rare']} Kristall" if c["rare"] else "")
            print(f"| {'→ ' if c['upgrade'] else ''}{c['name']} | {c['level']} | {c['attack']} | {c['defense']} | {c['dmin']}–{c['dmax']} | {c['hp']} | "
                  f"{SPEED_NAME[c['speed']]} | {c['shots'] or '–'} | {cost} | {c['growth']} | **{st:.1f}** | {lo:.1f} / {med:.1f} / {hi:.1f} | {gps:.1f} ({gpo:.1f}) |")
        return 0

    for c, st, lo, med, hi, rank, n, gps, gpo in rows:
        print(f"{c['name']:15} St{c['level']} Stärke {st:7.1f}  Stufe {lo:6.1f}/{med:6.1f}/{hi:6.1f}  Platz {rank + 1:>2}/{n + 1}  "
              f"Gold/Stärke {gps:5.1f} (Stufe {gpo:5.1f})  {c['note']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
