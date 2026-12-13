/***************************************************************************
 *   Freusburg – eigenes Volk für fheroes2 (privater Fork)                 *
 *                                                                         *
 *   This program is free software; you can redistribute it and/or modify  *
 *   it under the terms of the GNU General Public License as published by  *
 *   the Free Software Foundation; either version 2 of the License, or     *
 *   (at your option) any later version.                                   *
 ***************************************************************************/

#pragma once

namespace Freusburg::Testkampf
{
    // Testkampf (Arbeitsplan C2, Vorstufe vom 13.12.2026): Statt des Hauptmenüs startet sofort ein Kampf auf Gras,
    // beide Seiten von der KI geführt und sichtbar. Danach endet das Spiel.
    //
    // Aufruf: fheroes2 --testkampf   oder Umgebungsvariable FREUSBURG_TESTKAMPF=1
    //
    // Links (blau, Freusburg): zwei Trupps Bauern – mit dem Testarchiv freusburg_test.agg sind das Grubenkobolde.
    // Rechts (rot): Originale der Stufe 1 und 2 zum Vergleich (Kobold, Halbling, Zwerg).
    void parseArguments( const int argc, char ** argv );

    bool isRequested();

    // Wahr, solange der Testkampf läuft (der Kampf wird dann auch ohne menschlichen Spieler gezeigt).
    bool isRunning();

    void run();
}
