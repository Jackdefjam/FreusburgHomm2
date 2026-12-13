/***************************************************************************
 *   Freusburg – eigenes Volk für fheroes2 (privater Fork)                 *
 *                                                                         *
 *   This program is free software; you can redistribute it and/or modify  *
 *   it under the terms of the GNU General Public License as published by  *
 *   the Free Software Foundation; either version 2 of the License, or     *
 *   (at your option) any later version.                                   *
 ***************************************************************************/

#include "freusburg_assets.h"

#include "agg_file.h"
#include "logging.h"
#include "tools.h"

namespace
{
    fheroes2::AGGFile ownArchive;

    bool endsWith( const std::string & text, const std::string & ending )
    {
        return text.size() >= ending.size() && text.compare( text.size() - ending.size(), ending.size(), ending ) == 0;
    }
}

namespace Freusburg::Assets
{
    void open( const std::list<std::string> & aggFileNames )
    {
        const std::string wanted = std::string( "/" ) + testArchiveName;

        for ( const std::string & path : aggFileNames ) {
            const std::string lowerPath = StringLower( path );
            if ( !endsWith( lowerPath, wanted ) && !endsWith( lowerPath, std::string( "\\" ) + testArchiveName ) ) {
                continue;
            }

            if ( ownArchive.open( path ) ) {
                VERBOSE_LOG( "Freusburg: eigenes Archiv " << path << " geladen, seine Einträge haben Vorrang." )
            }
            else {
                ERROR_LOG( "Freusburg: eigenes Archiv " << path << " ist nicht lesbar." )
            }
            return;
        }
    }

    bool isOpen()
    {
        return ownArchive.isGood();
    }

    std::vector<uint8_t> read( const std::string & key )
    {
        if ( !ownArchive.isGood() ) {
            return {};
        }

        return ownArchive.read( key );
    }
}
