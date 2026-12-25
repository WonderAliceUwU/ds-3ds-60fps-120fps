// Spider-Man: Web of Shadows (USA): two sums the game does once per step that do not survive shorter steps.
// Compiled for F = 2 and F = 4 (build_codes.py). Stubs: motionhooks.s. Worked out in games/wos/GAME.md, "Shorter steps".
//
// 1. Falling. Each step does  y += v - g; v -= g.  With v / F and g / F^2 the speed is the original's at every
//    original step, but the way fallen in between is g (F-1) / 2F short, so jumps went 3-5 % higher. Each small step
//    now moves g (F-1) / 2 more (g the small one), and the speed does not hear of it.
//    Only in free fall: a state that writes the speed in every step (hovering while hitting, ramps) is left alone.
// 2. The rope of the web swing. The hanging point is moved by its speed and pulled back to the circle, D -> L. That
//    also scales the speed along the circle by L/D: a brake, (v/L)^2 of the speed in a step. Steps of 1/F brake 1/F of
//    that in the same time, so swings grew. The missing F-1 parts are put here. (D - L) without the change of rope
//    length, which is already divided.
typedef unsigned int u32; typedef int s32; typedef unsigned char u8;
#define R32(a) (*(volatile u32*)(a))
#define G      R32(0x0237069C)              // copy of the game's step counter (gcopy.s)
#define NREC   32
#define fx_div ((s32 (*)(s32, s32))0x020FA840)      // (a << 12) / b
#define move   ((void (*)(u8*, s32*, s32*))0x02070A5C)

#if F == 4
#define G921 58             // 921 / 16 = 57.5625: one less in 7 of 16 steps
#define TRIM ((G * 7 & 15) < 7)
#else
#define G921 230            // 921 / 4 = 230.25: one more in 1 of 4 steps
#define TRIM (-(s32)((G & 3) == 0))
#endif

typedef struct { u8* who; u32 step; s32 speed, owed; } Fall;
typedef struct { s32 dist, len; u32 step; u8* hit; s32 x, y; } Rope;
static inline s32 abs_(s32 a) { return a < 0 ? -a : a; }
s32 fall_extra;
Rope rope_last;
Fall falls[NREC];

// In place of move(who, delta, pos) at 0x020708E4. The caller's frame: -g at delta - 0x1C, v - g before its limits at
// delta - 0x6C.
void fall(u8* who, s32* delta, s32* pos)
{
    Fall* r = falls + ((u32)who >> 5 & (NREC - 1));
    s32 *moved = (s32*)(who + 0x264);
    s32 free, g = -delta[-7], raw = delta[-27], extra = 0, owed = 0;
    u32 now = G;
    if (g > 0 && raw == delta[1]) {
        s32 one = g * (F - 1) >> 1;
        if (r->who == who && r->step == now - 1 && r->speed == raw + g) {
            if (g == G921) delta[1] += TRIM;
            extra = one + r->owed;
        } else {
            owed = one;             // a new speed: a jump, or a state that holds it? the next step tells
        }
    }
    delta[1] -= extra;
    move(who, delta, pos);
    free = moved[1] == delta[1];
    fall_extra = free ? extra : 0;  // stopped by something: as it is
    r->who = who, r->owed = owed, r->step = free ? now : now - 2;
    if (rope_last.step == now) rope_last.hit = free && moved[0] == delta[0] ? 0 : who;
    delta[1] += extra;
    r->speed = delta[1];
}

void rope(u8* who, s32* v)
{
    u8* web = *(u8**)(who + 0x40) - 4;
    s32 len = *(s32*)(web + 0x98), x = *(s32*)(web + 0x78), y = *(s32*)(web + 0x7C), e, k, i;
    u32 now = G;
    if (rope_last.step != now - 1) {
        rope_last.len = len;
        v[1] -= G921 * (F - 1) >> 1;    // from free fall: its speed is the one of half an original step ago
    }
    if (abs_(x - rope_last.x) + abs_(y - rope_last.y) > 256) rope_last.len = len;   // bent round a corner: new anchor, new radius
    // held off the circle by a wall: a distance that stays is not a movement, and pulls the same at any step
    e = rope_last.hit ? 0 : rope_last.dist - rope_last.len;
    rope_last.hit = 0;
    if (e > len >> 3) e = len >> 3;
    if (e < -(len >> 3)) e = -(len >> 3);
    k = fx_div(e * (F - 1) << 10, len);
    for (i = 0; i < 2; i++) v[i] -= (s32)(((long long)v[i] * k + (1 << 21)) >> 22);
    rope_last.len = len, rope_last.x = x, rope_last.y = y;
    rope_last.step = now;
}
