# Mario Kart DS 120 fps: hand-over
Branch mkds-120 (not pushed, not merged; export/xml not run). All details: games/mkds120/GAME.md.
- Logic stays at 60 steps; one half-way picture is drawn BEFORE the real one in the same step, so no delay is added.
- Not tried on a device; wireless/WFC, 100/150cc, whole cups, boss missions not run.
- mkds-120-tools/: the scripts and the extended test host (--log/--ranges, --clip, --keysfile, --pilot) used to compare. They have scratch paths inside: adjust S.
- For siblings: test with the interpreter and 3D as well as the JIT host. The JIT hid a Thumb function called as ARM (crash).

## 2026-12-23: the shaking kart
- Cause: the camera's view matrix was averaged word by word, translation too. The averaged rotation is rounded (1/8192) and multiplies world coordinates of 100+ units; the averaged translation does not know. Things close to the camera shake by 1-2 pixels (native) in half-way pictures.
- **Other games that average a view matrix (4x3) may have the same**: average eye and rotation, then translation = -(eye * rotation). Checking pictures at 256x192 does not show it. mkds-120-tools/geom.py + the host's --geom option record the position of every polygon (1/16 pixel) in each picture: g7.py measures how far half-way pictures are from the middle.
- When the camera cuts, average nothing at all in that step, not only the camera.

## 2026-12-23: sparks and smoke flickering
- Cause: a particle born in this step has no last position, so the half-way picture drew it where the kart will be half a step later. Sparks live ONE step, so every one of them jumped (6-17 px) or hid behind the wheel in one of its two pictures.
- **Any game with half-way pictures and short-lived particles has this**: move what is born in a step back by half of what its emitter moved. Same for values that start to be used in this step (a kart's second matrix after a hit: averaged with garbage, the kart was missing for one picture).
- Do not find a particle's buffer by a hash of its address: two alive can share it. The Nitro particle library (SPA) keeps emitters and particles in arrays behind the set: index from there.
- mkds-120-tools/p4.py, sum.py: match every particle in memory with its polygon in each picture (texture + polygon id). view.py: strips original / before / now.

## 2026-12-23: the whole game at 120 (branch mkds-120, e03c369)
- Menus, map, race display, results, signs, pause, credits at 120; fly-over and award 60 per screen (3D on both screens). Not tried on a device.
- A loop hook the game never uses (function pointer called at 4 points of a turn) was enough for all menus. Write the 3D command list down once, send it twice. Registers that cannot be read back: change the words that hold their addresses.
- Never place half way a jump (cursor), changing digits, or dots of a trail: nearest match needs a limit and exclusions.
- NitroSystem joint animations: frame - 0.5 plus bit 0 of the flags at resource+8 gives the pose between two frames. **Check every pointer on the way**: the list was null between two signs and every race froze, while the scene being worked on looked perfect.
- host-pictures.cpp (--picout): registers, sprites and a hash of both screens for every picture; eq.py finds the original's pictures missing. When some are missing, compare original x4 against x1 (loads) and polygons (gm.py) before blaming the code.

## 2026-12-23: testing with OpenGL on the Mac
- mkds-120-tools/opengl-host/: the test host with the core's OpenGL renderer, no window (CGL, GL 4.1). mac_gl.h adapts the ES 3.2 shaders and glTexStorage3D; build with ENABLE_OGLRENDERER ON and GPU3D_Compute.cpp left out of the core's CMakeLists, in a COPY of the core. GLSCALE=1.. sets the size.
- Compare original against 120 with both in OpenGL (eq.py, BIN=<that host>). OpenGL against software at 1x differs everywhere by texture sampling and says little.
- Unbind GL_PIXEL_PACK_BUFFER before reading the picture back, or it is all black.

## 2026-12-24: poses of characters and sliding textures; the map before a battle; a flash
- Joints: do not average matrices. The library (NitroSystem 3D) reads each animation's frame number while drawing: give it the number half way
  between the last step's and this one's, with bit 0 of the resource's flags set for that call. 7 joints of a driver cost next to nothing.
- Textures (SRT animations) have no half frames in the library: work out both frames and average, places without their whole turns.
  A big jump is another drawing of a sheet: leave it.
- Keep the last frame in a table by the animation's address, written while drawing: no need to know who writes the numbers.
- tools/anims.py finds the animation objects in RAM (resource headers); survey.py who writes and reads them in every course.
- below.py (pictures per screen and second along random play) found a map left at 60; stray.py a one-refresh flash: a brightness jump
  to black, which hides a scene not ready, was drawn half way. **Other games that halve fades may have the same.**
- <temp> in the scripts is any folder for their output; old.txt there = the codes.txt to compare with.
