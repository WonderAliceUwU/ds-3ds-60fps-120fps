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
