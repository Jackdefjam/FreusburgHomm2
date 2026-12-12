// Gibt die Kreaturenwerte der Engine als Tabelle aus (für docs/WERTE.md, Arbeitsplan B1).
// Bauen und starten: tools/engine_dump/run.sh
#include <cstdio>

#include "monster.h"
#include "monster_info.h"
#include "race.h"

int main()
{
    std::printf( "id;name;race;level;attack;defense;dmin;dmax;hp;speed;shots;gold;wood;mercury;ore;sulfur;crystal;gems;growth;base_strength;strength;abilities\n" );
    for ( int id = Monster::PEASANT; id < Monster::RANDOM_MONSTER; ++id ) {
        const fheroes2::MonsterData & d = fheroes2::getMonsterData( id );
        const auto & b = d.battleStats;
        const auto & g = d.generalStats;
        const Monster m( id );
        std::printf( "%d;%s;%s;%u;%u;%u;%u;%u;%u;%u;%u;%d;%d;%d;%d;%d;%d;%d;%u;%.4f;%.4f;", id, g.untranslatedName, Race::String( static_cast<int>( g.race ) ), g.level,
                     b.attack, b.defense, b.damageMin, b.damageMax, b.hp, b.speed, b.shots, g.cost.gold, g.cost.wood, g.cost.mercury, g.cost.ore, g.cost.sulfur,
                     g.cost.crystal, g.cost.gems, g.baseGrowth, b.monsterBaseStrength, m.GetMonsterStrength() );
        bool first = true;
        for ( const auto & a : b.abilities ) {
            std::printf( "%s%d:%u:%u", first ? "" : ",", static_cast<int>( a.type ), a.percentage, a.value );
            first = false;
        }
        std::printf( "\n" );
    }
    return 0;
}
