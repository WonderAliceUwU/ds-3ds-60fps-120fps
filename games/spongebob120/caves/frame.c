// One step of the game lasts two VBlanks of 60 Hz (30 steps a second). At 120 Hz that is four, and the game's own work
// (logic and writing down the 3D) takes less than one of them. Then:
//
//   tick   0           1           2           3           4 = 0 of the next step
//          | logic     |           |           |           |
//          |  send 1/4 | send 2/4  | send 3/4  | send real |
//   shows  | last one  | 1/4       | 2/4       | 3/4       | the real one, when the original shows it
//
// The same code makes the 60 fps version (T = 1): a step is two refreshes, one picture in between, then the real one.
//
// Register 04FFFA80 (WideMelon 120): writing 2 asks for 120 Hz, reading gives 2 where it can be had.
#include "sb.h"

#ifndef T
#define T 2                                                  // refreshes of the display per VBlank the game hears of
#endif
#define NEXT (T == 2 ? (D.tick + 2) & ~1u : D.tick + 1)      // the next of those

#define RATE    R32(0x04FFFA80)
#define FRAMES  R32(R32(0x02170F14) + 0x14)                  // the game's VBlank count
#define LIMIT   R32(0x0217116C)                              // count at which the next step may begin
#define PERSTEP S16(0x02171164)                              // VBlanks per step: 2, in some loads 1
#define TEXTURES 0x021711CC

typedef struct { u32 at, was, now; } Patch;
extern Patch PATCHES[];                                      // sites in the ITCM, where codes cannot write

// WideMelon's widescreen draws more 3D at the sides, but the sky is a 2D layer: there the sides were black. The layer goes
// round as the camera turns, so its two ends join and the emulator can go on with it at the sides (256 pixels wide, or 512
// as in Jellyfish Fields). Asked for only while that is all the 2D behind the 3D: a picture or a text would be seen twice.
// The emulator then leaves the bars at the top where a DS has them: sprites_wide() takes them to the sides.
#define SIDES R32(0x04FFFA84)                                // reads: pixels of room | screens with room << 8 (1 top, 2 bottom); 0 on a DS

static u32 sky(void)                                         // what to ask for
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

void step(void)
{
    if (D.magic != 0x53423132) {                             // the memory of the caves is taken for the first time
        u32* p = (u32*)&D;
        for (u32 i = 0; i < sizeof(Data) / 4; i++) p[i] = 0;
        D.magic = 0x53423132;
    }
    for (Patch* p = PATCHES; p->at; p++) if (R32(p->at) == p->was) R32(p->at) = p->now;
    u32 side = sky();
    if (side != D.side) { D.side = side; D.oamok = 0; }      // the bars jump: no pictures of them in between
    // Asked for in every step: a saved state brings our fields back, but not the display's rate.
    if (T == 2) RATE = 2;
    if (T == 1 || RATE == 2) {
        if (D.hz != 2) {
            D.valid = D.rec = D.oamok = 0;
            D.tick = 0; D.start = 0; D.cost = 60; D.used = 263;
            D.hz = 2;
        }
    } else { D.hz = 0; D.rec = 0; D.valid = 0; }
}

static u32 textures_pending(void)                            // new textures go to the video memory in this step's VBlank
{
    static const u32 lists[2] = { 0x021711CC, 0x021711C8 };
    for (int i = 0; i < 2; i++) {
        u32 l = R32(lists[i]);
        if (!l) continue;
        l += 0x20;
        for (u32 n = R32(l); n != l && n; n = R32(n)) {
            u32 h = R16(n + 8);
            if (h != 0x7FFF && (h & 0x8000)) return 1;
        }
    }
    return 0;
}

static u32 lines(void)                                       // lines since the last VBlank began
{
    u32 v = VCOUNT;
    return v >= 192 ? v - 192 : v + 71;
}

// Waits for the game's VBlank `e` and returns the one it got: another thread (loading) may have held us, and the game
// writes the layers' registers next: never in the middle of a picture.
static u32 until(u32 e)
{
    for (;;) {
        halt_until_tick(e);
        if (D.tick == e && lines() <= 35) return e;
        e = NEXT;
    }
}

