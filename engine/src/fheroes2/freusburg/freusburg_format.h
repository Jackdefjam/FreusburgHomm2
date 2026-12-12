/***************************************************************************
 *   Freusburg – eigenes Volk für fheroes2 (privater Fork)                 *
 *                                                                         *
 *   This program is free software; you can redistribute it and/or modify  *
 *   it under the terms of the GNU General Public License as published by  *
 *   the Free Software Foundation; either version 2 of the License, or     *
 *   (at your option) any later version.                                   *
 ***************************************************************************/

#pragma once

#include <array>
#include <cstddef>
#include <cstdint>

class IStreamBase;
class OStreamBase;

namespace Freusburg
{
    // Volkswerte in Dateien.
    //
    // Upstream speichert Volksmasken mit 8 Bit; Freusburg braucht Bit 8 (Race::FREU = 0x100). Damit der Fork
    // Versionsnummern und Dateiaufbau von Upstream unverändert übernehmen kann, gibt es pro Dateiart nur eine
    // eigene Kennung:
    //  - Karten (.fh2m): eigenes Magic-Wort, nur wenn die Karte Freusburg enthält. Sonst bleibt die Datei im
    //    Upstream-Format und ist mit dem normalen fheroes2 lesbar.
    //  - Spielstände: eigene Magic-Number, immer. Upstream-Spielstände bleiben ladbar.
    //  - Speicherinterne Ströme (Rückgängig im Editor): immer 16 Bit.
    // Welches Format gerade gelesen oder geschrieben wird, legt RaceFormatScope fest.
    // Laden und Speichern laufen im Hauptthread, ein globaler Zustand genügt.

    inline constexpr std::array<uint8_t, 6> mapMagicWord{ 'h', '2', 'f', 'r', 'b', '\0' };
    inline constexpr uint16_t saveFileMagicNumber{ 0xF503 };

    bool isWideRaceFormat();

    class RaceFormatScope final
    {
    public:
        explicit RaceFormatScope( const bool isWide );
        RaceFormatScope( const RaceFormatScope & ) = delete;
        RaceFormatScope & operator=( const RaceFormatScope & ) = delete;
        ~RaceFormatScope();

    private:
        bool _previous;
    };

    // Ein Volkswert (einzeln oder als Maske), je nach Format 8 oder 16 Bit.
    void writeRace( OStreamBase & stream, const uint16_t race );
    uint16_t readRace( IStreamBase & stream );

    // Feld fester Länge, im selben Aufbau wie der Upstream-Operator für std::array (32-Bit-Länge, dann Elemente).
    template <std::size_t Count>
    void writeRaces( OStreamBase & stream, const std::array<uint16_t, Count> & races );

    template <std::size_t Count>
    void readRaces( IStreamBase & stream, std::array<uint16_t, Count> & races );

    // Volkswerte, die nur mit 16 Bit darstellbar sind.
    inline bool needsWideRace( const uint16_t race )
    {
        return race > 0xFF;
    }
}

#include "freusburg_format_impl.h"
