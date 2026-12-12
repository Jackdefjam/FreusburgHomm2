/***************************************************************************
 *   Freusburg – eigenes Volk für fheroes2 (privater Fork)                 *
 *                                                                         *
 *   This program is free software; you can redistribute it and/or modify  *
 *   it under the terms of the GNU General Public License as published by  *
 *   the Free Software Foundation; either version 2 of the License, or     *
 *   (at your option) any later version.                                   *
 ***************************************************************************/

#include "freusburg_format.h"

#include <cassert>

#include "serialize.h"

namespace
{
    bool wideRaceFormat{ false };
}

namespace Freusburg
{
    bool isWideRaceFormat()
    {
        return wideRaceFormat;
    }

    RaceFormatScope::RaceFormatScope( const bool isWide )
        : _previous( wideRaceFormat )
    {
        wideRaceFormat = isWide;
    }

    RaceFormatScope::~RaceFormatScope()
    {
        wideRaceFormat = _previous;
    }

    void writeRace( OStreamBase & stream, const uint16_t race )
    {
        if ( wideRaceFormat ) {
            stream << race;
            return;
        }

        // Ein 16-Bit-Wert im 8-Bit-Format wäre ein Fehler der aufrufenden Stelle: Sie hätte das Freusburg-Format wählen müssen.
        assert( !needsWideRace( race ) );
        stream << static_cast<uint8_t>( race );
    }

    uint16_t readRace( IStreamBase & stream )
    {
        if ( wideRaceFormat ) {
            uint16_t race = 0;
            stream >> race;
            return race;
        }

        uint8_t race = 0;
        stream >> race;
        return race;
    }
}
