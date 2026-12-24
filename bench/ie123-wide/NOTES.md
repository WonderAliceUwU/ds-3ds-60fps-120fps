# IE 1-2 overworld in 16:9: feasibility (2026-12-23). Verdict: feasible, recommended
- Branches (not pushed): ds-60fps ie123-widefield (13e65ea), azahar-rf-framegen wide-field (bd9cdd323).
- All details, numbers and the plan for the full version: games3ds/ie123/GAME.md, "Overworld in 16:9".
- Pictures: ds-60fps-ie123-widefield/out/wide/final/. Bench core: out/wide/core/bin/Release/azahar_libretro.dylib.
- Done: the emulator widens the field and keeps bag/dialogs in shape. Not done: swap of displays, the mod's flag, touch, map crop, Vulkan, Retroid.
- For the ie123-120 session: the full version needs one flag set in the ADV hook (main = ScreenMap and sub = CSubAdventureScreen). No other game code.

## Full version (2026-12-23)
Done and on the Retroid. Details: GAME.md, "Overworld in 16:9: full version". Azahar branch wide-field, 27fae50e0. The mods are switches now (External mods): do not use build_mod.py --push.

## Two match bugs (2026-12-23): they belong to the 120 mod, so ie123-120 needs the same change
Touch prompt before a match dead, special moves menu scattered. Not the 16:9. Details: GAME.md, "120 Hz, seventh round".
To port to ds-60fps-ie123-120: the commit on branch ie123-widefield "Fix the touch prompt and the special moves menu at 120". Only patch60.py (INPUTI, BAN/BANL/BANE, TOUCH_AT, BAN_SHOWN) and ie2_match.py (count of 0x861C738 now 2, cache key).
Built, not installed: out/ie123/fix120 (plain 120) and out/ie123/fix120w (120 + 16:9) in ds-60fps-ie123-widefield.

## Matches in 16:9, full version (2026-12-24): done, not installed
ds-60fps ie123-widefield (dae7d74, 46afe73, 617e5da + notes); azahar wide-field 16880c705. Unit tests pass.
Files, in ds-60fps-ie123-widefield/out/wide/release/:
- ie123-120fps-partidos16x9-20261224.zip, md5 04fec3341812822b53bbcabd90d43503 (three folders; the two older ones byte for byte as installed)
- azahar-rf120-16880c705-partidos16x9.apk, md5 a91b920f16ed59894c9d15c22ee4b883 (needed by the new mod; same package and signer)
- md5.txt: every file in the zip
Install: APK over the installed one, folder ie123-120fps-16x9-partidos into external/, only one switch on at a time.
Not tested: device, Vulkan, real speed, penalties, IE1 cold boot. Details: GAME.md, "Matches in 16:9: full version".

## 2026-12-24, second delivery: panel in 4:3 and duel values
- Emulator only: `wide-field` f40d8b0f7 (on 16880c705). Mods unchanged, no new mod zip: install the APK over the installed one.
- Files: `ds-60fps-ie123-widefield/out/wide/release2/` (APK, before/after pictures IE1/IE2, md5.txt). Same signer as 16880c705.
- Not tested: a Vulkan picture, the Retroid, real speed. Details: GAME.md, "Matches in 16:9: panel and duel values".

## 2026-12-24, third delivery: characters at the ends, bag and X menu at the sides (includes the second delivery)
- Install BOTH: emulator `wide-field` c29a32469 (APK over the installed one, same signer) and the two 16:9 mod folders (CROs and widescreen.txt changed). The plain 120 mod is unchanged and not in the zip.
- Files: `ds-60fps-ie123-widefield/out/wide/release3/`
  - azahar-rf120-c29a32469-bordes16x9.apk, md5 b8cea19e47adf03f5d38af651c71e85c
  - ie123-120fps-bordes16x9-20261224.zip, md5 1fee2ea95bbdf280a6c0e267f315fe35 (ie123-120fps-16x9, ie123-120fps-16x9-partidos)
  - before/after pictures of both games, md5.txt
- Old mod + new emulator: the bag moves only with the new widescreen.txt. New mod + old emulator: works, bag and menu stay where they were.
- Not tested: the Retroid, a Vulkan picture, real speed. Details: GAME.md, "Overworld in 16:9: characters at the ends, bag and pause menu".

## 2026-12-24, fourth delivery: blinking marks, still pictures, referee, IE2 ground (includes the second and third)
- Install BOTH: emulator `wide-field` 86b71c3d8 (APK over the installed one, same signer) and the THREE mod folders: the plain 120 mod changes too.
- Files: `ds-60fps-ie123-widefield/out/wide/release4/`
  - azahar-rf120-86b71c3d8-imagenes16x9.apk, md5 a0e0a0e6b9c4524357d2934a9ea27469
  - ie123-120fps-parpadeo-imagenes-20261224.zip, md5 b897dd08226c77239a05bb626b03a92b
  - before/after pictures of both games, md5.txt
- Marks: 4x too fast in every 120 build (map of towns, field icons, X menu); now the original's rate. ds-60fps-ie123-120 needs the same change (commit ee27cc8 of ie123-widefield).
- Referee, chapter titles, photos, IE2 ground: one cause in the emulator (textured full-width draws stretched as if they were fades).
- APK revision: a stale cached string. scm_rev.cpp is written when CMake configures. 16880c705 was built from its own tree but says bd9cdd3. This APK is a clean build and carries 86b71c3d8.
- Not tested: the Retroid, a Vulkan picture, real speed, a real foul in IE2, IE2's map of towns with places to choose.
