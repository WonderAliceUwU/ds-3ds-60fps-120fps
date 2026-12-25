#!/bin/bash
set -e
git apply asm-path.patch
trap 'git checkout -q tools/asm.py' EXIT
A="python tools/asm.py asm"; h(){ printf ".thumb\n$2\n" > $S/hk.s; $A $1 -f $S/hk.s; }
for x in "023DB010 anim an" "023DB080 anim_turn tu" "023DB0B0 sprite sp" "023DB170 texture tx"; do set -- $x; $A $1 -f games/sonicc/caves/$2.s > $S/$3.txt; echo $2 $(sed -n '1p;$p' $S/$3.txt); done
h 0205A2C4 'bl 0x023DB010' > $S/h_an.txt; h 020CF16C 'bl 0x023DB080' > $S/h_tu.txt
h 0202B988 'ldr r0,[sp,#0xd4]\nbl 0x023DB0B0\nstr r0,[sp,#0x74]' > $S/h_sp.txt
h 020CF998 'lsrs r1,r1,#0x10\nmovs r2,r2\nadds r3,r4,#0\nbl 0x023DB170\nldr r1,[r4,#0x10]' > $S/h_tx.txt; cat $S/h_*.txt
{ cat $S/codes_old.txt; cat <<'X'

## Characters animated at 120 (cave sources: caves/anim.s, anim_move.s, anim_turn.s). The game moves skeletal
## animations in whole frames, 30 poses a second at any refresh. These codes give the animation the time left over as
## a fraction of a frame and turn on the interpolation of the NitroSystem library, which the game never uses.
# Cave: fraction of a frame and interpolation flags.
X
cat $S/an.txt; echo "# Animation update: str r0,[r5,#8] / cmp r3,#0  ->  bl 0x023DB010 (Thumb)"; cat $S/h_an.txt
echo "# Interpolated translation: moves of more than 32 units a frame (parts being hidden) stay as in the original."
awk '$1<="020CEA48"||$1>="020CEADC"' $S/mv.txt | grep -v 020CEA4C
echo "# Cave: turns of more than 90 degrees in a frame stay as in the original."; cat $S/tu.txt
echo "# Interpolated rotation: ldr r1,[sp] / ldr r2,[sp,#0x40]  ->  bl 0x023DB080 (Thumb)"; cat $S/h_tu.txt
echo; echo "## Menus and icons animated at 120 (cave source: caves/sprite.s). Their angle, size and position changed 30 or 60
## times a second; now they also move between two frames of the animation."
echo "# Cave: the animation's frame, placed between this one and the next."; cat $S/sp.txt
echo "# Sprite drawing: bl 0x020C9404  ->  bl 0x023DB0B0 (Thumb), with the halfwords around it."; cat $S/h_sp.txt
echo; echo "## Sliding textures (water, effects) at 120 (cave source: caves/texture.s): 30 steps a second in the original."
echo "# Cave: this frame and the next one, mixed by time."; cat $S/tx.txt
echo "# Texture animation: asrs r2,r2,#12 removed, bl 0x020CF83C  ->  bl 0x023DB170 (Thumb), with what is around it."; cat $S/h_tx.txt; } > $S/new_codes.txt
cp $S/new_codes.txt games/sonicc/codes.txt
