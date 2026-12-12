#!/bin/sh
# Baut ein Hilfsprogramm gegen einen vorhandenen Debug-Build und gibt dessen Ausgabe aus.
#   tools/engine_dump/run.sh PROGRAMM [BUILD-ORDNER]     z.B. tools/engine_dump/run.sh dump_monsters
set -e
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
NAME=$1
BUILD=$(cd "${2:-$ROOT/build}" && pwd)
OUT=$(mktemp -d)
cd "$ROOT/engine/src"
INC=$(for d in fheroes2/*/ engine; do printf -- "-I%s " "$d"; done)
g++ -std=c++17 -O0 $INC $(sdl2-config --cflags) -c "$ROOT/tools/engine_dump/$NAME.cpp" -o "$OUT/$NAME.o"
OBJS=$(find "$BUILD/src/fheroes2/CMakeFiles/fheroes2.dir" -name '*.o' ! -name 'fheroes2.cpp.o')
g++ "$OUT/$NAME.o" $OBJS "$BUILD/src/engine/libengine.a" "$BUILD/src/thirdparty/libsmacker.a" \
    $(sdl2-config --libs) -lSDL2_mixer -lSDL2_image -lz -o "$OUT/$NAME"
"$OUT/$NAME"
