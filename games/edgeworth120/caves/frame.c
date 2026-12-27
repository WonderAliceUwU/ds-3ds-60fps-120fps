// The picture in between. The game keeps its 60 steps a second; at 120 Hz a step lasts two refreshes:
//
//   VBlank B                    VBlank A                       VBlank B
//   | buttons, step N, drawn    | the game sends step N        | this file sends the exact step N
//   | shows N-1                 | shows N, half way there      | shows N (when the original shows it)
//
// All the game's logic, texts, scripts and waits count steps, so they do not notice. What moves is paired OBJECT by object,
// not piece by piece: the game asks for each one with one call (its place and who it is), so a walking figure whose drawing
// changes in this step still goes half way in one piece. It lives in the 28 KB of ITCM that the game never uses
// (notes/build_codes.py), so no load of the game can meet it.
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32;
typedef signed char s8; typedef signed short s16; typedef signed int s32;
#define R16(a) (*(volatile u16 *)(a))
#define R32(a) (*(volatile u32 *)(a))
#define FN(a, ...) ((void (*)(__VA_ARGS__))(a))
#define REFRESH R32(0x04FFFA80)
#define VCOUNT R16(0x04000006)
#define BUSY R32(0x0211F534)            // 0: the VBlank interrupt may do the loads that wait
#define SENDS FN(0x02019410, void)      // after the VBlank: sprites, palettes, and the tasks that write scrolls
#define WAIT FN(0x0203E658, u32, u32)   // until the next VBlank interrupt
#define RENDER FN(0x0202223C, void)     // the 3D list (figures, portraits, windows)
#define MODELS FN(0x020230E4, void)
#define RESET FN(0x020224CC, void)      // empties the 3D list
#define BUILD FN(0x02020220, u32 *)     // list of sprites -> copy of OAM
#define BACK FN(0x0202C6EC, void)       // the task of the picture behind: writes the scroll of layer 3
#define SHAKE FN(0x02035C3C, void)      // the task of a screen shake: two random numbers for this step's place
#define STEPS 0x0211F8D8                // the 16 tasks of a step, 24 bytes each, in the order they run: 0 alive, 20 function
#define SHAKEN ((volatile u32 *)0x0222470C)     // what it writes: x, y, -, -, steps left
#define SEED R32(0x0211F51C)
#define HAS ((int (*)(void *))0x02019C5C)       // is this task alive?
#define COUNT3 R32(0x0211F550)
#define SPR3 0x0212F330                 // 768 pieces of 68 bytes: +8 x, +10 y, +12 w, +14 h
#define START 15                        // pixels in one step that something at rest may begin with
#define CAP 96
#define MAX 128
#define AWAY 288                        // x of a sprite that the game has put away
#define SAME 0xC000C000                 // shape and size of a sprite

typedef struct { u32 key; s16 x, y; s8 vx, vy; u16 first, used, was; } Call;    // used: 1, paired with one of the next step; 2, it moves. was: its place in the last step's list, from 1
typedef struct { Call c[2][MAX]; u8 n[2]; u8 cur, moved; } Log;
typedef struct { u32 reg, val; } Pend;
typedef struct { u32 at, tile; } Piece;       // the first two words of a sprite
struct {
    u32 cnt, real, c0;                  // VBlanks since the start, as the game would count them, at the start of this step
    u8 hz, mid, mid3, again, npend, odd, page[2];
    Pend pend[16], late[8];             // exact values that wait: for the VBlank of after(); for the next one, whichever it is
    u32 scr[8]; s8 scrv[8][2];
    u32 bld[2], win[2];
    Piece spr[2][2][MAX];               // the sprites of each screen, exact, in this step and in the last one
    Log log[3];                         // 3D, sprites of the upper and the lower screen
} D;

static s32 iabs(s32 a) { return a < 0 ? -a : a; }
static s32 far(s32 a, s32 b) { a = iabs(a); b = iabs(b); return a > b ? a : b; }
// What is taken from a place to be half way: the same rounding for everything, or things shake against each other.
static s32 half(s32 d) { return (d + 1) >> 1; }

// Did it move, or is it somewhere else? Short steps are movement; a long one only if the last step was much the same.
static int moved(s32 dx, s32 dy, s32 vx, s32 vy)
{
    s32 m = far(dx, dy);
    return m <= START || (m <= CAP && 2 * far(dx - vx, dy - vy) <= m);
}

static void store(u32 reg, u32 val)                 // reg + 1: 16 bits
{
    if (reg & 1) R16(reg - 1) = val; else R32(reg) = val;
}

// The VBlank interrupt, first of all.
void vblank(void)
{
    for (Pend *p = D.late; p < D.late + 8; p++)
        if (p->reg) { store(p->reg, p->val); p->reg = 0; }
    D.cnt++;
    D.odd ^= 1;
    if (!D.hz) D.real = R32(0x027FFC3C);
    else if (D.odd) D.real++;
}

