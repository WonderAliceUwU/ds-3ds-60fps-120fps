// The game itself at 120 steps a second (it takes 30): one step, one picture, nothing in between is made up.
// With T = 1, at 60 on a display of 60 Hz, in any emulator: the same with half as many steps, and D.hz is always 2.
//
// Most of the game goes by a clock in seconds: it only has to count VBlanks of 1/120 (sites in notes/build_codes.py).
// What did a fixed amount per step is here: the physics of players, enemies and things (a world of particles with its own
// time per step), the walk indoors, and rounding errors that were the same in each step and so became four times as large.
#include "sb.h"

#define RATE    R32(0x04FFFA80)
#define FRAMES  R32(R32(0x02170F14) + 0x14)                  // the game's VBlank count
#define LIMIT   R32(0x0217116C)                              // count at which the next step may begin
#define SIDES   R32(0x04FFFA84)
#define K (2 * T)                                            // steps per step of the original
#define DT (0x44 / T)                                        // the clock's time for a VBlank, 1/60 or 1/120 s
#define DT0 0x888                                            // 1/30, 16.16

typedef struct { u32 at, was, now; } Patch;
extern Patch PATCHES[];

static s32 per(s32 v, int faster) { return faster ? v / K : v * K; }

// A world made for the other rate (a state saved without this code, a new level): its time per step, and what its bodies
// keep per step: the last place of each particle (their speed) and the speed limits.
static void retime(u32 w, u32 dt)
{
    int faster = dt < R32(w + 0x2C);
    R32(w + 0x2C) = dt;
    R32(w + 0x30) = per(R32(w + 0x30), !faster);
    u32 b = R32(w + 12);
    for (int n = 0; b && n < 200; n++, b = R32(b + 0x9C)) {
        for (u32 a = b + 0x94; a <= b + 0x98; a += 4) if ((s32)R32(a) > 0) R32(a) = per(R32(a), faster);
        u32 q = R32(b + 0x10);
        for (s32 i = R32(b + 0x14); i > 0; i--, q += 32)
            for (u32 a = q; a <= q + 4; a += 4) R32(a + 8) = R32(a) - per(R32(a) - R32(a + 8), faster);
    }
}

// In place of the call that moves a world one step. dt: time since the last step, DT per VBlank: a step that came late
// moves it as often as it should have.
void world(u32 w, u32 zero, u32 dt)
{
    void (*move)(u32, u32) = (void*)0x01FFBD58;
    int fast = D.hz == 2, n = fast ? dt / DT : 1;
    u32 want = fast ? DT0 / K : DT0;
    if (R32(w + 0x2C) != want) retime(w, want);
    if (n > K) n = K;
    do move(w, zero); while (--n > 0);
}

// A body gets the speed v (per step) along an axis; i: which of its particles is being written, from 1. What is missing of a
// push, three quarters (at 60, half), or 0. Against the speed of the whole body, never of the particle: crates get their own speed again in every step,
// and taking the shaking of a corner for a push made it grow until the crate flew away.
s32 hop(u32 b, s32 v, s32 i, s32 axis)
{
    static s32 more[2];
    if (D.hz != 2) return 0;
    if (i == 1) {
        s32 n = R32(b + 0x14), q = R32(b + 0x10) + axis * 4, sum = 0;
        for (s32 k = 0; k < n; k++, q += 32) sum += (s32)(R32(q) - R32(q + 8));
        s32 grown = v - ((s32 (*)(s32, s32))0x020D45CC)(sum, n);      // the game's division, all in code
        int push = (grown ^ v) >= 0 && (grown > 0x440 / T || grown < -0x440 / T);  // faster, and over 1 unit/s: less is gravity undone
        more[axis] = push ? grown * (K - 1) : 0;
    }
    return more[axis];
}

// Water that falls: its picture, 64 high, moves by 495 in a step of 1/30, so what is seen is 17 the other way, like the wheel of a
// cart in a film. A quarter of 495 would be seen as 8, twice as fast. Here a quarter of what was seen. speed: 20.12, times 30/100.
s32 fall(s32 speed)
{
    s32 d = ((s32 (*)(s32, s32))0x020D45CC)(speed * 30 * 33, 100), high = 64 * ONE;
    return (((d + high / 2) & (high - 1)) - high / 2) / K;
}

