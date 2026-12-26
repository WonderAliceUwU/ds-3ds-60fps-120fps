// The picture in between. The game keeps its 60 steps a second; at 120 Hz a step lasts two refreshes:
//
//   VBlank B              VBlank A                     VBlank B
//   | buttons, step N     | the game sends step N      | this file sends the exact positions of N
//   | shows N-1           | shows N, half way there    | shows N (when the original shows it)
//
// All the game's logic, timers and scripts count steps, so they do not notice. Moving things are sprites (OAM),
// scrolls of the backgrounds, and a flat list of 3D pieces (texts, windows, clouds): each is paired with itself
// one step before.
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32;
typedef signed short s16; typedef signed int s32;
#define R32(a) (*(volatile u32 *)(a))
#define REFRESH R32(0x04FFFA80)
#define WAITING (*(volatile u8 *)0x020AEF85)     // the step is done and waits for a VBlank
#define SLOTS 128
#define START 4                                  // pixels in one step that something at rest may begin with
#define CAP 96

typedef struct { u16 h[26]; } El;                // piece of the 3D list
#define QN (*(volatile s16 *)0x020AFC80)
#define QP (*(El **)0x020AFCC0)
#define DRAW ((void (*)(void))0x0201E5B0)
#define SWAP ((void (*)(void))0x0201E71C)
#define BEGIN ((void (*)(void))0x0201E544)

struct { u32 hz, odd, mix, dirty3, nold, nchg, cur, spare; } D;      // hz and odd are read by hooks.s
static El old3[2][SLOTS];
static s16 vel3[2][SLOTS][8];
static u16 oam0[256][4];                         // the sprites of the last step, exact
static s16 oamv[2][256][2];
static u8 used[256], chg[256];
static u32 bgval[8], bgpend;
static s16 bgv[8][2];

static inline s32 iabs(s32 a) { return a < 0 ? -a : a; }
static inline s32 imax(s32 a, s32 b) { return a > b ? a : b; }

// Did it move, or is it somewhere else? Short steps are movement; a long one only if the last step was much the same.
static int moved(s32 dx, s32 dy, const s16 *v)
{
    s32 m = imax(iabs(dx), iabs(dy));
    if (m <= START) return 1;
    if (m > CAP) return 0;
    return 2 * imax(iabs(dx - v[0]), iabs(dy - v[1])) <= m;
}

static void copy(u32 *d, const u32 *s, u32 bytes)
{
    for (; bytes; bytes -= 4) *d++ = *s++;
}

// Every VBlank. Returns 1 when the game's own handler has to run.
int vblank(void)
{
    if (REFRESH != 2) { D.hz = D.odd = D.mix = D.dirty3 = 0; D.nchg = 0; bgpend = 0; return 1; }
    REFRESH = 2;
    if (!D.hz) { D.hz = 1; D.odd = D.mix = D.dirty3 = 0; D.nchg = 0; bgpend = 0; return 1; }
    D.odd ^= 1;
    if (D.odd) { D.mix = WAITING; return 1; }
    D.mix = 0;
    for (u32 i = 0; i < D.nchg; i++) R32(0x07000000 + chg[i] * 8) = *(u32 *)oam0[chg[i]];
    D.nchg = 0;
    for (u32 i = 0; bgpend; i++, bgpend >>= 1)
        if (bgpend & 1) R32(0x04000010 + (i & 3) * 4 + (i >> 2) * 0x1000) = bgval[i];
    // A step that took longer than half of its time goes on now, exact, as in the original.
    if (WAITING) ((void (*)(u32))0x02079940)(R32(R32(0x020AEFB0)));
    return 0;
}

// 0x0200B364: str r1, [r0], every scroll of a text background.
void scroll(u32 reg, u32 val)
{
    u32 i = (reg >> 2 & 3) | (reg >> 10 & 4);
    if ((reg & ~0x100C) == 0x04000010 && D.hz) {
        s32 dx = (s32)((val - bgval[i]) << 23) >> 23, dy = (s32)(((val >> 16) - (bgval[i] >> 16)) << 23) >> 23;
        // The map is redrawn each 24 pixels and the scroll goes back by 24: that is not movement.
        if (iabs(dx) >= 12 && iabs(dx) <= 24) dx += dx > 0 ? -24 : 24;
        if (iabs(dy) >= 12 && iabs(dy) <= 24) dy += dy > 0 ? -24 : 24;
        int ok = moved(dx, dy, bgv[i]);
        bgval[i] = val; bgv[i][0] = dx; bgv[i][1] = dy;
        if (ok && D.mix && (dx >> 1 || dy >> 1)) {
            R32(reg) = ((val - (dx >> 1)) & 0x1FF) | (((val >> 16) - (dy >> 1)) & 0x1FF) << 16;
            bgpend |= 1 << i;
            return;
        }
    }
    R32(reg) = val;
}

