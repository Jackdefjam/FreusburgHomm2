// Prüft das Speicherformat der Volkswerte (Etappe A2, docs/ARBEITSPLAN.md).
// Wird mit tests/run_format_tests.sh gebaut und ausgeführt.

#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iterator>
#include <string>
#include <vector>

#include "freusburg_format.h"
#include "map_format_info.h"
#include "maps_fileinfo.h"
#include "race.h"
#include "serialize.h"

namespace
{
    int failures = 0;

    void check( const bool condition, const char * what )
    {
        std::printf( "%s  %s\n", condition ? "ok  " : "FEHL", what );
        if ( !condition ) {
            ++failures;
        }
    }

    std::vector<uint8_t> readFile( const std::string & path )
    {
        std::ifstream f( path, std::ios::binary );
        return { std::istreambuf_iterator<char>( f ), std::istreambuf_iterator<char>() };
    }

    std::string magicOf( const std::string & path )
    {
        const std::vector<uint8_t> data = readFile( path );
        return std::string( data.begin(), data.begin() + 5 );
    }

    Maps::Map_Format::MapFormat makeMap()
    {
        Maps::Map_Format::MapFormat map;
        map.width = 36;
        map.tiles.resize( 36 * 36 );
        map.name = "Testkarte";
        // Upstream lädt keine Karten unter 512 Byte; die Beschreibung steht unkomprimiert im Kartenkopf.
        map.description = std::string( 600, 'x' );
        map.playerRace = { Race::KNGT, Race::NECR, Race::RAND, 0, 0, 0 };
        Maps::Map_Format::HeroMetadata hero;
        hero.race = Race::WZRD;
        map.heroMetadata[42] = hero;
        return map;
    }
}

int main( int argc, char ** argv )
{
    const std::string dir = argc > 1 ? argv[1] : ".";

    // 1. Karte ohne Freusburg: Upstream-Magic, Werte bleiben erhalten.
    {
        const Maps::Map_Format::MapFormat map = makeMap();
        const std::string path = dir + "/ohne_freusburg.fh2m";
        check( Maps::Map_Format::saveMap( path, map ), "Karte ohne Freusburg speichern" );
        check( magicOf( path ) == "h2map", "Karte ohne Freusburg hat Upstream-Kennung h2map" );

        Maps::Map_Format::MapFormat loaded;
        check( Maps::Map_Format::loadMap( path, loaded ), "Karte ohne Freusburg laden" );
        check( loaded.playerRace == map.playerRace, "Spielervölker unverändert" );
        check( loaded.heroMetadata[42].race == Race::WZRD, "Heldenvolk unverändert" );

        Maps::Map_Format::BaseMapFormat base;
        check( Maps::Map_Format::loadBaseMap( path, base ), "Kartenkopf laden (Kartenliste)" );
        check( base.playerRace == map.playerRace, "Kartenkopf: Spielervölker unverändert" );
    }

    // 2. Karte mit Freusburg: eigene Magic, 16-Bit-Werte überstehen Speichern und Laden.
    {
        Maps::Map_Format::MapFormat map = makeMap();
        map.playerRace[3] = Race::FREU;
        map.heroMetadata[7].race = Race::FREU;
        const std::string path = dir + "/mit_freusburg.fh2m";
        check( Maps::Map_Format::saveMap( path, map ), "Karte mit Freusburg speichern" );
        check( magicOf( path ) == "h2frb", "Karte mit Freusburg hat Kennung h2frb" );

        Maps::Map_Format::MapFormat loaded;
        check( Maps::Map_Format::loadMap( path, loaded ), "Karte mit Freusburg laden" );
        check( loaded.playerRace == map.playerRace, "Spielervölker inkl. Freusburg erhalten" );
        check( loaded.heroMetadata[7].race == Race::FREU, "Freusburg-Held erhalten" );
        check( loaded.heroMetadata[42].race == Race::WZRD, "anderer Held unverändert" );

        Maps::Map_Format::BaseMapFormat base;
        check( Maps::Map_Format::loadBaseMap( path, base ), "Kartenkopf mit Freusburg laden" );
        check( base.playerRace[3] == Race::FREU, "Kartenkopf zeigt Freusburg" );
    }

    // 3. Speicherinterner Strom (Rückgängig im Editor).
    {
        Maps::Map_Format::MapFormat map = makeMap();
        map.playerRace[0] = Race::FREU;
        RWStreamBuf buf;
        buf.setBigendian( true );
        check( Maps::Map_Format::saveMap( buf, map ), "Strom speichern" );
        Maps::Map_Format::MapFormat loaded;
        check( Maps::Map_Format::loadMap( buf, loaded ), "Strom laden" );
        check( loaded.playerRace[0] == Race::FREU, "Strom: Freusburg erhalten" );
    }

    // 4. Spielstand-Kopf (Maps::FileInfo): 16 Bit im Freusburg-Spielstand, 8 Bit im Upstream-Spielstand.
    {
        Maps::FileInfo info;
        info.Reset();
        info.races[0] = Race::FREU;
        info.races[1] = Race::BARB;
        RWStreamBuf buf;
        buf.setBigendian( true );
        {
            const Freusburg::RaceFormatScope wide( true );
            buf << info;
            Maps::FileInfo loaded;
            buf >> loaded;
            check( !buf.fail() && loaded.races[0] == Race::FREU && loaded.races[1] == Race::BARB, "Spielstand-Kopf mit Freusburg (16 Bit)" );
        }

        info.races[0] = Race::KNGT;
        RWStreamBuf narrow;
        narrow.setBigendian( true );
        narrow << info;
        Maps::FileInfo loaded;
        narrow >> loaded;
        check( !narrow.fail() && loaded.races[0] == Race::KNGT && loaded.races[1] == Race::BARB, "Spielstand-Kopf im Upstream-Format (8 Bit)" );
    }

    // 5. Nach jedem Vorgang ist wieder das 8-Bit-Format aktiv.
    check( !Freusburg::isWideRaceFormat(), "Formatschalter nach allen Vorgängen zurückgesetzt" );

    std::printf( failures == 0 ? "\nAlle Prüfungen bestanden.\n" : "\n%d Prüfung(en) fehlgeschlagen.\n", failures );
    return failures == 0 ? EXIT_SUCCESS : EXIT_FAILURE;
}
