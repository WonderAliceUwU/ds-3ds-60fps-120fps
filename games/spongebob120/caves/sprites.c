// Sprites and 2D layers in the pictures in between. The graphics in the video memory are those of the last step until
// the game's own uploads: what is shown is the last step's sprites and layers, on their way to where this one has them.
#include "sb.h"

#define QUEUE  R32(0x02173574)                               // copies to do in the VBlank: {from, to, bytes} at +BC
#define REGS_A R32(0x02173620)                               // the layers' registers, main and sub screen
#define REGS_B R32(0x0217361C)
#define NONE   0xFF

static u8 TO[2][128];                                        // which sprite of this step an old one becomes
static u32 matched;
static void palettes(s32 f, int first);

static const u16* queued(u32 to, u32 bytes)                  // what this step will copy to `to`, or 0: nothing
{
    u32 q = QUEUE;
    if (!q) return 0;
    u32 n = R32(q + 0x18BC); if (n > 512) return 0;
    const u16* from = 0;
    for (u32 a = q + 0xBC; n--; a += 12) if (R32(a + 4) == to && R32(a + 8) == bytes) from = (const u16*)R32(a);
    return from;
}

static const u16* fresh(int e) { return queued(0x07000000 + e * 0x400, 0x400); }

static s32 dx(const u16* a, const u16* b) { return (((b[1] & 511) - (a[1] & 511) + 256) & 511) - 256; }
static s32 dy(const u16* a, const u16* b) { return (((b[0] & 255) - (a[0] & 255) + 128) & 255) - 128; }
static u32 away(const u16* a, const u16* b) { s32 x = dx(a, b), y = dy(a, b); return (x < 0 ? -x : x) + (y < 0 ? -y : y); }
// Not drawn: switched off, or left just under the screen, where the game puts the ones it does not need.
static int hidden(const u16* a) { return (a[0] & 0x300) == 0x200 || (a[0] & 0xFF) == 192; }

// Equal drawings are common (two eyes, letters), and one sprite more or less moves all the others in the list. So first
// come those that hardly moved: at the same place of the list, then anywhere. Larger moves count only at the same place
// of a list with as many sprites as before; last, one that changed its drawing.
static void match(int e, const u16* n)
{
    static const u8 reach[4] = { 6, 10, 48, 16 };
    const u16* o = OLDOAM[e];
    u8 used[128];
    int count = 0;
    for (int i = 0; i < 128; i++) {
        TO[e][i] = NONE; used[i] = hidden(n + i * 4);
        count += used[i] - hidden(o + i * 4);
    }
    for (int pass = 0; pass < (count ? 2 : 4); pass++)
        for (int i = 0; i < 128; i++) {
            const u16* a = o + i * 4;
            if (TO[e][i] != NONE || hidden(a)) continue;
            u32 best = reach[pass] + 1; int to = NONE;
            for (int j = pass == 1 ? 0 : i; j < 128; j++) {
                const u16* b = n + j * 4;
                if (!used[j] && !((a[0] ^ b[0]) & 0xFF00) && !((a[1] ^ b[1]) & 0xC000)
                    && !((a[2] ^ b[2]) & (pass == 3 ? 0xFC00 : 0xFFFF))) {
                    u32 d = away(a, b);
                    if (d < best) { best = d; to = j; if (!d) break; }
                }
                if (pass != 1) break;
            }
            if (to != NONE) { TO[e][i] = to; used[to] = 1; }
        }
}

void sprites_between(s32 f)
{
    palettes(f, !(matched & 4));
    matched |= 4;
    for (int e = 0; e < 2; e++) {
        const u16 *n = fresh(e), *o = OLDOAM[e];
        u16* m = MIDOAM[e];
        for (int i = 0; i < 512; i += 2) *(u32*)(m + i) = *(const u32*)(o + i);
        if (!n || !D.oamok) continue;
        if (!(matched & 1 << e)) { match(e, n); matched |= 1 << e; }
        for (int i = 0; i < 128; i++) {
            int j = TO[e][i];
            if (j == NONE) continue;
            const u16 *a = o + i * 4, *b = n + j * 4;
            m[i*4] = (a[0] & 0xFF00) | ((a[0] + lerp(0, dy(a, b), f)) & 0xFF);
            m[i*4+1] = (a[1] & 0xFE00) | ((a[1] + lerp(0, dx(a, b), f)) & 0x1FF);
            if (a[0] & 0x100) {
                int p = (a[1] >> 9 & 31) * 16 + 3, q = (b[1] >> 9 & 31) * 16 + 3;
                for (int k = 0; k < 16; k += 4) m[p + k] = lerp((s16)o[p + k], (s16)n[q + k], f);
            }
        }
    }
}

// Fades: the game darkens the palettes, 9 steps of 3 or 4 levels. A palette that changes more than that is another one.
// A layer's palette (0, 2) goes into the queue in the game's next VBlank; until then its owner knows colours and level.
static u32 faded;                                            // bit: this palette is on its way

static u32 shade(u32 c, u32 level)                           // as the game does it
{
    if (level == ONE) return c;
    return (level * (c & 31) >> 12) | (level * (c >> 5 & 31) >> 12) << 5 | (level * (c >> 10 & 31) >> 12) << 10;
}

