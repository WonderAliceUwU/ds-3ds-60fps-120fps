#!/bin/bash
# Azahar 2127.1 with the watchpoint API (games3ds/tools/azahar-watch.patch) -> azahar/azahar_debug_libretro.dylib
set -e; cd "$(dirname "$0")"; mkdir -p src azahar; cd src; PATCH="${1:-../../../azahar-watch.patch}"
[ -d azahar ] || git clone -q --depth 1 --branch 2127.1 --recurse-submodules --shallow-submodules https://github.com/azahar-emu/azahar.git azahar
cd azahar; git diff --quiet src/core/memory.cpp && git apply "$PATCH"
MACOSX_DEPLOYMENT_TARGET=11.0 nice -n 15 cmake -G Ninja -DENABLE_LIBRETRO=ON -DCMAKE_BUILD_TYPE=Release -DCMAKE_OSX_ARCHITECTURES=arm64 . -B build
nice -n 15 ninja -C build -j3 citra_libretro
cp build/bin/Release/azahar_libretro.dylib ../../azahar/azahar_debug_libretro.dylib; echo DONE
