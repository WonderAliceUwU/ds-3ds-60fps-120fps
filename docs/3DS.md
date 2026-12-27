# 3DS

The tools in this workshop are for DS. A 3DS game changes almost everything:

| | DS (this workshop) | 3DS |
|---|---|---|
| CPU | ARM9 at 67 MHz | ARM11 MPCore (ARMv6K) |
| Emulator on the Retroid | melonDS | Azahar (`/sdcard/Azahar` folder) |
| Patch format | AR XML imported in melonDS | Gateway/AR cheats in `Azahar/cheats/<titleID>.txt`, or IPS patches to `code.bin` (`load/mods/<titleID>/exefs/code.ips`) |
| Test bench | headless py-desmume (`tools/ds.py`) | Azahar libretro core via ctypes (`games3ds/tools/emu3ds.py`) |
| Static analysis | `rom.py` | extract `code.bin` (e.g. 3dstool or ctrtool) and Ghidra |

Idea for Project Mirai DX: it is a rhythm game, so note timing almost certainly follows the audio or
real time, and gameplay logic may not need rescaling. The limiter alone might be enough (double
VSync wait, `gspWaitForVBlank` x2 or `svcSleepThread`), then check animations and sync.
A community 60 fps patch may already exist: look for it before starting.

3DS work lives in `games3ds/` with its own tools; don't mix it with the DS tools.

## Test bench (`games3ds/tools/emu3ds.py`)
The Azahar libretro core loaded in-process with ctypes: no window, no GPU, deterministic.

Setup (once; binary stays out of git, ~7.5 MB zip):
```bash
mkdir -p out/azahar && cd out/azahar && curl -sLO https://github.com/azahar-emu/azahar/releases/download/2127.1/azahar-libretro-macos-arm64-2127.1.zip && unzip -o azahar-libretro-macos-arm64-2127.1.zip && rm azahar-libretro-macos-arm64-2127.1.zip
```
Tested with release 2127.1 (`out/azahar/azahar_libretro.dylib`, arm64).

```python
import sys; sys.path.insert(0, "games3ds/tools")
from emu3ds import Emu3DS
emu = Emu3DS("roms/Pokemon Omega Ruby.3ds")   # boots in ~0.1 s
emu.run(600)                                   # 600 VBlanks; ~40 fps on this Mac (software renderer)
emu.run(5, keys="DOWN"); emu.run(5, keys="A+R")  # held keys; names in emu3ds.KEYS (ZL/ZR = L2/R2)
emu.save_state("games3ds/oras/states/1.st")    # retro_serialize, xz -> 1.st.xz (~7 MB)
emu.load_state("games3ds/oras/states/1.st")
emu.read(0x08C650C1, "u8"); emu.write(0x08C650C1, 1, 1); emu.read_bytes(addr, n)
emu.screenshot("out/oras/shot.png")            # 400x480: top screen above bottom screen
```
- One frame = one `retro_run()` = one 3DS VBlank, like `ds.py`. Replaying from a state is
  deterministic (same framebuffer after the same frames and inputs).
- **RAM access.** The core's `retro_get_memory_data`/`retro_get_memory_size` return NULL/0 and
  `retro_cheat_set` is an empty function, so neither works. Instead `emu3ds` finds the emulator's own
  page table (`Memory::PageTable::pointers`: 2^20 host pointers, one per 4 KiB guest page) by scanning
  the process: it finds the host copy of code.bin's first page (guest 0x00100000; only its first 0x400
  bytes are matched, so a mod that patches code later in that page still works), then the 8-byte slot
  pointing at it, and checks the neighbours. Takes ~4 s once (cached; redone after `load_state`).
  Every mapped guest virtual address works: code 0x001xxxxx, heap 0x08xxxxxx, linear heap. The GDB
  stub was not needed.
- Writes to **code** pages are not seen by already-compiled JIT blocks; patch code with an IPS mod
  or a hook instead. Data writes (heap) take effect immediately.
- Core options are set in `emu3ds.OPTIONS` (Software renderer, CPU JIT, HLE audio, Old 3DS, English,
  1x, default layout); override with `Emu3DS(rom, options={...})`. Core logs: `out/azahar/azahar.log`.
- The emulated SD/NAND is `out/azahar/save/Azahar/` (local only, never uploaded). A game save goes in
  `sdmc/Nintendo 3DS/000.../000.../title/00040000/<tid low>/data/00000001/main`. The game reads it at
  boot, so states made without a save stay valid but booting with one skips the language menu.