// An object is asked for: from hooks.s.
void ask(u32 which, u32 key, const s32 *xy, u32 first)
{
    Log *l = &D.log[which];
    u32 n = l->n[l->cur];
    if (!D.hz || n >= MAX - 1 || first >= 768) return;
    Call *c = &l->c[l->cur][n];
    c->key = key; c->x = xy[0]; c->y = xy[1]; c->first = first; c->vx = c->vy = c->used = c->was = 0;
    l->n[l->cur] = n + 1;
}

// Pair the calls of this step with those of the last one, and turn the page.
static void match(Log *l, u32 end)
{
    Call *c = l->c[l->cur], *o = l->c[l->cur ^ 1];
    s32 n = l->n[l->cur], m = l->n[l->cur ^ 1], shift = 0;
    l->moved = 0;
    for (s32 i = 0; i < n; i++, c++) {
        s32 bd = CAP + 1; Call *b = 0;
        for (s32 k = 0; k < 24; k++) {
            s32 j = i + shift + (k & 1 ? -(k + 1) / 2 : k / 2);
            if (j < 0 || j >= m || (o[j].used & 1) || o[j].key != c->key) continue;
            s32 d = far(c->x - o[j].x, c->y - o[j].y);
            if (d < bd) { bd = d; b = &o[j]; }
            if (!d) break;
        }
        if (!b) continue;
        b->used |= 1; shift = b - o - i; c->was = b - o + 1;
        s32 dx = c->x - b->x, dy = c->y - b->y;
        c->vx = dx; c->vy = dy;
        c->used = moved(dx, dy, b->vx, b->vy) && bd ? 2 : 0;
        l->moved |= c->used;
    }
    c->first = end > 768 ? 768 : end;   // where the last one ends
    l->cur ^= 1; l->n[l->cur] = 0;
}

// sign -1: everything that moved goes half way back. 1: to its exact place again.
static void shift3(s32 sign)
{
    Log *l = &D.log[0];
    Call *c = l->c[l->cur ^ 1];
    for (u32 i = l->n[l->cur ^ 1]; i; i--, c++)
        if (c->used & 2)
            for (u32 k = c->first; k < c[1].first; k++) {
                s16 *s = (s16 *)(SPR3 + k * 68);
                s[4] += sign * half(c->vx); s[5] += sign * half(c->vy);
            }
}

// bl 0x0202223C: the 3D list goes to the hardware. With time to spare, half way; its exact picture follows in after().
void render(void)
{
    s32 line = VCOUNT;
    match(&D.log[0], COUNT3);
    D.mid = D.hz && D.cnt == D.c0 && (line < 130 || line > 191);
    D.mid3 = D.mid && D.log[0].moved;
    for (u32 a = 0x021203E4; a != 0x021203E4 + 4 * 516; a += 516)
        if (R32(a) == 1 && R32(a + 4) == 1) D.mid3 = 0;     // 3D models: drawing them twice would animate them twice
    if (D.mid3) shift3(-1);
    RENDER();
    if (D.mid3) shift3(1);
}
void models(void) { if (!D.again) MODELS(); }
void reset(void) { if (!D.mid3 || D.again) RESET(); }

// The sprites of a screen, half way. An object goes in one piece, unless its drawing is the same as in the last step but for the
// places of its pieces (labels and pages that slide): then each piece has its own way. The exact ones are kept.
static void half2(u32 *list, u32 s)
{
    Log *l = &D.log[s + 1];
    Call *c = l->c[l->cur ^ 1], *o = l->c[l->cur];
    Piece *now = D.spr[s][D.page[s] ^= 1], *old = D.spr[s][D.page[s] ^ 1];
    for (u32 i = l->n[l->cur ^ 1]; i; i--, c++)
        for (u32 k = c->first; k < c[1].first && k < MAX; k++) {
            u32 *a = &list[267 + k * 4], at = a[0], x = at >> 16 & 511;
            s32 dx = c->vx, dy = c->vy, go = c->used & 2;
            now[k].at = at; now[k].tile = a[1];
            if (!D.mid || x == AWAY) continue;
            if (c->was) {
                Call *b = &o[c->was - 1];
                u32 j = b->first + k - c->first;
                if (j < b[1].first && j < MAX && !((old[j].tile ^ a[1]) & 0xFFFF) && !((old[j].at ^ at) & SAME) && (old[j].at >> 16 & 511) != AWAY) {
                    s32 px = (s32)((x - (old[j].at >> 16)) << 23) >> 23, py = (s8)(at - old[j].at);
                    if (moved(px, py, dx, dy)) { dx = px; dy = py; go = 1; }        // or they changed places: with the object
                }
            }
            if (go) a[0] = (at & 0xFE00FF00) | ((x - half(dx)) & 511) << 16 | ((at - half(dy)) & 255);
        }
    BUILD(list);
}
static void exact2(u32 *list, u32 s)
{
    Piece *now = D.spr[s][D.page[s]];
    for (u32 k = 0; k < list[258] && k < MAX; k++) list[267 + k * 4] = now[k].at;
    BUILD(list);
}
// bl 0x02020220
void sprites(u32 *list)
{
    u32 s = list != (u32 *)0x02122800;
    match(&D.log[s + 1], list[258]);
    if (D.hz) half2(list, s); else BUILD(list);
}

