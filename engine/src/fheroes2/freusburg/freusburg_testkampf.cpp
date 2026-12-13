/***************************************************************************
 *   Freusburg – eigenes Volk für fheroes2 (privater Fork)                 *
 *                                                                         *
 *   This program is free software; you can redistribute it and/or modify  *
 *   it under the terms of the GNU General Public License as published by  *
 *   the Free Software Foundation; either version 2 of the License, or     *
 *   (at your option) any later version.                                   *
 ***************************************************************************/

#include "freusburg_testkampf.h"

#include <cstdlib>
#include <cstring>

#include "army.h"
#include "army_troop.h"
#include "battle.h"
#include "color.h"
#include "game.h"
#include "ground.h"
#include "logging.h"
#include "monster.h"
#include "players.h"
#include "race.h"
#include "settings.h"
#include "world.h"

namespace
{
    bool requested = false;
    bool running = false;
}

namespace Freusburg::Testkampf
{
    void parseArguments( const int argc, char ** argv )
    {
        if ( std::getenv( "FREUSBURG_TESTKAMPF" ) != nullptr ) {
            requested = true;
        }

        for ( int i = 1; i < argc; ++i ) {
            if ( argv[i] != nullptr && std::strcmp( argv[i], "--testkampf" ) == 0 ) {
                requested = true;
            }
        }
    }

    bool isRequested()
    {
        return requested;
    }

    bool isRunning()
    {
        return running;
    }

    void run()
    {
        Settings & conf = Settings::Get();
        conf.SetGameType( Game::TYPE_BATTLEONLY );

        world.generateBattleOnlyMap( Maps::Ground::GRASS );

        const PlayerColor left = PlayerColor::BLUE;
        const PlayerColor right = PlayerColor::RED;

        conf.GetPlayers().Init( left | right );
        world.InitKingdoms();
        conf.SetCurrentColor( left );

        Players::SetPlayerRace( left, Race::FREU );
        Players::SetPlayerRace( right, Race::BARB );

        // Links ein menschlicher Spieler im KI-Modus: Der Kampf läuft von selbst, ist aber ein Kampf mit Spieler.
        Players::SetPlayerControl( left, CONTROL_HUMAN );
        Players::SetPlayerControl( right, CONTROL_AI );
        Player * leftPlayer = Players::Get( left );
        if ( leftPlayer != nullptr ) {
            leftPlayer->setAIAutoControlMode( true );
        }

        Army attacker;
        attacker.SetColor( left );
        attacker.GetTroop( 0 )->Set( Monster( Monster::PEASANT ), 40 );
        attacker.GetTroop( 2 )->Set( Monster( Monster::PEASANT ), 25 );
        attacker.GetTroop( 4 )->Set( Monster( Monster::PEASANT ), 30 );

        Army defender;
        defender.SetColor( right );
        defender.GetTroop( 0 )->Set( Monster( Monster::GOBLIN ), 12 );
        defender.GetTroop( 2 )->Set( Monster( Monster::HALFLING ), 10 );
        defender.GetTroop( 4 )->Set( Monster( Monster::DWARF ), 6 );

        VERBOSE_LOG( "Freusburg: Testkampf beginnt." )

        running = true;
        Battle::Loader( attacker, defender, 1 );
        running = false;

        VERBOSE_LOG( "Freusburg: Testkampf beendet." )

        conf.SetCurrentColor( PlayerColor::NONE );
    }
}