// 0x0200B66C: bl memcpy, a list of sprites to OAM.
void sprites(u16 (*dst)[4], const u16 (*src)[4], u32 bytes)
{
    u32 base = ((u32)dst & 0x7FF) >> 3, n = bytes >> 3;
    if (!D.hz) { copy((u32 *)dst, (const u32 *)src, bytes); return; }
    s16 (*vo)[2] = oamv[0], (*vn)[2] = oamv[1];
    s32 shift = 0;
    for (u32 i = 0; i < n; i++) used[i] = 0;
    for (u32 i = 0; i < n; i++) {
        u32 a0 = src[i][0], a1 = src[i][1], a2 = src[i][2];
        s32 best = -1, bd = 1 << 30, bx = 0, by = 0;
        vn[base + i][0] = vn[base + i][1] = 0;
        ((u32 *)dst[i])[1] = ((const u32 *)src[i])[1];
        if ((a0 & 0x300) == 0x200) { ((u32 *)dst[i])[0] = ((const u32 *)src[i])[0]; continue; }
        // The same sprite is nearly always at the same place of the list, or moved like the one before it.
        for (u32 k = 0; k < 2 * n; k++) {
            s32 j = (s32)i + shift + (k & 1 ? -(s32)(k + 1) / 2 : (s32)k / 2);
            if (j < 0 || j >= (s32)n || used[j]) continue;
            const u16 *o = oam0[base + j];
            if (o[2] != a2 || (o[0] ^ a0) & 0xFF00 || (o[1] ^ a1) & 0xFE00) continue;
            s32 dx = (s32)((a1 - o[1]) << 23) >> 23, dy = (s32)((a0 - o[0]) << 24) >> 24;
            s32 m = imax(iabs(dx), iabs(dy));
            if (m < bd) { bd = m; best = j; bx = dx; by = dy; }
            if (m <= START) break;
        }
        u32 w = a0 | a1 << 16;
        if (best >= 0) {
            used[best] = 1; shift = best - (s32)i;
            vn[base + i][0] = bx; vn[base + i][1] = by;
            if (D.mix && (bx | by) && moved(bx, by, vo[base + best])) {
                w = (a0 & 0xFF00) | ((a0 - ((by + 1) >> 1)) & 0xFF) | ((a1 & 0xFE00) | ((a1 - ((bx + 1) >> 1)) & 0x1FF)) << 16;
                if (w != (a0 | a1 << 16) && D.nchg < 256) chg[D.nchg++] = base + i;
            }
        }
        ((u32 *)dst[i])[0] = w;
    }
    copy((u32 *)oam0[base], (const u32 *)src, bytes);
    for (u32 i = 0; i < n; i++) { vo[base + i][0] = vn[base + i][0]; vo[base + i][1] = vn[base + i][1]; }
}

// Same piece one step before? w0 = first halfword of its positions, np = how many points
static int same(const El *a, const El *b)
{
    if ((a->h[0] ^ b->h[0]) & 3) return 0;
    switch (a->h[0] & 3) {
    case 0: return a->h[4] == b->h[4] && a->h[5] == b->h[5];
    case 1: return 1;
    default:
        for (u32 k = 2; k < 11; k++) if (a->h[k] != b->h[k]) return 0;
        return 1;
    }
}

// 0x0201DE00: bl 0x0201E5B0, draw the list.
void draw(void)
{
    s32 n = QN; El *q = QP;
    D.dirty3 = 0;
    if (!D.hz) { D.nold = 0; DRAW(); return; }
    El *o = old3[D.cur & 1], *c = old3[(D.cur ^ 1) & 1];
    s16 (*vo)[8] = vel3[D.cur & 1], (*vc)[8] = vel3[(D.cur ^ 1) & 1];
    u32 dirty = 0; s32 shift = 0;
    if (n > SLOTS) n = SLOTS;
    for (s32 i = 0; i < n; i++) {
        copy((u32 *)&c[i], (u32 *)&q[i], sizeof(El));
        for (u32 k = 0; k < 8; k++) vc[i][k] = 0;
        for (s32 t = 0; t < 9; t++) {
            s32 j = i + shift + (t & 1 ? -(t + 1) / 2 : t / 2);
            if (j < 0 || j >= (s32)D.nold || !same(&c[i], &o[j])) continue;
            shift = j - i;
            u32 ty = c[i].h[0] & 3, w = ty == 0 || ty == 1 ? 2 : 11, np = ty == 1 || ty == 2 ? 8 : 2, ok = 1, any = 0;
            for (u32 k = 0; k < np; k += 2) {
                s32 dx = (s16)(c[i].h[w + k] - o[j].h[w + k]), dy = (s16)(c[i].h[w + k + 1] - o[j].h[w + k + 1]);
                if (!moved(dx, dy, &vo[j][k])) ok = 0;
                vc[i][k] = dx; vc[i][k + 1] = dy; any |= dx | dy;
            }
            if (ok && any && !D.odd)
                for (u32 k = 0; k < np; k++) {
                    s32 d = (vc[i][k] + 1) >> 1;
                    q[i].h[w + k] -= d; dirty |= d;
                }
            break;
        }
    }
    D.cur ^= 1; D.nold = n;
    DRAW();
    D.dirty3 = dirty != 0;
}

// After a step was sent: the exact 3D list, to be shown at the next VBlank.
void after(void)
{
    if (!D.dirty3 || !D.odd || QN) { D.dirty3 = 0; return; }
    D.dirty3 = 0;
    copy((u32 *)QP, (u32 *)old3[D.cur & 1], D.nold * sizeof(El));
    QN = D.nold;
    DRAW(); SWAP(); BEGIN();
}