// Milking jellyfish. The place of a sprite is kept in whole pixels: a drop falls 3 or more in a step of the original, but under one
// in a step here, and stayed where it was. Here its place is kept with its fraction, and it moves a quarter of the whole pixels
// that the original would.
static s32 drop[40][2];
s32 drop_new;                                                // the last one asked for has just been put there by the game

void drop_at(u32 sprite, s32* x, s32* y, u32 i)
{
    ((void (*)(u32, s32*, s32*))0x020BC20C)(sprite, x, y);
    if (D.hz != 2) return;
    s32* d = drop[i];
    drop_new = d[0] >> 12 != *x >> 12 || d[1] >> 12 != *y >> 12;
    if (drop_new) { d[0] = *x; d[1] = *y; }
    *x = d[0]; *y = d[1];
}

void drop_to(u32 sprite, s32 x, s32 y, u32 i)
{
    if (D.hz == 2) {
        s32* d = drop[i];
        d[0] = x = d[0] + (((x - d[0]) * K >> 12 << 12) / K);
        d[1] = y = d[1] + (((y - d[1]) * K >> 12 << 12) / K);
    }
    ((void (*)(u32, s32, s32))0x020BC230)(sprite, x, y);
}

// A step of the original lets out a drop for each unit of milk, and a small one for the rest: here, once in four steps. This is
// only called in the steps in which the leg gets longer.
void milk(u32 game, s32 leg, s32 small, s32 much)
{
    static s32 sum, last;
    void (*let)(u32, s32, s32) = (void*)0x0209A698;
    if (D.hz != 2) { let(game, leg, small); return; }
    s32 now = R32(R32(0x02170F18) + 0x14);
    sum += much;
    if ((u32)(now - last) > 2 * K) last = now - 1;           // a new pull
    if (now - last < K) return;
    for (; sum > 0; sum -= ONE) let(game, leg, sum < ONE);
    sum = 0; last = now;
}

// Turns p by the angle a (degrees, 16.16). The game's own looked up a and -a one entry apart in its table of sines: to a
// slope's own axes and back was 1/4096 of a turn off, always to the same side, in every step.
void turn(s32* p, s32 a)
{
    const s16* t = (const s16*)0x020F8D2C;                   // sines of the first quarter: 1024, 12 bits
    u32 i = (u32)((a < 0 ? -a : a) >> 4) / 360;
    s32 v[2];
    for (int k = 0; k < 2; k++, i += 1024) {                 // sine, cosine
        u32 r = i & 1023;
        s32 x = i & 1024 ? (r ? t[1024 - r] : ONE) : t[r];
        v[k] = (i & 2048 ? -x : x) << 4;
    }
    s32 s = a < 0 ? -v[0] : v[0], c = v[1];
    s32 one = (s32)(((s64)s * s + (s64)c * c) >> 17);        // half its length squared: brought to one, or it would grow
    s32 f = 0x18000 - one;
    s = (s32)(((s64)s * f) >> 16); c = (s32)(((s64)c * f) >> 16);
    s64 x = p[0], y = p[1];
    p[0] = (s32)((x * c - y * s + 0x8000) >> 16);
    p[1] = (s32)((x * s + y * c + 0x8000) >> 16);
}

void step(void)
{
    if (D.magic != 0x53423133) {                             // the memory of the caves is taken for the first time
        u32* p = (u32*)&D;
        for (u32 i = 0; i < sizeof(Data) / 4; i++) p[i] = 0;
        D.magic = 0x53423133;
    }
    for (Patch* p = PATCHES; p->at; p++) if (R32(p->at) == p->was) R32(p->at) = p->now;
    D.side = sky();
    if (T == 2) RATE = 2;                                    // in every step: a saved state does not bring it back
    D.hz = T == 1 || RATE == 2 ? 2 : 0;
    u32 q = D.tick / K;                                      // one step of four (at 60, of two) is the first in its 1/30 s
    D.beat = D.hz != 2 || q != D.last;
    D.last = q;
}

int present(void)                                            // sends the picture and waits for the next step's time
{
    u32 (*finish)(u32) = (u32 (*)(u32))0x020B58E4;
    sprites_wide(D.side & 0xFF);
    if (D.hz != 2) { SIDES = D.side; return 0; }
    finish(0);
    SIDES = D.side;
    u32 e = D.tick + 1;
    for (;;) {
        halt_until_tick(e);
        u32 v = VCOUNT;
        if (D.tick == e && v >= 192 && v < 228) break;       // the layers' registers are written next: not in a picture
        e = D.tick + 1;
    }
    LIMIT = FRAMES + 1;
    return 1;
}
