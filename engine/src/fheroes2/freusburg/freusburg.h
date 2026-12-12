/***************************************************************************
 *   Freusburg – siebtes Volk für fheroes2 (privater Fork)                 *
 *                                                                         *
 *   This program is free software; you can redistribute it and/or modify  *
 *   it under the terms of the GNU General Public License as published by  *
 *   the Free Software Foundation; either version 2 of the License, or     *
 *   (at your option) any later version.                                   *
 ***************************************************************************/

#pragma once

namespace Freusburg
{
    // Arbeitsplan A4 (12.12.2026, nach Gregors Spieltest): Freusburg steht in der Völkerwahl und kann beim
    // Zufallsvolk gezogen werden. Zur Fehlersuche auf false setzen: Dann bleibt das Volk im Code, ist aber versteckt.
    inline constexpr bool isRaceSelectable = true;
}

#include "race.h"

namespace Freusburg
{
    // Platzhalter bis Arbeitsplan Phase B: Wo Freusburg noch keine eigenen Daten hat (Gebäudekosten, Grafik,
    // Kreaturen), verhält es sich wie der Ritter. Jede Verwendung ist mit "FREUSBURG: Platzhalter" markiert
    // und wird ersetzt, sobald die eigenen Daten da sind.
    inline int placeholderRace( const int race )
    {
        return race == Race::FREU ? Race::KNGT : race;
    }
}