int present(void)
{
    if (D.hz != 2) { sprites_wide(D.side & 0xFF); SIDES = D.side; return 0; }
    u32 (*finish)(u32) = (u32 (*)(u32))0x020B58E4;           // adds the swap to the list and sends what is left
    s32 per = PERSTEP; if (per < 1) per = 1;
    u32 end = D.start + per * T;

    if (!D.rec) {                                            // the first step after a change: sent as it was drawn
        u32 e = NEXT;
        if ((s32)(end - e) > 0) e = end;
        halt_until_tick(e - 1);
        finish(0);
        sprites_wide(D.side & 0xFF);
        SIDES = D.side;                                      // from the next picture on
        end = until(e);
    } else {
        finish(0);
        sprites_wide(D.side & 0xFF);
        Buf* c = &B[D.cur];
        if (!c->full && D.pendn > OUTWORDS / 2) D.valid = 0;
        if (!c->full && c->n < MAXENT) {                     // what came after the last model, the swap with it
            Ent* e = &c->e[c->n++];
            e->key = 0; e->ext = 0; e->bytes = 0; e->ring = D.pend; e->nring = D.pendn;
        }
        D.used = lines() + (D.tick - D.start) * 263;
        if (D.valid && !c->full && end - D.start <= 8 && (s32)(end - D.tick) > 1) {
            D.pending = textures_pending();                  // new ones: the pictures in between use only the old ones
            match_streams();
            match_parts();
            if (!camera_cut()) {
                u32 len = end - D.start;
                static const u16 part[9] = { 0, 4096, 2048, 1365, 1024, 819, 683, 585, 512 };
                for (u32 t = D.tick + 1; t != end; t++) {
                    u32 now = D.tick;
                    if ((s32)(t - now) <= 0) continue;       // its time is over
                    u32 l = lines();
                    if (t == now + 1 && l + D.cost + 8 > 263) { D.skipped++; continue; }
                    s32 f = (t - D.start) * part[len];
                    send_between(f);
                    sprites_between(f);
                    wait_dma();
                    D.cost = lines() + (D.tick - now) * 263 - l;
                    halt_until_tick(t);
                    if (D.tick == t && lines() <= 35) { layers_between(f); D.shown++; }
                }
            }
        }
        if (!c->full) {                                      // the real one: at the next VBlank of the game, not before `end`
            u32 e = NEXT;
            if ((s32)(end - e) > 0) e = end;
            halt_until_tick(e - 1);
            send_real();
            wait_dma();
            SIDES = D.side;
            if ((s32)(D.tick - e) >= 0) e = NEXT;
            end = until(e);
            D.valid = 1;
        } else {
            u32 e = NEXT;
            if ((s32)(end - e) > 0) e = end;
            wait_dma();
            SIDES = D.side;
            end = until(e);
            D.valid = 0;
        }
        sprites_keep();
        D.cur ^= 1;
    }
    Buf* c = &B[D.cur];
    c->n = c->nw = c->ncam = c->full = 0;
    D.pend = D.pendn = 0;
    D.rec = 1;
    D.start = end;
    LIMIT = FRAMES + PERSTEP;
    return 1;
}

void late(void)                                              // buttons and stylus: read in line 0, where they are renewed
{
    u32 wait = D.waited;
    D.waited = 0;
    if (D.hz != 2 || !D.valid) return;
    D.peak -= D.peak >> 5;                                   // the longest of the last steps: they come and go
    u32 u = D.used - wait;
    if (u > 263) u = 263;                                    // a load: must not count for seconds
    if (u > D.peak) D.peak = u;
    if (D.peak + 71 + D.cost + 16 > 263) return;                 // only if the first picture is in time
    if (VCOUNT < 192 || D.tick != D.start) return;
    D.waited = 263 - VCOUNT;
    while (VCOUNT >= 192 && D.tick == D.start) ;
}