- **Software renderer crash and `swguard`.** Azahar's software rasterizer reads textures with no
  bounds check. In ORAS's opening cinematic it reads far outside the emulated memory and the process
  died (SIGSEGV in thread "SwRenderer workers", core offset 0xbb215c, Old and New 3DS alike).
  Reserving the host gaps did not help (they move as memory is freed). `games3ds/tools/swguard.c`
  (built by `emu3ds` with clang into `out/azahar/swguard.dylib`) installs a SIGSEGV handler: a
  faulting load inside the core's `__text` on a SwRenderer thread returns 0 and is skipped. Only pixel
  values change, never emulated CPU state. `emu._guard.swguard_count()` says how many were absorbed.
  dynarmic prints a line per fault on C stderr, which `emu3ds` sends to `out/azahar/stderr.log`
  (set `EMU3DS_VERBOSE=1` to keep it on the terminal).
- `azahar.log` is capped at 20 MB by `emu3ds` (a crashed guest logs an exception dump per
  instruction; it once grew to 126 GB and filled the disk).
- Speed: ~40 fps in light scenes, ~8 fps on 3D-heavy ones (title screen, cinematics); boot to the
  overworld takes a few minutes, so always start from a state.
- One `Emu3DS` per process (libretro cores are singletons). `close()` runs at exit; without it the
  core's threads call into a finalizing Python and crash.
- Circle pad: `emu.stick = (x, y)`, each -1.0..1.0 (y +1 = down), tested (ORAS free movement).
- Not done yet: touch input is wired (`emu.touch = (x, y)` on the bottom screen) but untested; no
  `on_exec` hooks; no cheats (Gateway codes have to be applied by hand with `write`).
- Separate save dir: `Emu3DS(rom, savedir="out/<g>/modtest/save")` gives the core its own Azahar
  user dir (nand, sdmc, `load/mods`), so a mod can be tested without touching other bench runs.

## Memory watchpoints (debug core)
**Use this instead of NOP-bisecting stores.** "Who writes this address?" takes seconds:
```python
emu = Emu3DS(rom, debug=True)          # loads out/azahar/azahar_debug_libretro.dylib
emu.run(1); emu.load_state(st)
for kind, size, value, vaddr, pc, lr in emu.watch(0x08D20814, 2, frames=40, keys="RIGHT"):
    ...                                 # also watch_add / watch_hits / watch_clear, reads=True
```
The game runs normally (Azahar's own watchpoint pages: accesses to a watched page take the slow
path and are recorded, nothing is dropped). `pc` is the PC dynarmic last synced, normally the start
of the basic block that made the access (the store is at or after it); `lr` is the caller.
Example (ORAS, walking right from `field.st`): the tile-step duration 0x08D20814 is written at
PC 0x775084 (StartMove; the `strh` is at 0x7750A0) with LR 0x7336E8 (the walk call site). The same
answer took a 27-candidate NOP bisection before. Watching costs little speed. States made with the
official core load in the debug core.

The debug core is Azahar 2127.1 built from source with `games3ds/tools/azahar-watch.patch` (a hook in
`Memory::MemorySystem` watchpoint paths + 3 exported functions). Rebuild (~20 min on this Mac):
```bash
brew install cmake ninja
git clone --depth 1 --branch 2127.1 --recurse-submodules --shallow-submodules https://github.com/azahar-emu/azahar.git out/azahar-src/src
cd out/azahar-src/src && git apply ../../../games3ds/tools/azahar-watch.patch
MACOSX_DEPLOYMENT_TARGET=11.0 cmake -G Ninja -DENABLE_LIBRETRO=ON -DCMAKE_BUILD_TYPE=Release -DCMAKE_OSX_ARCHITECTURES=arm64 . -B build && cmake --build build --target citra_libretro
cp build/bin/Release/azahar_libretro.dylib ../../azahar/azahar_debug_libretro.dylib
```
`out/azahar-src` is ~3 GB with the build; `tools/clean.py out` may delete it (the dylib copy in
`out/azahar/` is what the bench uses).

## Standalone ROM from a LayeredFS mod
`games3ds/tools/romfs_replace.py <in.3ds> <romfs dir> <out.3ds> --check` bakes replacement RomFS
files (same paths as a `load/mods/<tid>/romfs/` folder) into a decrypted .3ds: level 3 relaid out,
IVFC hash tree and NCCH/NCSD headers recomputed, later partitions kept. `--check` verifies the hash
tree and each replaced file. ExeFS patches (`code.ips`) are not applied.

