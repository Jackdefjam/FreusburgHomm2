// Prüft die Platzhalter aus Arbeitsplan A3: Freusburg verhält sich überall wie der Ritter,
// bis eigene Daten kommen. Läuft ohne Spieldaten (nur Logik, keine Grafik).

#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>

#include "buildinginfo.h"
#include "castle.h"
#include "castle_building_info.h"
#include "game_static.h"
#include "icn.h"
#include "monster.h"
#include "mus.h"
#include "race.h"

namespace
{
    int failures = 0;

    void check( const bool condition, const std::string & what )
    {
        if ( !condition ) {
            std::printf( "FEHL  %s\n", what.c_str() );
            ++failures;
        }
    }
}

int main()
{
    // Volk selbst
    check( std::strcmp( Race::String( Race::FREU ), "Freusburg" ) == 0, "Name Freusburg" );
    check( Race::IndexToRace( 8 ) == Race::FREU, "Index 8 ist Freusburg" );
    check( Race::isMagicalRace( Race::FREU ), "Steinweiser: Magie-Klasse" );
    check( !Race::isEvilRace( Race::FREU ), "gutes Volk" );
    check( ( Race::ALL & Race::FREU ) != 0, "Race::ALL enthält Freusburg" );

    // Platzhalter: Gebäude
    const uint32_t buildings[] = { BUILD_THIEVESGUILD, BUILD_TAVERN, BUILD_SHIPYARD, BUILD_WELL, BUILD_STATUE, BUILD_LEFTTURRET, BUILD_RIGHTTURRET,
                                   BUILD_MARKETPLACE, BUILD_WEL2, BUILD_MOAT, BUILD_SPEC, BUILD_CASTLE, BUILD_CAPTAIN, BUILD_MAGEGUILD1,
                                   BUILD_MAGEGUILD2, BUILD_MAGEGUILD3, BUILD_MAGEGUILD4, BUILD_MAGEGUILD5, BUILD_TENT, DWELLING_MONSTER1,
                                   DWELLING_MONSTER2, DWELLING_MONSTER3, DWELLING_MONSTER4, DWELLING_MONSTER5, DWELLING_MONSTER6,
                                   DWELLING_UPGRADE2, DWELLING_UPGRADE3, DWELLING_UPGRADE4, DWELLING_UPGRADE5, DWELLING_UPGRADE6 };
    int checked = 0;
    for ( const uint32_t b : buildings ) {
        const std::string id = std::to_string( b );
        check( BuildingInfo::GetCost( b, Race::FREU ) == BuildingInfo::GetCost( b, Race::KNGT ), "Kosten wie Ritter, Gebäude " + id );
        const BuildingType bt = static_cast<BuildingType>( b );
        check( fheroes2::getBuildingRequirement( Race::FREU, bt ) == fheroes2::getBuildingRequirement( Race::KNGT, bt ), "Voraussetzung wie Ritter, Gebäude " + id );
        check( fheroes2::getBuildingName( Race::FREU, bt ) != nullptr, "Gebäudename vorhanden, Gebäude " + id );
        check( Castle::GetStringBuilding( b, Race::FREU ) != nullptr, "Gebäudetext vorhanden, Gebäude " + id );
        ++checked;
    }

    // Platzhalter: Kreaturen aus Behausungen
    const uint32_t dwellings[] = { DWELLING_MONSTER1, DWELLING_MONSTER2, DWELLING_MONSTER3, DWELLING_MONSTER4, DWELLING_MONSTER5,
                                   DWELLING_MONSTER6, DWELLING_UPGRADE2, DWELLING_UPGRADE3, DWELLING_UPGRADE4, DWELLING_UPGRADE5, DWELLING_UPGRADE6 };
    for ( const uint32_t d : dwellings ) {
        const Monster m( Race::FREU, d );
        check( m.isValid() && m == Monster( Race::KNGT, d ), "Kreatur wie Ritter, Behausung " + std::to_string( d ) );
    }

    // Platzhalter: Grafik- und Musik-Kennungen, Volkseigenschaften
    check( ICN::getBuildingIcnId( Race::FREU ) == ICN::getBuildingIcnId( Race::KNGT ), "Gebäudesymbole wie Ritter" );
    check( ICN::getCastleIcnId( Race::FREU ) == ICN::getCastleIcnId( Race::KNGT ), "Burg im Kampf wie Ritter" );
    check( ICN::getCaptainIcnId( Race::FREU ) == ICN::getCaptainIcnId( Race::KNGT ), "Hauptmann wie Ritter" );
    check( MUS::FromRace( Race::FREU ) == MUS::FromRace( Race::KNGT ), "Stadtmusik wie Ritter" );
    check( GameStatic::GetFactionProperties( Race::FREU ) != nullptr, "Volkseigenschaften vorhanden" );

    // Völkerwahl (Arbeitsplan A4): Freusburg zwischen Nekromant und Zufall, auch beim Zufallsvolk
    check( Race::getNextRace( Race::NECR ) == Race::FREU && Race::getNextRace( Race::FREU ) == Race::RAND, "Völkerwahl vorwärts" );
    check( Race::getPreviousRace( Race::RAND ) == Race::FREU && Race::getPreviousRace( Race::FREU ) == Race::NECR, "Völkerwahl rückwärts" );
    {
        int count[7] = {};
        const int races[7] = { Race::KNGT, Race::BARB, Race::SORC, Race::WRLK, Race::WZRD, Race::NECR, Race::FREU };
        for ( int i = 0; i < 7000; ++i ) {
            const int r = Race::Rand();
            for ( int k = 0; k < 7; ++k ) {
                count[k] += ( r == races[k] ) ? 1 : 0;
            }
        }
        // Jedes Volk etwa 1000-mal; grobe Grenzen, damit der Test nicht vom Zufall abhängt.
        for ( int k = 0; k < 7; ++k ) {
            check( count[k] > 700 && count[k] < 1300, "Zufallsvolk gleich verteilt, Volk " + std::to_string( k ) + ": " + std::to_string( count[k] ) );
        }
    }

    std::printf( "%d Gebäude, %zu Behausungen geprüft.\n", checked, sizeof( dwellings ) / sizeof( dwellings[0] ) );
    std::printf( failures == 0 ? "Alle Platzhalter-Prüfungen bestanden.\n" : "%d Prüfung(en) fehlgeschlagen.\n", failures );
    return failures == 0 ? EXIT_SUCCESS : EXIT_FAILURE;
}
