// Sprites and 2D layers in the pictures in between: those of the last step, on their way to where this one has them.
// Drawings and palettes are uploaded at the end of the step, so until then the old ones are shown.
#include "menu.h"
#define NEWOAM(e) ((const u16*)(0x021C3C08 + (e) * 0x540))   // the lists of the graphics library, sent at the end of the step
#define NONE 0xFF

static u8 TO[2][128];                                        // which sprite of this step an old one becomes
static s8 WENT[2][128][2];                                   // how far each sprite of the last list came

static s32 dx(const u16* a, const u16* b) { return (((b[1] & 511) - (a[1] & 511) + 256) & 511) - 256; }
static s32 dy(const u16* a, const u16* b) { return (((b[0] & 255) - (a[0] & 255) + 128) & 255) - 128; }
static u32 mag(s32 v) { return v < 0 ? -v : v; }
static int hidden(const u16* a) { return (a[0] & 0x300) == 0x200 || (a[0] & 0xFF) == 0xC0; }
static s32 clip(s32 v) { return v > 127 ? 127 : v < -127 ? -127 : v; }

void sprites_keep(void)
{
    for (int e = 0; e < 2; e++) {
        const volatile u32* o = (const volatile u32*)(0x07000000 + e * 0x400);
        for (int i = 0; i < 256; i++) ((u32*)OLDOAM[e])[i] = o[i];
    }
}

// Equal drawings are common, and one sprite more or less moves all the others in the list. First those that hardly
// moved: at the same place of the list, then anywhere. Long moves count only if they go on from the step before (a
// cursor that jumps to the next option jumps, as in the original). Last, those that changed their drawing.
static void match(int e)
{
    static const u8 reach[4] = { 8, 12, 80, 20 };
    const u16 *o = OLDOAM[e], *n = NEWOAM(e);
    u8 used[128];
    s8 went[128][2];
    for (int i = 0; i < 128; i++) { TO[e][i] = NONE; used[i] = hidden(n + i * 4); went[i][0] = went[i][1] = 0; }
    for (int pass = 0; pass < 4; pass++)
        for (int i = 0; i < 128; i++) {
            const u16* a = o + i * 4;
            if (TO[e][i] != NONE || hidden(a)) continue;
            u32 best = reach[pass] + 1; int to = NONE, near = pass == 0 || pass == 3;
            for (int j = near ? i : 0; j < 128; j++) {
                const u16* b = n + j * 4;
                if (!used[j] && !((a[0] ^ b[0]) & 0xFF00) && !((a[1] ^ b[1]) & 0xC000)
                    && !((a[2] ^ b[2]) & (pass == 3 ? 0xFC00 : 0xFFFF))) {
                    s32 x = dx(a, b), y = dy(a, b);
                    u32 d = mag(x) + mag(y);
                    if (pass == 2) {                         // it goes on: about as far as the last time
                        s32 wx = WENT[e][i][0], wy = WENT[e][i][1];
                        d = (wx | wy) ? mag(x - wx) + mag(y - wy) : d;
                        if (d > ((wx | wy) ? 6 + (mag(wx) + mag(wy)) / 2 : 24)) d = 255;
                    }
                    if (d < best) { best = d; to = j; if (!d) break; }
                }
                if (near) break;
            }
            if (to != NONE) {
                TO[e][i] = to; used[to] = 1;
                went[to][0] = clip(dx(a, n + to * 4)); went[to][1] = clip(dy(a, n + to * 4));
            }
        }
    for (int i = 0; i < 128; i++) { WENT[e][i][0] = went[i][0]; WENT[e][i][1] = went[i][1]; }
}

// A menu that opens may clear the sprites by itself in the middle of a step, and never send a list again for that screen:
// then they are its own until the next step.
static u8 THEIRS[2];
static void whose(int e)
{
    const volatile u32* o = (const volatile u32*)(0x07000000 + e * 0x400);
    THEIRS[e] = 0;
    for (int i = 0; i < 256; i++) if (o[i] != ((u32*)OLDOAM[e])[i]) { THEIRS[e] = 1; break; }
}

void sprites_between(s32 f)
{
    for (int e = 0; e < 2; e++) {
        const u16 *n = NEWOAM(e), *o = OLDOAM[e];
        u16* m = MIDOAM[e];
        if (!D.matched) { whose(e); match(e); }
        for (int i = 0; i < 512; i += 2) *(u32*)(m + i) = *(const u32*)(o + i);
        for (int i = 0; i < 128; i++) {
            int j = TO[e][i];
            if (j == NONE) continue;
            const u16 *a = o + i * 4, *b = n + j * 4;
            m[i*4] = (a[0] & 0xFF00) | ((a[0] + lerp(0, dy(a, b), f)) & 0xFF);
            m[i*4+1] = (a[1] & 0xFE00) | ((a[1] + lerp(0, dx(a, b), f)) & 0x1FF);
            if (a[0] & 0x100) {                              // turned and scaled: its matrix too
                int p = (a[1] >> 9 & 31) * 16 + 3, q = (b[1] >> 9 & 31) * 16 + 3;
                for (int k = 0; k < 16; k += 4) m[p + k] = lerp((s16)o[p + k], (s16)n[q + k], f);
            }
        }
    }
    D.matched = 1;
}

