#!/bin/sh
# Baut und startet die Tests in tests/*.cpp gegen einen vorhandenen Debug-Build.
#   tests/run_tests.sh [BUILD-ORDNER]   (Standard: build)
set -e
ROOT=$(cd "$(dirname "$0")/.." && pwd)
BUILD=$(cd "${1:-$ROOT/build}" && pwd)
OUT=$(mktemp -d)
cd "$ROOT/engine/src"
INC=$(for d in fheroes2/*/ engine; do printf -- "-I%s " "$d"; done)
OBJS=$(find "$BUILD/src/fheroes2/CMakeFiles/fheroes2.dir" -name '*.o' ! -name 'fheroes2.cpp.o')
for SRC in "$ROOT"/tests/test_*.cpp; do
    NAME=$(basename "$SRC" .cpp)
    echo "== $NAME"
    g++ -std=c++17 -O0 -g $INC $(sdl2-config --cflags) -c "$SRC" -o "$OUT/$NAME.o"
    g++ "$OUT/$NAME.o" $OBJS "$BUILD/src/engine/libengine.a" "$BUILD/src/thirdparty/libsmacker.a" \
        $(sdl2-config --libs) -lSDL2_mixer -lSDL2_image -lz -o "$OUT/$NAME"
    "$OUT/$NAME" "$OUT"
    if [ "$NAME" = test_freusburg_placeholders ]; then
        echo "== $NAME mit FREUSBURG_TESTVOLK=1"
        FREUSBURG_TESTVOLK=1 "$OUT/$NAME" "$OUT"
    fi
done
