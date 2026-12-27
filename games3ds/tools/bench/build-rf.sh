#!/bin/bash
# azahar-rf-framegen at 81734a133 (the commit of the app on the Retroid) + azahar-rf-bench.patch -> azahar/azahar_rf_libretro.dylib
set -e; cd "$(dirname "$0")"; mkdir -p src azahar; cd src
[ -d azahar-rf ] || { git clone -q --filter=blob:none https://github.com/WonderAliceUwU/azahar-rf-framegen.git azahar-rf; git -C azahar-rf checkout -q 81734a133; git -C azahar-rf apply ../../azahar-rf-bench.patch; }
cd azahar-rf; git submodule update --init --recursive -q
MACOSX_DEPLOYMENT_TARGET=11.0 nice -n 15 cmake -G Ninja -DENABLE_LIBRETRO=ON -DENABLE_VULKAN=OFF -DCMAKE_BUILD_TYPE=Release -DCMAKE_OSX_ARCHITECTURES=arm64 . -B ../build-rf
nice -n 15 ninja -C ../build-rf -j5 citra_libretro
cp ../build-rf/bin/Release/azahar_libretro.dylib ../../azahar/new.dylib; mv ../../azahar/new.dylib ../../azahar/azahar_rf_libretro.dylib; echo DONE