## 120 Hz bench (azahar-rf core)
The fork `rfandango/azahar-rf` (branch `experimental`) can run the emulated display at 2x60 Hz: the game
sees 120 VBlanks a second (`GPU::VBlankCallback`, period `FRAME_TICKS / multiplier`). On Android that
happens only for a built-in mod whose `mod.ini` says `refresh = 2`. For the bench its libretro core is
built with a local patch (two env vars read by the core; nothing is committed upstream):
- `AZAHAR_VBLANK_MULT=1..4` forces the multiplier, `AZAHAR_PRESENT_ALL=1` presents every emulated VBlank
  (the software renderer reports no host refresh rate, so the core would otherwise present every other one
  and one `retro_run` would be 2 VBlanks), both in `src/video_core/gpu.cpp`;
- `AZAHAR_NO_REUSE_HW=1` (`src/core/core.cpp`, optional): rebuild the hardware objects on a state load;
- `#include "core/arm/nce/nce_support.h"` outside `#ifdef CITRA_NCE` in `src/core/core.cpp` (the fork
  only builds on Android otherwise), and `-DENABLE_VULKAN=OFF` (its Vulkan presenter does not build for
  libretro).

```bash
git clone --depth 1 --branch experimental https://github.com/rfandango/azahar-rf.git <scratch>/azahar-rf
cd <scratch>/azahar-rf && git submodule update --init --recursive   # shallow submodules miss pinned commits
# apply the local patch above, then:
MACOSX_DEPLOYMENT_TARGET=11.0 cmake -G Ninja -DENABLE_LIBRETRO=ON -DENABLE_VULKAN=OFF -DCMAKE_BUILD_TYPE=Release -DCMAKE_OSX_ARCHITECTURES=arm64 . -B ../build-rf
cmake --build ../build-rf --target citra_libretro
cp ../build-rf/bin/Release/azahar_libretro.dylib out/azahar/azahar_rf_libretro.dylib
```
Built from commit 9fa3232 (2026-12-17), ~25 min. Use: `EMU3DS_CORE=rf EMU3DS_VBLANK_MULT=2` in the
environment of any bench tool (or `Emu3DS(rom, core="rf", vblank_mult=2)`). One `step()` is still one
emulated VBlank, so at mult 2 a frame is 1/120 s. Default (no env) is the stock 2127.1 core, unchanged.

Differences from the stock core:
- **Savestates are not compatible** with 2127.1 (`retro_unserialize` fails): make states by cold boot
  with the rf core.
- **A state load puts the code of the current boot back** (`Loader::BootCode`, made so a built-in mod
  survives loading an old state): a state saved in a boot with a code mod, loaded in a boot without it,
  loses the mod's code.bin caves while the CRO hooks stay, and the guest crashes a few VBlanks later. Load
  such states in a boot with the same mod installed (same `load/mods` in the bench save dir).
- Emulated CPU time is the same (268 MHz tick accounting, the CPU clock setting at 100 %): a VBlank at
  mult 2 has half the ticks, so "does the game still finish an update every VBlank" is a bench question
  with the same answer as on the device (the device must then also emulate twice the VBlanks per second).

**Making a game's mod 120 Hz-safe** (IE 1-2-3, `games3ds/ie123/GAME.md` "120 Hz"): rewrite the GSP VBlank handlers
that bump the VSync counters so they hide every other VBlank when the last one came less than 0.76 of a 60 Hz frame
ago (`svc 0x28` GetSystemTick). The same build is then right at 60 (stock emulators, no-op) and at 120 (the fork,
every image shown twice); scenes then opt in to real 120 updates one by one. A tick-driven game (Project Mirai DX)
just needs its own frame-time constants (`games3ds/mirai/GAME.md`) and must not run without the `refresh` file.

## Shared bench (every core ready, outside the repository)
There is one folder on the Mac with the cores already built and a Python environment, for all sessions and checkouts; ask the player or read the
memory notes for its place. Its own README says how to link it (`out/azahar`, `.venv`). If it is not there: build the core as in "120 Hz bench",
then run `games3ds/tools/prepare_core.py <core.dylib>` on it once.
- `Emu3DS.draw(False)`: no triangles, 100-250 VBlanks a second instead of ~20. Turn it on 5 VBlanks before a picture.
- `Emu3DS(rom, core="rf", vblank_mult=2, savedir=...)`: the display at 120 Hz, as `refresh` = 2 does. Always a `savedir` of your own.
- The `rf` core has the watchpoints too (`watch`).
- **An MT Framework game (Ace Attorney 5 and 6, and others by Capcom)**: start from `games3ds/aa6/notes/` and its "Lessons".

