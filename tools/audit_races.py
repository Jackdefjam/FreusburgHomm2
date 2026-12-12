#!/usr/bin/env python3
"""Findet switch-Blöcke über Völker, in denen Race::FREU fehlt.

  tools/audit_races.py            -> Liste; Rückgabewert 1, wenn etwas fehlt
Ein switch zählt als Volks-switch, wenn er mindestens zwei Fälle aus KNGT/BARB/SORC/WRLK/WZRD/NECR hat
(case Race::X oder innerhalb von race.cpp case X).
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "engine" / "src" / "fheroes2"
# Bewusst ohne Freusburg, mit Begründung:
ALLOWED = {
    # getHeroIdRangeForRace: nur für die sechs Originalvölker aufgerufen; Freusburg-Helden folgen in Arbeitsplan B7,
    # bis dahin bietet die Taverne Helden anderer Völker an (AllHeroes::GetHeroForHire).
    ("heroes/heroes.cpp", "getHeroIdRangeForRace"),
    # Kampagnen bleiben unverändert (docs/PORTIERUNGSPLAN.md).
    ("game/game_campaign.cpp", None),
}
RACES = ("KNGT", "BARB", "SORC", "WRLK", "WZRD", "NECR")
CASE = re.compile(r"\bcase\s+(?:Race::)?(KNGT|BARB|SORC|WRLK|WZRD|NECR|FREU|MULT|RAND|NONE)\s*:")


def strip(text: str) -> str:
    text = re.sub(r"//[^\n]*", "", text)
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    return re.sub(r'"(?:\\.|[^"\\])*"', '""', text)


def switches(text: str):
    for m in re.finditer(r"\bswitch\s*\(", text):
        i = text.find("{", m.end())
        depth, j = 0, i
        while j < len(text):
            if text[j] == "{":
                depth += 1
            elif text[j] == "}":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        body = text[i:j]
        # nur Fälle der obersten Ebene dieses switch
        top, d = [], 0
        for k, ch in enumerate(body):
            if ch == "{":
                d += 1
            elif ch == "}":
                d -= 1
            if d == 1 and body.startswith("case", k):
                mm = CASE.match(body, k)
                if mm:
                    top.append(mm.group(1))
        yield m.start(), top


def main() -> int:
    missing = 0
    for path in sorted(ROOT.rglob("*.cpp")):
        if "freusburg" in path.parts:
            continue
        rel = str(path.relative_to(ROOT))
        raw = path.read_text(encoding="utf-8", errors="replace")
        text = strip(raw)
        for pos, labels in switches(text):
            if sum(1 for r in RACES if r in labels) >= 2 and "FREU" not in labels:
                line = text.count("\n", 0, pos) + 1
                before = text[max(0, text.rfind("\n\n", 0, pos) - 2000):pos]
                if any(f == rel and (fn is None or fn in before) for f, fn in ALLOWED):
                    continue
                print(f"{rel}:~{line}  Fälle: {', '.join(labels)}")
                missing += 1
    print(f"\n{missing} Volks-switch(es) ohne Freusburg")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
