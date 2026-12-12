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
    // Schalter für Etappe 1 (docs/PORTIERUNGSPLAN.md): Solange false, bleibt das Volk im Code vorhanden,
    // erscheint aber weder in der Völkerwahl noch beim Zufallsvolk. Erst umlegen, wenn Kartenformat,
    // Spielstände und alle "Did you add a new race?"-Stellen Freusburg kennen.
    inline constexpr bool isRaceSelectable = false;
}
