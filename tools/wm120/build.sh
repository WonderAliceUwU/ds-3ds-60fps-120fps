#!/bin/sh
# Builds out/wm120/libwm: WideMelon 120's core for tools/wm.py and tools/bench120.py. About 2 minutes the first time.
#   tools/wm120/build.sh [--gl] [folder of widemelon-120]      (default: ../widemelon-120)
# --gl also builds out/wm120/glhost, the same core with its OpenGL renderer (macOS), for `bench120.py ... gl`.
# Needs cmake, ninja and the headers of Vulkan (only to compile): from an Android NDK, or VULKAN_HEADERS=<folder with vulkan/>.
set -e
gl=; [ "$1" = --gl ] && { gl=1; shift; }
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../.." && pwd)
wm=$(cd "${1:-$root/../widemelon-120}" && pwd); out="$root/out/wm120"
mkdir -p "$out"
if [ -z "$VULKAN_HEADERS" ]; then
  sdk="${ANDROID_HOME:-$HOME/Library/Android/sdk}"
  v=$(ls -d "$sdk"/ndk/*/toolchains/llvm/prebuilt/*/sysroot/usr/include 2>/dev/null | tail -1)
  [ -n "$v" ] || { echo "No NDK found: set VULKAN_HEADERS"; exit 1; }
  # only these two folders: the rest of the NDK's headers would replace the computer's own
  rm -rf "$out/vk"; mkdir "$out/vk"; cp -R "$v/vulkan" "$v/vk_video" "$out/vk/"; VULKAN_HEADERS="$out/vk"
fi
rm -rf "$out/core"; mkdir "$out/core"
(cd "$wm/melonDS-android-lib" && tar cf - --exclude .git --exclude 'build*' .) | tar xf - -C "$out/core"
patch -s -p1 -d "$out/core" < "$here/hooks.patch"
cmake -S "$here" -B "$out/b" -G Ninja -DCORE="$out/core" -DSTUBS="$wm/tools/host/stubs.cpp" -DVULKAN_HEADERS="$VULKAN_HEADERS" > "$out/cmake.log" 2>&1
ninja -C "$out/b" wm > "$out/ninja.log" || { tail -20 "$out/ninja.log"; exit 1; }
cp "$out"/b/libwm.* "$out/"; ls "$out"/libwm.*
if [ -n "$gl" ]; then
  # without the hooks: its core is the emulator's own
  rm -rf "$out/glcore"; mkdir "$out/glcore"
  (cd "$wm/melonDS-android-lib" && tar cf - --exclude .git --exclude 'build*' .) | tar xf - -C "$out/glcore"
  grep -v GPU3D_Compute.cpp "$out/glcore/src/CMakeLists.txt" > "$out/list" && mv "$out/list" "$out/glcore/src/CMakeLists.txt"   # not in macOS
  cmake -S "$here/gl" -B "$out/g" -G Ninja -DCORE="$out/glcore" -DSTUBS="$wm/tools/host/stubs.cpp" -DVULKAN_HEADERS="$VULKAN_HEADERS" > "$out/cmake-gl.log" 2>&1
  ninja -C "$out/g" glhost > "$out/ninja-gl.log" || { tail -20 "$out/ninja-gl.log"; exit 1; }
  cp "$out/g/glhost" "$out/"; ls "$out/glhost"
fi
