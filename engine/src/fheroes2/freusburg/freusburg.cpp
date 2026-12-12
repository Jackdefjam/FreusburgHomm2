/***************************************************************************
 *   Freusburg – eigenes Volk für fheroes2 (privater Fork)                 *
 *                                                                         *
 *   This program is free software; you can redistribute it and/or modify  *
 *   it under the terms of the GNU General Public License as published by  *
 *   the Free Software Foundation; either version 2 of the License, or     *
 *   (at your option) any later version.                                   *
 ***************************************************************************/

#include "freusburg.h"

#include <cstdlib>
#include <cstring>

namespace Freusburg
{
    bool isRaceSelectable()
    {
        if ( isRaceSelectableByDefault ) {
            return true;
        }

        // Einmal beim ersten Aufruf lesen; die Einstellung gilt für die ganze Sitzung.
        static const bool enabledForTesting = []() {
            const char * value = std::getenv( "FREUSBURG_TESTVOLK" );
            return value != nullptr && std::strcmp( value, "1" ) == 0;
        }();

        return enabledForTesting;
    }
}