static void put(u16 (*from)[512])
{
    for (int e = 0; e < 2; e++) if (!THEIRS[e]) {
        volatile u32* to = (volatile u32*)(0x07000000 + e * 0x400);
        const u32* m = (const u32*)from[e];
        for (int i = 0; i < 256; i++) to[i] = m[i];
    }
}

void sprites_put(void) { put(MIDOAM); D.touched |= 0x100; }
void sprites_back(void) { if (D.touched & 0x100) put(OLDOAM); }  // the game may not send its sprites in this step

static int alive(const BgConfig* p)                          // the block of the heap is still in use
{
    return (u32)p >= 0x02000000 && (u32)p < 0x023C0000 && !((u32)p & 3) && R32((u32)p - 32) == 0x5544;
}

void layers_keep(void)
{
    if (D.bg && !alive(D.bg)) D.bg = 0;
    if (D.bg) for (int i = 0; i < 8; i++) OLDBG[i] = D.bg->bg[i];
    D.mine = D.touched = 0;
}

static int follows(int l, int axis, s32 d)                   // a real movement, not a layer put somewhere else
{
    u32 a = mag(d), w = mag(D.lastbg[l][axis]);
    return a && (a <= 24 || (a <= 96 && w && (d ^ D.lastbg[l][axis]) >= 0 && a <= w * 2 + 8));
}

void layers_put(s32 f)
{
    static void (*const send)(BgConfig*) = (void*)0x0201C3D1;    // writes the scroll of the layers in the mask
    BgConfig* p = D.bg;
    if (!p || !alive(p)) return;
    u32 want = p->scroll | D.mine, mask = 0;
    for (int i = 0; i < 8; i++) if (want >> i & 1) {
        const Bg *a = &OLDBG[i], *b = &p->bg[i];
        Bg* m = &TMPBG.bg[i];
        if (a->map != b->map || a->type != b->type) continue;
        *m = *b;
        s32 x = b->x - a->x, y = b->y - a->y, r = (s16)(b->rot - a->rot);
        m->x = follows(i, 0, x) ? a->x + lerp(0, x, f) : a->x;
        m->y = follows(i, 1, y) ? a->y + lerp(0, y, f) : a->y;
        m->rot = a->rot + ((r * f) >> 12);
        m->sx = a->sx + (s32)(((s64)(b->sx - a->sx) * f) >> 12);
        m->sy = a->sy + (s32)(((s64)(b->sy - a->sy) * f) >> 12);
        m->cx = a->cx + lerp(0, b->cx - a->cx, f);
        m->cy = a->cy + lerp(0, b->cy - a->cy, f);
        mask |= 1 << i;
    }
    if (!mask) return;
    TMPBG.scroll = mask;
    send(&TMPBG);
    D.touched |= mask;
}

void layers_end(void)                                        // in the VBlank that ends the step
{
    BgConfig* p = D.bg;
    if (!p || !alive(p)) { D.bg = 0; return; }
    u32 mask = D.mine | (D.touched & 0xFF);
    if (mask) {
        TMPBG = *p;
        TMPBG.scroll = mask;
        ((void (*)(BgConfig*))0x0201C3D1)(&TMPBG);
    }
    for (int i = 0; i < 8; i++) { D.lastbg[i][0] = p->bg[i].x - OLDBG[i].x; D.lastbg[i][1] = p->bg[i].y - OLDBG[i].y; }
    D.mine = 0;
}

void __aeabi_memcpy4(u32* to, const u32* from, u32 n) { for (n >>= 2; n--;) *to++ = *from++; }   // the compiler calls it for structs

