/***************************************************************************
 *   Freusburg – eigenes Volk für fheroes2 (privater Fork)                 *
 *                                                                         *
 *   This program is free software; you can redistribute it and/or modify  *
 *   it under the terms of the GNU General Public License as published by  *
 *   the Free Software Foundation; either version 2 of the License, or     *
 *   (at your option) any later version.                                   *
 ***************************************************************************/

#pragma once

#include "serialize.h"

namespace Freusburg
{
    template <std::size_t Count>
    void writeRaces( OStreamBase & stream, const std::array<uint16_t, Count> & races )
    {
        stream.put32( static_cast<uint32_t>( Count ) );
        for ( const uint16_t race : races ) {
            writeRace( stream, race );
        }
    }

    template <std::size_t Count>
    void readRaces( IStreamBase & stream, std::array<uint16_t, Count> & races )
    {
        races = {};

        if ( stream.get32() != Count ) {
            stream.setFail();
            return;
        }

        for ( uint16_t & race : races ) {
            race = readRace( stream );
        }
    }
}
