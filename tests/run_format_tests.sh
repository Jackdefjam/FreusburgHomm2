#!/bin/sh
# Baut und startet tests/test_race_format.cpp gegen einen vorhandenen Debug-Build.
#   tests/run_format_tests.sh [BUILD-ORDNER]   (Standard: build)
set -e
ROOT=$(cd "$(dirname "$0")/.." && pwd)
BUILD=$(cd "${1:-$ROOT/build}" && pwd)
OUT=$(mktemp -d)
cd "$ROOT/engine/src"
INC=$(for d in fheroes2/*/ engine; do printf -- "-I%s " "$d"; done)
g++ -std=c++17 -O0 -g $INC $(sdl2-config --cflags) -c "$ROOT/tests/test_race_format.cpp" -o "$OUT/test.o"
OBJS=$(find "$BUILD/src/fheroes2/CMakeFiles/fheroes2.dir" -name '*.o' ! -name 'fheroes2.cpp.o')
g++ "$OUT/test.o" $OBJS "$BUILD/src/engine/libengine.a" "$BUILD/src/thirdparty/libsmacker.a" \
    $(sdl2-config --libs) -lSDL2_mixer -lSDL2_image -lz -o "$OUT/test_race_format"
"$OUT/test_race_format" "$OUT"