## azahar-rf fork (external refresh)
**Our fork: [azahar-rf-framegen](https://github.com/WonderAliceUwU/azahar-rf-framegen), branch `framegen`** has this patch, the rf120 package and LSFG frame
generation, with its docs (`docs/LSFG-azahar.md`, `docs/widemelon-120hz.md`) and `tools/update-framegen.sh`,
which merges azahar-rf's latest changes and builds the APK. Work on the emulator goes there, not here.

Stock azahar-rf runs the emulated display at N x 60 Hz only for its *built-in* mods. Our mods are external
(`load/mods/<TID>/`), so a 120 FPS `code.ips` there (Project Mirai DX `make-fps-ips.py 120`, IE 1-2-3 at 120)
still gets 60 VBlanks a second. `games3ds/tools/azahar-rf-external-refresh.patch` (one commit on top of
`experimental` 9fa3232, branch `external-refresh`, meant as an upstream PR) adds:
- **`load/mods/<TID>/refresh`**: a text file holding the multiplier (`2` = 120 Hz; 1-4), or a `refresh = N`
  line in an optional `load/mods/<TID>/mod.ini`. The same two are read in each *enabled imported* mod
  (`load/mods/<TID>/external/<ID>/`). The largest of them and of the chosen built-in mods' is used
  (`FileSys::ExternalModsRefresh`, read in `BundledMods::Begin`, combined in `BundledMods::RefreshMultiplier`);
  it survives a built-in mod being cancelled for conflicting with the external patch.
- **Android display mode**: once the game has booted (`EmulationActivity.onEmulationStarted`) the app asks for
  the display mode nearest `60 x NativeLibrary.getRefreshMultiplier()` Hz. Before, only the chosen built-in mods
  set it, so an external 120 mod on a 120 Hz screen would have run at 60 Hz with every other image dropped.
  The core then presents every emulated VBlank when the swapchain reports a ~8.3 ms refresh period
  (`GPU::VBlankCallback`: `present_every = round(emulated Hz / host Hz)`, re-checked every VBlank), and every
  other one on a 60 Hz screen (the game still runs at 120 VBlanks/s, at real speed).

Ship a 120 mod with a one-line `refresh` file next to its `exefs/` and `romfs/`.

**Bench**: the same commit built as the libretro core (as in "120 Hz bench", plus the `nce_support.h` include,
without the env patch) is `out/azahar/azahar_rf_ext_libretro.dylib`; use it with `core=<that path>` (not
`core="rf"`, which sets the env vars). Checked on IE 1-2-3 by cold boot, the game's VBlank counter `0x2B3AFC`
over 600 `retro_run`s: 2.000 per run with `refresh` = 2 or with a `mod.ini` `refresh = 2`, 1.00 without
(no env var). Without a host refresh rate (software renderer) one `retro_run` is 2 VBlanks at mult 2.

**Android APK** ("Azahar RF 120", package `io.github.rfandango.azahar.rf120`, arm64 only; installs next to the
release azahar-rf `io.github.rfandango.azahar`): on top of the patch, a local commit changes the vanilla flavor's
`applicationId` (`src/android/app/build.gradle.kts`), `app_name` (`src/android/app/src/vanilla/res/values/strings.xml`)
and `abiFilter` to `arm64-v8a`. Needs NDK 27.3.13750724 (r27d; without `cmdline-tools`, unzip
`android-ndk-r27d-darwin.zip` from dl.google.com to `<sdk>/ndk/27.3.13750724`), JDK 21 (Gradle 8.14 does not
run on 25), CMake >= 3.25 (`cmake.dir` in `local.properties`).
```bash
cd <scratch>/azahar-rf/src/android
printf 'sdk.dir=<sdk>\ncmake.dir=/opt/homebrew\n' > local.properties
JAVA_HOME=<jdk21> ANDROID_HOME=<sdk> CMAKE_POLICY_VERSION_MINIMUM=3.5 ./gradlew assembleVanillaRelease
cp app/build/outputs/apk/vanilla/release/app-vanilla-release.apk out/azahar/azahar-rf120.apk
```
Release build signed with the local debug key (no `ANDROID_KEYSTORE_FILE`), so it cannot update the release
app and vice versa. **User directory**: each app keeps its own choice (preference `CITRA_DIRECTORY`, a folder
picked in the first-run setup). Pick the same folder the release azahar-rf uses: `load/mods`, saves (`sdmc`,
`nand`), states and `config` are then shared (do not run both at once). Built-in mods are unpacked to each app's
private storage, so both have them. Which mods are ticked per game is in `config/custom/<TID>.ini` of that folder
(shared too), and loose `load/mods/<TID>/` mods are always used by both: the release azahar-rf ignores the
`refresh` file, so there a 120 mod gets 60 VBlanks/s (a game made to step per VBlank runs at half speed). Play
120 mods in the rf120 app.
