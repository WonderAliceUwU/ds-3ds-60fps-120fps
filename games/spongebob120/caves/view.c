// Widescreen: what the emulator shows at the sides of a DS screen.
#include "sb.h"

u32 root(u32 x)                                              // square root of a number under 2^26
{
    u32 r = 0;
    for (u32 b = 0x1000; b; b >>= 1) if ((r + b) * (r + b) <= x) r += b;
    return r;
}

// WideMelon's widescreen draws more 3D at the sides, but the sky is a 2D layer: there the sides were black. The layer goes
// round as the camera turns, so its two ends join and the emulator can go on with it at the sides (256 pixels wide, or 512
// as in Jellyfish Fields). Asked for only while that is all the 2D behind the 3D: a picture or a text would be seen twice.
// The emulator then leaves the bars at the top where a DS has them: sprites_wide() takes them to the sides.
#define SIDES R32(0x04FFFA84)                                // reads: pixels of room | screens with room << 8 (1 top, 2 bottom); 0 on a DS

u32 sky(void)                                         // what to ask for
{
    u32 room = SIDES;
    if (!room) return 0;
    u32 where = room >> 8 & (R16(0x04000304) & 0x8000 ? 1 : 2);              // the screen of the 3D
    return where && (R32(0x04000000) & 0x30F0F) == 0x10308 ? (room & 0xFF) | where << 24 : 0;       // 3D and layer 1
}

// What is outside the view is not drawn, and the game's view is 4:3: in a wide one platforms and people appeared at once when
// they were already well inside the picture. In place of the call that turns a side of the view (its normal, n) with the
// camera: the left and the right one are opened as much as the emulator shows. Without widescreen, nothing changes.
void widen(const s32* view, const s32* n, s32* out)
{
    void (*turned)(const s32*, const s32*, s32*) = (void*)0x01FFE038;
    s32 w[3];
    u32 room = SIDES & 0xFF;
    if (room && n[0] && !n[1] && n[2] > 0) {
        s32 x = n[0], z = n[2] + ((n[2] * (s32)room) >> 7);
        u32 a = x < 0 ? -x : x, l = root(a * a + z * z), i = 0, k = 0;      // and its length is one again
        for (u32 g = 0x1000; g; g >>= 1) {
            if ((i + g) * l <= a << 12) i += g;
            if ((k + g) * l <= (u32)z << 12) k += g;
        }
        w[0] = x < 0 ? -(s32)i : (s32)i; w[1] = 0; w[2] = k;
        n = w;
    }
    turned(view, n, out);
}