// Registers written by the game's tasks right after the VBlank: in the picture half way they get now; the exact value waits.
// Others are written when the next step has begun (pages of the lower screen): their next value cannot be known half way, so
// they take their own two halves, now and in the next refresh.
static void put(u32 reg, u32 val, u32 now)
{
    Pend *p, *q = 0;
    if (D.hz && !D.mid) {
        for (p = D.late; p < D.late + 8; p++)
            if (p->reg == reg) p->reg = 0;
            else if (!p->reg) q = p;
    } else if (D.mid && D.npend < 16) q = &D.pend[D.npend];
    if (q && now != val) {
        q->val = val; q->reg = reg; D.npend += D.mid;
        val = now;
    }
    store(reg, val);
}
void scroll(u32 reg, u32 val)
{
    u32 i = (reg >> 2 & 3) | (reg >> 10 & 4), now = val;
    s32 dx = (s32)((val - D.scr[i]) << 23) >> 23, dy = (s32)(((val >> 16) - (D.scr[i] >> 16)) << 23) >> 23;
    if (moved(dx, dy, D.scrv[i][0], D.scrv[i][1])) now = ((val - (dx >> 1)) & 511) | ((val >> 16) - (dy >> 1) & 511) << 16;
    if (i == 3 && !D.mid && HAS((void *)0x0202C6EC)) now = val;     // the picture behind: back() has shown its half already
    if (val != D.scr[i] || D.mid) { D.scr[i] = val; D.scrv[i][0] = dx; D.scrv[i][1] = dy; }
    put(reg, val, now);
}
// 0x04000050: how much of each of the two layers that are mixed.
void blend(u32 reg, u32 val)
{
    u32 i = reg >> 12 & 1, o = D.bld[i];
    D.bld[i] = val;
    // One down and the other up: in a cross fade the two add 16, and 15 is a flash.
    u32 a = ((o >> 16 & 31) + (val >> 16 & 31)) >> 1, b = ((o >> 24 & 31) + (val >> 24 & 31) + 1) >> 1;
    put(reg, val, (o ^ val) & 0xFFFF ? val : b << 24 | a << 16 | (val & 0xFFFF));
}
// The edges of a window go with a layer. at: 0, 0x04000040; 1, 0x04001044. Two bytes.
void window(u32 i, u32 val)
{
    s32 d = (s8)(val - D.win[i]);
    D.win[i] = val;
    put(i ? 0x04001045 : 0x04000041, val, iabs(d) <= START ? (val & 0xFF00) | ((val - half(d)) & 255) : val);
}

// The picture behind moves with the other layers, but the game writes it as the next step begins: too late for the picture half
// way. Its place is known already but for a screen shake, whose random numbers are taken right before it, also in the next step:
// they are taken here with the same seed and the counter that the next step will find, and all is put back.
static void back(void)
{
    u32 seed = SEED, x = SHAKEN[0], y = SHAKEN[1], left = SHAKEN[4];
    u32 i = 0, me = 0;
    for (; i < 16 && (!(R32(STEPS + i * 24) & 255) || (me = R32(STEPS + i * 24 + 20)) != 0x0202C6EC); i++)
        if ((R32(STEPS + i * 24) & 255) && me == 0x02035C3C) break;
    int shake = (s32)left >= 0 && i < 16 && me == 0x02035C3C;       // only if its turn comes before that of the picture behind
    if (shake) { D.real++; SHAKE(); D.real--; }
    BACK();
    if (shake) { SEED = seed; SHAKEN[0] = x; SHAKEN[1] = y; SHAKEN[4] = left; }
}

// bl 0x02019410, right after the VBlank that ends the step.
void after(void)
{
    SENDS();
    if (REFRESH != 2) { D.hz = D.mid = D.odd = 0; REFRESH = 2; return; }
    REFRESH = 2;
    if (!D.hz) {
        D.hz = 1; D.odd = 0;
        for (u32 i = 0; i < 3; i++) D.log[i].n[0] = D.log[i].n[1] = D.log[i].cur = 0;
    }
    BUSY = 1;
    if (D.mid) {
        if (HAS((void *)0x0202C6EC)) back();
        if (D.mid3) {
            D.again = 1; RENDER(); D.again = D.mid3 = 0;
            R32(0x04000540) = 1;
        }
        exact2((u32 *)0x02122800, 0);
        exact2((u32 *)0x0212382C, 1);
    }
    if (D.cnt - D.c0 < 2) WAIT(1, 1);
    if (D.mid) {
        FN(0x0203CACC, u32, u32, u32)(0x02122800, 0, 1024);
        FN(0x0203CB20, u32, u32, u32)(0x0212382C, 0, 1024);
        while (D.npend) {
            Pend *p = &D.pend[--D.npend];
            store(p->reg, p->val);
        }
        D.mid = 0;
    }
    D.c0 = D.cnt;
}
