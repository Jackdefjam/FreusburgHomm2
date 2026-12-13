// Gibt je Kreatur die Dateinamen der Originalgrafik (ICN) und der Animationsdaten (BIN) aus, wie die Engine sie lädt.
// Bauen und starten: tools/engine_dump/run.sh dump_kreatur_dateien
#include <cstdio>

#include "icn.h"
#include "monster.h"
#include "monster_info.h"
#include "race.h"

int main()
{
    std::printf( "id;name;race;level;icn;bin\n" );
    for ( int id = Monster::PEASANT; id < Monster::RANDOM_MONSTER; ++id ) {
        const fheroes2::MonsterData & d = fheroes2::getMonsterData( id );
        std::printf( "%d;%s;%s;%u;%s;%s\n", id, d.generalStats.untranslatedName, Race::String( static_cast<int>( d.generalStats.race ) ), d.generalStats.level,
                     ICN::getIcnFileName( d.icnId ), d.binFileName );
    }
    return 0;
}