// Battle, the buttons of the lower screen come in sliding: a VBlank task (0x0226BA89) places the layers and windows, and
// an interrupt per line (0x0226BB95) splits the screen, both from one block: +8, +A windows, +C, +E offsets, +10 the last
// one in use, +12 kind. In between, the block holds a middle value; for the end of the step it gets its own back.
static s16 SLOLD[4], SLNEW[4]; static u32 slideold, slide;
static u32 slide_now(void) { return R32(GSYSTEM + 8) == 0x0226BB95 && R32(0x0226BB94) == 0x1C04B570 ? R32(GSYSTEM + 0xC) : 0; }
void slide_keep(void)                                        // start of a step
{
    slideold = slide_now(); slide = 0;
    if (slideold) for (int i = 0; i < 4; i++) SLOLD[i] = ((s16*)slideold)[4 + i];
}
void slide_set(u32 k)                                        // before the VBlank of quarter k
{
    u32 p = slide_now();
    if (!p || p != slideold) { slide = 0; return; }
    s16* v = (s16*)p + 4;
    if (!slide) { slide = p; for (int i = 0; i < 4; i++) SLNEW[i] = v[i]; }
    for (int i = 0; i < 4; i++) { s32 d = SLNEW[i] - SLOLD[i]; if (i == 2) d = (s8)d;  /* the map repeats every 256 */ v[i] = k >= 4 ? SLNEW[i] : SLOLD[i] + (d * (s32)k >> 2); }
}
void slide_put(void) { if (slide && slide_now() == slide) ((void (*)(u32, u32))0x0226BA89)(0, slide); }

// Fades (master brightness of both screens). The value of a step is written at its beginning and the next one is not
// known, so in between it goes on as it came; it stops at the ends.
static u16 WAS[2], NOW[2]; static u32 faded, seen;
#define BRIGHT(e) R16(0x0400006C + (e) * 0x1000)
void fade_keep(void)
{
    for (int e = 0; e < 2; e++) { WAS[e] = seen ? NOW[e] : BRIGHT(e); NOW[e] = BRIGHT(e); }
    seen = 1; faded = 0;
}
void fade_forget(void) { seen = 0; }
void fade_put(u32 k)
{
    for (int e = 0; e < 2; e++) {
        s32 a = WAS[e] & 31, b = NOW[e] & 31; u32 kind = NOW[e] >> 14 ? NOW[e] & 0xC000 : 0;
        if (!kind || a == b || (a && (WAS[e] & 0xC000) != kind)) continue;
        if (!(faded >> e & 1) && BRIGHT(e) != NOW[e]) continue;      // the step's logic put another one
        s32 v = b + (b - a) * (s32)k / 4;                    // towards b: never past the next value
        BRIGHT(e) = kind | (v < 0 ? 0 : v > 16 ? 16 : v);
        faded |= 1 << e;
    }
}
void fade_end(void) { for (int e = 0; e < 2; e++) if (faded >> e & 1) BRIGHT(e) = NOW[e]; faded = 0; }

// Curtains between menus: an interrupt per line (0x0200F61D) opens or shuts each line of a screen from a table of 192
// bytes, +0xC0 of its block, which the game fills in the VBlank that begins the step. Here the lines that change do so
// in four parts, from the edge that is moving; the table is the game's own in the last refresh of the step.
static u8 *CURTAIN[2]; static u8 OLDLINE[2][192], NEWLINE[2][192];
void curtain_put(u32 f)                                      // f: 1 to 4 quarters
{
    for (int e = 0; e < 2; e++) {
        u8 *c = CURTAIN[e];
        if (!c || R32(GSYSTEM + 8) != 0x0200F61D || (u8*)(R32(R32(GSYSTEM + 0xC) + e * 4)) != c - 0xC0) continue;
        const u8 *o = OLDLINE[e], *n = NEWLINE[e];
        for (int a = 0; a < 192;) {
            u8 v = n[a];
            if (o[a] == v) { c[a++] = v; continue; }
            int b = a; while (b < 192 && o[b] != n[b] && n[b] == v) b++;
            int part = (b - a) * f >> 2, above = a && o[a - 1] == v, below = b < 192 && o[b] == v;
            if (!above && !below) { above = !a; below = !above; }
            int top = above && below ? part >> 1 : above ? part : 0, low = b - (part - top);
            for (int i = a; i < b; i++) c[i] = i - a < top || i >= low ? v : o[i];
            a = b;
        }
    }
}
void curtain_keep(void)
{
    int on = R32(GSYSTEM + 8) == 0x0200F61D;
    for (int e = 0; e < 2; e++) {
        u8* was = CURTAIN[e];
        u32 p = on ? R32(GSYSTEM + 0xC) : 0, q = p ? R32(p + e * 4) : 0;
        CURTAIN[e] = q && R32(p + 8 + e * 4) == 0x020107D9 ? (u8*)q + 0xC0 : 0;
        if (!CURTAIN[e]) continue;
        for (int i = 0; i < 192; i++) { OLDLINE[e][i] = NEWLINE[e][i]; NEWLINE[e][i] = CURTAIN[e][i]; }
        if (was != CURTAIN[e]) {                             // it begins: until now all lines were as most are
            int sum = 0;
            for (int i = 0; i < 192; i++) sum += NEWLINE[e][i];
            for (int i = 0; i < 192; i++) OLDLINE[e][i] = sum > 96;
        }
    }
    curtain_put(1);
}
