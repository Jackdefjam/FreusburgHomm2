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
    // Schalter für Arbeitsplan A4: Solange isRaceSelectableByDefault false ist, bleibt das Volk im Code vorhanden,
    // erscheint aber weder in der Völkerwahl noch beim Zufallsvolk.
    // Zum Testen vorab: Umgebungsvariable FREUSBURG_TESTVOLK=1 setzen (Startdatei "Freusburg-Test.bat").
    inline constexpr bool isRaceSelectableByDefault = false;

    bool isRaceSelectable();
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