static void palettes(s32 f, int first)
{
    if (first) faded = 0;
    for (int p = 0; p < 4; p++) {
        if (!first && !(faded & 1 << p)) continue;
        u32 to = 0x05000000 + p * 0x200, level = ONE;
        const u16* n = queued(to, 0x200);
        u32 owner = p & 1 ? 0 : p ? REGS_B : REGS_A;
        if (owner) owner = R32(owner + 0x24);
        if (owner && *(volatile u8*)(owner + 0x2C) && R32(owner + 0x1C) == to && !(R32(owner + 0x44) & 1)) {
            level = R32(owner + 0x38); n = (const u16*)R32(owner + 0x3C);
        }
        if (!n || level > ONE) continue;
        u16* o = OLDPAL[p];
        if (first) {
            u32 most = 0;
            for (int i = 0; i < 256; i++) {
                u32 a = o[i] = R16(0x05000000 + p * 0x200 + i * 2), b = shade(n[i], level);
                if (!((a ^ b) & 0x7FFF)) continue;
                for (int s = 0; s < 15; s += 5) {
                    s32 d = (s32)(b >> s & 31) - (s32)(a >> s & 31);
                    if (d < 0) d = -d;
                    if ((u32)d > most) most = d;
                }
            }
            if (!most || most > 5) continue;
            faded |= 1 << p;
        }
        for (int i = 0; i < 256; i++) {
            u32 a = o[i], b = shade(n[i], level), c = 0;
            if (a != b) for (int s = 0; s < 15; s += 5) c |= lerp(a >> s & 31, b >> s & 31, f) << s; else c = a;
            MIDPAL[p][i] = c;
        }
    }
}

static s32 between(s32 a, s32 b, s32 f)                      // a layer's scroll; far away: it was put there, not moved
{
    s32 d = ((b - a + 256) & 511) - 256;
    return d > 64 || d < -64 ? a : a + lerp(0, d, f);
}

void layers_between(s32 f)
{
    for (int p = 0; p < 4; p++) if (faded & 1 << p) {
        volatile u32* to = (volatile u32*)(0x05000000 + p * 0x200);
        for (int i = 0; i < 128; i++) to[i] = ((const u32*)MIDPAL[p])[i];
    }
    for (int e = 0; e < 2; e++) {
        if (D.oamok) {
            volatile u32* to = (volatile u32*)(0x07000000 + e * 0x400);
            const u32* m = (const u32*)MIDOAM[e];
            for (int i = 0; i < 256; i++) to[i] = m[i];
        }
        const s32 *n = (const s32*)(e ? REGS_B : REGS_A), *o = D.bg[e];
        if (!n || !D.oamok) continue;
        u32 io = 0x04000000 + e * 0x1000;
        for (int b = 0; b < 4; b++) {
            int x = 15 + b * 10;
            if (o[x] != n[x] || o[x+1] != n[x+1])
                R32(io + 0x10 + b * 4) = (between(o[x], n[x], f) & 511) | (between(o[x+1], n[x+1], f) & 511) << 16;
        }
        for (int b = 2; b < 4; b++) {                        // turned and scaled layers
            int x = 30 + (b - 2) * 10, same = 1;
            for (int k = 0; k < 9; k++) if (o[x + k] != n[x + k]) same = 0;
            if (same) continue;
            s32 m[9];
            for (int k = 0; k < 9; k++) m[k] = lerp(o[x + k], n[x + k], f);
            void (*affine)(u32, const s32*, s32, s32, s32, s32) = (void*)0x020C8D04;
            affine(io + 0x20 + (b - 2) * 16, m, m[7], m[8], m[5], m[6]);
        }
    }
}

void sprites_keep(void)
{
    for (int e = 0; e < 2; e++) {
        const u32* n = (const u32*)fresh(e);
        if (!n && !D.oamok) n = (const u32*)(0x07000000 + e * 0x400);
        if (n) for (int i = 0; i < 256; i++) ((u32*)OLDOAM[e])[i] = n[i];
        const s32* r = (const s32*)(e ? REGS_B : REGS_A);
        if (r) for (int i = 0; i < 50; i++) D.bg[e][i] = r[i];
    }
    matched = faded = 0;
    D.oamok = 1;
}

// In a wide view: the health at the left and the bar at the right go to the sides. They are always there together, with a
// face (32x32) at x = 1 and another at 233: those tell that the list is new and has not been moved yet.
// Health: up to 8 bubbles (16x16) at x = 27, 37 ... 97. Bar: 10 at 129 ... 219. Between them, at 111, an item with its number
// (32x32 and 8x8) that stays in the middle. A bubble that grows is drawn from 8 pixels before.
void sprites_wide(u32 side)
{
    u16* n = side ? (u16*)fresh(0) : 0;
    if (!n) return;
    int faces = 0;
    for (int i = 0; i < 128; i++) {
        const u16* a = n + i * 4;
        if (hidden(a) || (a[0] & 0xC000) || (a[1] & 0xC000) != 0x8000) continue;
        faces |= (a[1] & 511) == 1 ? 1 : (a[1] & 511) == 233 ? 2 : 0;
    }
    if (faces != 3) return;
    for (int i = 0; i < 128; i++) {
        u16* a = n + i * 4;
        u32 x = a[1] & 511, y = (a[0] + 32) & 255;
        if (hidden(a) || y > 44) continue;                   // the top 12 lines, or coming in from above
        u32 bubble = !(a[0] & 0xC000) && (a[1] & 0xC000) == 0x4000;
        if (x < 104) x -= side; else if (x < 256 && x >= (bubble ? 116 : 200)) x += side; else continue;
        a[1] = (a[1] & 0xFE00) | (x & 511);
    }
}
