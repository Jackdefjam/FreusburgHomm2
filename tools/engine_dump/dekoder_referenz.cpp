// Referenz für tools/h2_original.py: dekodiert ICN- und BIN-Dateien mit dem Code der Engine.
//   dekoder_referenz icn DATEI   -> je Sprite: "w h ox oy", dann Zeilen mit Bildindex und Transform-Ebene
//   dekoder_referenz bin DATEI   -> Felder der Animationsdaten
// Genutzt von tests/check_h2_original.py (synthetische Dateien, keine Originaldaten).
#include <cstdio>
#include <fstream>
#include <iterator>
#include <string>
#include <vector>

#include "agg_file.h"
#include "bin_info.h"
#include "image.h"
#include "image_tool.h"
#include "serialize.h"

int main( int argc, char ** argv )
{
    if ( argc < 3 ) {
        return 1;
    }
    std::ifstream f( argv[2], std::ios::binary );
    const std::vector<uint8_t> raw( ( std::istreambuf_iterator<char>( f ) ), std::istreambuf_iterator<char>() );
    const std::string mode = argv[1];

    if ( mode == "icn" ) {
        ROStreamBuf stream( raw );
        const uint16_t count = stream.getLE16();
        const uint32_t total = stream.getLE32();
        std::vector<fheroes2::ICNHeader> heads( count );
        for ( auto & h : heads ) {
            stream >> h;
        }
        for ( uint16_t k = 0; k < count; ++k ) {
            const uint32_t end = ( k + 1 < count ) ? heads[k + 1].offsetData : total;
            const uint8_t * begin = raw.data() + 6 + heads[k].offsetData;
            const fheroes2::Sprite s = fheroes2::decodeICNSprite( begin, raw.data() + 6 + end, heads[k] );
            std::printf( "%d %d %d %d\n", s.width(), s.height(), s.x(), s.y() );
            for ( int32_t i = 0; i < s.width() * s.height(); ++i ) {
                std::printf( "%u ", static_cast<unsigned>( s.image()[i] ) );
            }
            std::printf( "\n" );
            for ( int32_t i = 0; i < s.width() * s.height(); ++i ) {
                std::printf( "%u ", s.singleLayer() ? 0U : static_cast<unsigned>( s.transform()[i] ) );
            }
            std::printf( "\n" );
        }
        return 0;
    }

    if ( mode == "agg" ) {
        // dekoder_referenz agg ARCHIV NAME -> Größe und Prüfsumme des Eintrags
        fheroes2::AGGFile agg;
        if ( argc < 4 || !agg.open( argv[2] ) ) {
            std::printf( "fehlt\n" );
            return 0;
        }
        const std::vector<uint8_t> data = agg.read( argv[3] );
        uint32_t sum = 0;
        for ( const uint8_t v : data ) {
            sum = sum * 31U + v;
        }
        std::printf( "%zu %u\n", data.size(), sum );
        return 0;
    }

    if ( mode == "bin" ) {
        const Bin_Info::MonsterAnimInfo info( 0, raw );
        std::printf( "eye %d %d\n", info.eyePosition.x, info.eyePosition.y );
        std::printf( "idle_count %u\n", info.idleAnimationCount );
        std::printf( "idle_priority" );
        for ( const float p : info.idlePriority ) {
            std::printf( " %.6g", p );
        }
        std::printf( "\nidle_delay %u\nmove_speed %u\nshoot_speed %u\nflight_speed %u\n", info.idleAnimationDelay, info.moveSpeed, info.shootSpeed,
                     info.flightSpeed );
        std::printf( "troop %d %d\n", info.troopCountOffsetLeft, info.troopCountOffsetRight );
        for ( size_t k = 0; k < info.animationFrames.size(); ++k ) {
            std::printf( "anim %zu", k );
            for ( const int n : info.animationFrames[k] ) {
                std::printf( " %d", n );
            }
            std::printf( "\n" );
        }
        return 0;
    }
    return 1;
}
