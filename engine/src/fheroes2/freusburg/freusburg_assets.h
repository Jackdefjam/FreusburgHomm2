/***************************************************************************
 *   Freusburg – eigenes Volk für fheroes2 (privater Fork)                 *
 *                                                                         *
 *   This program is free software; you can redistribute it and/or modify  *
 *   it under the terms of the GNU General Public License as published by  *
 *   the Free Software Foundation; either version 2 of the License, or     *
 *   (at your option) any later version.                                   *
 ***************************************************************************/

#pragma once

#include <cstdint>
#include <list>
#include <string>
#include <vector>

namespace Freusburg::Assets
{
    // Eigene Grafik- und Animationsdaten (Arbeitsplan C2, Vorstufe vom 13.12.2026).
    //
    // Die Engine liest Bilder (ICN) und Animationsdaten (BIN) über AGG::getDataFromAggFile(). Liegt im Datenordner
    // ein eigenes Archiv im AGG-Format, haben dessen Einträge Vorrang vor HEROES2X.AGG und HEROES2.AGG. Das Archiv
    // enthält nur eigene Arbeit; es wird mit tools/h2_archiv.py gebaut und nie ins Repository gelegt.
    //
    // freusburg_test.agg ist ein Testarchiv: Es ersetzt vorhandene Einträge (z. B. den Bauern durch den
    // Grubenkobold), damit sich eigene Sprites im echten Kampf prüfen lassen, bevor die eigenen Kreaturen in der
    // Engine stehen. Zum normalen Spielen die Datei entfernen.
    inline constexpr const char * testArchiveName = "freusburg_test.agg";

    // Sucht das Archiv unter den gefundenen AGG-Dateien (Settings::FindFiles( "data", ".agg", false )) und öffnet es.
    void open( const std::list<std::string> & aggFileNames );

    bool isOpen();

    // Leer, wenn das Archiv fehlt oder den Eintrag nicht hat.
    std::vector<uint8_t> read( const std::string & key );
}
