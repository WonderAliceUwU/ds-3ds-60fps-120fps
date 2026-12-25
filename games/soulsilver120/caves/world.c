// What in the free overworld is not motion runs at the original rate there: once every 4 steps, with FLAG cleared, so it does
// exactly what it did (see world.s for the characters' movements). T.step counts steps.
#include "menu.h"
#define FLAG R8(0x023DF0F0)
typedef void (*Fn)(u32, u32);

static void once(u32 f, u32 a, u32 b)
{
    u32 flag = FLAG;
    if (flag && T.step & 3) return;
    FLAG = 0;
    ((Fn)f)(a, b);
    FLAG = flag;
}

// Tasks of the field that run every step (overlay 1 is loaded whenever FLAG is set).
static const u32 EVERY[] = {
    0x0205F12D,                                              // characters (world.s)
    0x02068BFD,                                              // field effects (world_effect)
    0x021FA565, 0x021FA7F9, 0x021EB56D,                      // characters' textures and drawings, flat sprites
    0x0225A321,                                              // the menu of the lower screen
};
void world_task(u32 task, u32 data, u32 f, u32 manager)
{
    if (!FLAG || manager != R32(GSYSTEM + 0x18)) { ((Fn)f)(task, data); return; }
    for (u32 i = 0; i < sizeof EVERY / 4; i++) if (EVERY[i] == f) { ((Fn)f)(task, data); return; }
    once(f, task, data);
}

// Effects that follow a character run every step. What they count (words of their data, one bit each) goes on only in one step
// of 4. The other effects stay in their place: the original rate is enough and exact.
static const u32 FOLLOW[][2] = {
    { 0x021FD37D, 0 }, { 0x021FD719, 0 }, { 0x021FD92D, 0 },             // follows, shadows
    { 0x021FDB45, 1 << 10 | 1 << 13 }, { 0x021FE059, 1 << 10 | 1 << 13 }, { 0x021FDF21, 1 << 16 | 1 << 19 },   // reflections: their shimmer
    { 0x021FE8C9, 1 << 7 | 1 << 8 },                                     // surfing: up and down
    { 0x021FEB8D, 0 }, { 0x02203F6D, 0 },
    { 0x021FED59, 0 }, { 0x021FEEA9, 0 },                                // 3D animations, their clock looks at FLAG
    { 0x02200615, 0 },                                                   // emotes, cut in fxtable.s
    { 0x0220093D, 1 << 7 | 1 << 8 },                                     // arrow of an exit: blink
    { 0x02203CB9, 1 | 1 << 1 | 1 << 5 | 1 << 7 | 1 << 10 | 0x03FF0000 }, // follower's emote
};
void world_effect(u32 e, u32 data, u32 f)
{
    if (FLAG) {
        for (u32 i = 0; i < sizeof FOLLOW / 8; i++) {
            if (FOLLOW[i][0] != f) continue;
            u32 mask = T.step & 3 ? FOLLOW[i][1] : 0, was[26]; u32* w = (u32*)data;
            for (int j = 0; j < 26; j++) if (mask >> j & 1) was[j] = w[j];
            ((Fn)f)(e, data);
            if (R32(e) & 1) for (int j = 0; j < 26; j++) if (mask >> j & 1) w[j] = was[j];
            return;
        }
    }
    once(f, e, data);
}
