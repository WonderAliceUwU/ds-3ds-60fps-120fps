// Spider-Man: Web of Shadows (USA) at 120: title, menus, pause, comic scenes and the lower screen in play.
// F = 4 only. Entry stubs: screenhooks.s. How it works, step by step: games/wos120/GAME.md, "Menus and texts".
//
// Two clocks:
// - The game's step counter G stalls in title, menus, pause and comics ("menu" here). Their logic stays at the
//   original 30 steps a second, 4 pictures each at 120 Hz: 1/4, 2/4, 3/4 of the way from the last step, then the step.
// - In play the main loop runs 120 times a second. The lower screen (map, texts, buttons) and the fades counted loops
//   and went 4 times too fast: they now do one step in 4 loops, and the loops in between show the same quarters.
//
// What is shown on the way: brightness (fades), scrolling layers, the glowing palettes, and the layers of the comics,
// which the 3D engine draws. No sprite moves in small steps on these screens: cursors jump.
typedef unsigned int u32; typedef int s32; typedef unsigned short u16; typedef short s16; typedef unsigned char u8;
#define R32(a)   (*(volatile u32*)(a))
#define R16(a)   (*(volatile u16*)(a))
#define G        R32(0x0237069C)            // copy of the game's step counter (gcopy.s)
#define PREVG    R32(0x02370690)            // minigame.s writes it to keep the full rate
#define SPEED    R32(0x04FFFA80)            // WideMelon 120: 2 = 120 Hz
#define VBLANKS  R32(0x0213FE24)            // VBlanks of this loop, counted by the VBlank handler
#define TOUCH    ((volatile u16*)0x02145A88)  // x, y, touched, error, and the previous sample
#define KEYS     ((volatile u16*)0x02145A48)  // +4 the keys held, +6 just pressed
#define LAYER(i) ((s32*)(0x0213FFB8 + (i) * 0x38))  // 2 engines x 4: +8 x, +0xC y (20.12), +0x14, +0x18 zoom, +0x1C turn
#define PALETTES 0x0213E1C8                 // per engine, 0x38 bytes: +8 copy of the palette, +0xC where it goes
#define RENDERER (*(u32**)0x021458E4)
#define FRAME3D  R32(0x0213FE48)

#define set_bright ((void (*)(u32, s32))0x020FADEC)
#define get_bright ((s32 (*)(u32))0x020FAE14)
#define load_pal   ((void (*)(const u16*, u32, u32, u32))0x02003694)
#define lower_step ((void (*)(void*))0x020D41D8)
#define draw_plane ((void (*)(void*))0x0201BFF4)
#define tile_addr  ((u32 (*)(void*, u32, u32))0x0201B3F8)
#define upload     ((void (*)(u32, u32, void*, u32, const u32*, u32, u32))0x020147F4)

#define NPAL 4
#define NPLANE 6
#define NHELD 24
#define JUMP (48 << 12)                     // a layer that moves more in a step is a new screen, not a movement

typedef struct { s32 key; u32 step, count, shown; u16 old[64], cur[64]; } Glow;
typedef struct { u8* map; u32 step; s32 old[2], cur[2]; } Plane;
typedef struct { u8* cache; u32 dest; void* data; u32 size; } Held;
typedef struct {
    u32 magic;
    u32 stall, menu;           // loops with G still (up to 4); 1 from the third on
    u32 step, phase;           // steps shown on the way; in play, loops since the last one
    u32 share3d;               // quarters of the picture the 3D engine is being given
    u32 drawn, moving;         // comics: planes drawn, and moving, in this step
    s32 fx, fy;                // comics: part of a pixel of the plane being drawn
    Plane* plane;
    u32 nheld;
    s32 br_old[2], br[2];      // brightness of each screen: last step, this one (the game's own value)
    s32 lay_old[8][2], lay[8][2];
    Glow glow[NPAL];
    Plane planes[NPLANE];
    Held held[NHELD];
    u32 tiles[NPLANE][16][8];  // address | column of the last tiles drawn
} Data;
Data D;

static inline s32 abs_(s32 a) { return a < 0 ? -a : a; }
static inline s32 way(s32 old, s32 cur, s32 q) { return cur - (((cur - old) * (4 - q)) >> 2); }
static inline u32 in_vblank(void) { u32 l = R16(0x04000006); return l >= 192 && l < 260; }

static void start(void)
{
    u32 i, *p = (u32*)&D;
    if (D.magic == 0x57303031) return;
    for (i = 0; i < sizeof D / 4; i++) p[i] = 0;
    D.magic = 0x57303031;
    D.share3d = 4;
    D.step = 8;
    for (i = 0; i < 2; i++) D.br[i] = D.br_old[i] = get_bright(0x0400006C + (i << 12));
}

// ---- fades. The game reads its own value, the register holds the one on the way.
s32 bright_get(u32 screen) { start(); return D.br[screen & 1]; }

void bright_set(s32 v, u32 screen)
{
    start();
    screen &= 1;
    D.br[screen] = D.br_old[screen] = v;
    set_bright(0x0400006C + (screen << 12), v);
}

void bright_step(s32 target, s32 by, u32 screen)
{
    s32 v;
    start();
    screen &= 1;
    if (!D.menu && D.phase) return;
    v = D.br[screen];
    D.br_old[screen] = v;
    if (v > target) v = v - by < target ? target : v - by;
    else if (v < target) v = v + by > target ? target : v + by;
    if ((v == 16 || v == -16) && v != D.br[screen]) bright_set(v, screen);   // what follows may load behind it
    else D.br[screen] = v;
}

// ---- palettes that glow: the game gives the next colours in every step
void glow(const u16* pal, u32 first, u32 count, u32 engine)
{
    s32 key = (engine << 16 | first) + 1;
    volatile u32* dest = (volatile u32*)(PALETTES + (engine & 1) * 0x38 + 0xC);
    Glow *g = 0, *oldest = D.glow;
    u32 i, keep;
    start();
    if (count > 64 || first + count > 256) { load_pal(pal, first, count, engine); return; }
    for (i = 0; i < NPAL; i++) {
        if (D.glow[i].key == key) g = D.glow + i;
        if (D.glow[i].step < oldest->step) oldest = D.glow + i;
    }
    if (!g || D.step - g->step > 1 || g->count != count) {
        if (!g) g = oldest;
        g->key = key, g->count = count, g->shown = 4;
        for (i = 0; i < count; i++) g->cur[i] = pal[i];
        g->step = D.step;
        load_pal(pal, first, count, engine);
        return;
    }
    if (g->step != D.step) for (i = 0; i < count; i++) g->old[i] = g->cur[i];
    for (i = 0; i < count; i++) g->cur[i] = pal[i];
    g->step = D.step;
    g->shown = 0;
    keep = *dest;               // only into the game's copy: show() writes the palette itself
    *dest = 0;
    load_pal(pal, first, count, engine);
    *dest = keep;
}

static u32 mix(u32 a, u32 b, s32 q)
{
    u32 i, c = 0;
    for (i = 0; i < 15; i += 5) {
        s32 x = a >> i & 31, y = b >> i & 31;
        c |= (u32)(x + (((y - x) * q + 2) >> 2)) << i;
    }
    return c | (b & 0x8000);
}

// The picture that starts now is q quarters of the way.
static void show(s32 q)
{
    u32 i, j, k, ok = in_vblank();
    for (i = 0; i < 2; i++) {
        if (D.br_old[i] == D.br[i] || (!ok && q < 4)) continue;
        set_bright(0x0400006C + (i << 12), way(D.br_old[i], D.br[i], q));
        if (q == 4) D.br_old[i] = D.br[i];
    }
    for (i = 0; i < NPAL; i++) {
        Glow* g = D.glow + i;
        volatile u16* hw = (volatile u16*)(0x05000000 + ((g->key - 1) >> 16) * 0x400 + ((g->key - 1) & 0xFFFF) * 2);
        if (!g->key || g->shown == 4 || !ok) continue;
        k = D.step != g->step ? 4 : q;
        for (j = 0; j < g->count; j++) hw[j] = k == 4 ? g->cur[j] : mix(g->old[j], g->cur[j], k);
        g->shown = k;
    }
    if (!D.menu) return;
    for (i = 0; i < 8; i++) {
        volatile u16* hw = (volatile u16*)(0x04000010 + (i >> 2) * 0x1000 + (i & 3) * 4);
        s32 dx = D.lay[i][0] - D.lay_old[i][0], dy = D.lay[i][1] - D.lay_old[i][1];
        if (!(dx | dy) || (!ok && q < 4)) continue;
        hw[0] = way(D.lay_old[i][0], D.lay[i][0], q) >> 12;
        hw[1] = way(D.lay_old[i][1], D.lay[i][1], q) >> 12;
    }
}

static void read_layers(u32 on)
{
    u32 i, k;
    for (i = 0; i < 8; i++) {
        s32 *l = LAYER(i), far = 0, near = 1;
        for (k = 0; k < 2; k++) {
            s32 d = l[2 + k] - D.lay[i][k];
            D.lay_old[i][k] = D.lay[i][k];
            D.lay[i][k] = l[2 + k];
            if (abs_(d) > JUMP) far = 1;
            if (abs_(d) > 0x1000) near = 0;     // under a pixel there is nothing in between
        }
        if (!on || far || near || l[5] != 0x1000 || l[6] != 0x1000 || (l[7] & 0xFFFF))
            D.lay_old[i][0] = D.lay[i][0], D.lay_old[i][1] = D.lay[i][1];
    }
}

// ---- comics: planes of 32 x 32 tiles drawn by the 3D engine at whole pixels, with the tiles loaded as they come in
static void release(u8* cache)      // the tiles kept back, of one plane or of all (0)
{
    static const u32 none[3] = {0, 0, 0};
    u32 i, n = 0, all = D.nheld;
    for (i = 0; i < all; i++) {
        Held h = D.held[i];
        if (cache && h.cache != cache) { D.held[n++] = h; continue; }
        upload(0, h.dest, h.data, h.size, none, 0, 0);
    }
    D.nheld = n;
}

// A new column takes the memory of the one that leaves: it waits until that one is out of the picture.
void tile_upload(u8* cache, u32 dest, void* data, u32 size, const u32* call)
{
    start();
    if (D.menu && D.nheld < NHELD) {
        Held* h = D.held + D.nheld++;
        h->cache = cache, h->dest = dest, h->data = data, h->size = size;
        return;
    }
    upload(0, dest, data, size, call, 0, 0);
}

u32 tile_find(u8* map, u32 col, u32 row)
{
    u32 a = tile_addr(map, col, row);
    Plane* p = D.plane;
    if (p) {
        u32* t = &D.tiles[p - D.planes][col & 15][row & 7];
        if (a) *t = a | (col & 0x3FF);
        else if ((*t & 0x3FF) == (col & 0x3FF)) a = *t & ~0x3FF;
    }
    return a;
}

void plane_draw(u8* self)
{
    u8* map = *(u8**)(self + 8);
    s32* pos = (s32*)(map + 0x34);
    Plane *p = 0, *oldest = D.planes;
    s32 q[2], k;
    u32 i;
    start();
    if (!D.menu || !*(u8*)(map + 4)) { draw_plane(self); return; }
    for (i = 0; i < NPLANE; i++) {
        if (D.planes[i].map == map) p = D.planes + i;
        if (D.planes[i].step < oldest->step) oldest = D.planes + i;
    }
    if (!p) { p = oldest; p->map = map; p->step = 0; for (i = 0; i < 128; i++) D.tiles[p - D.planes][0][i] = 0; }
    if (p->step != D.step) {        // the game draws its new step
        u32 go = D.step - p->step == 1;
        for (k = 0; k < 2; k++) {
            p->old[k] = p->cur[k], p->cur[k] = pos[k];
            if (abs_(p->cur[k] - p->old[k]) > 24) go = 0;
        }
        if (!go) p->old[0] = p->cur[0], p->old[1] = p->cur[1];
        p->step = D.step;
    }
    D.drawn = 1;
    if (p->old[0] != p->cur[0] || p->old[1] != p->cur[1]) D.moving = 1;
    for (k = 0; k < 2; k++) q[k] = p->cur[k] * 4 - (p->cur[k] - p->old[k]) * (s32)(4 - D.share3d);
    if ((q[0] >> 7) == (p->cur[0] >> 5) && (q[1] >> 7) == (p->cur[1] >> 5)) release(*(u8**)(map + 0x6C));
    D.plane = p;
    D.fx = (q[0] & 3) << 10, D.fy = (q[1] & 3) << 10;
    pos[0] = q[0] >> 2, pos[1] = q[1] >> 2;
    draw_plane(self);
    pos[0] = p->cur[0], pos[1] = p->cur[1];
    D.plane = 0, D.fx = D.fy = 0;
}

static void redraw(u32 q)
{
    u32* r = RENDERER;
    D.share3d = q;
    if (!D.moving || !r) return;
    ((void (*)(u32))0x02014928)(FRAME3D);
    ((void (*)(u32))0x0201E014)(r[0]);
    ((void (*)(u32))0x020D16E0)(r[2]);
    ((void (*)(u32))0x020D1910)(r[2]);
    ((void (*)(u32))0x020D1824)(r[2]);
    ((void (*)(u32))0x020D196C)(r[2]);
    ((void (*)(u32))0x02014948)(FRAME3D);
}

// ---- the lower screen in play: one step in 4 loops, or at once when the stylus or a key says something new
void lower(void* self)
{
    volatile u16* t = TOUCH;
    start();
    if (!D.menu && D.phase) {
        if (t[2] == t[6] && !(KEYS[3] & 0x000C)) return;
        D.phase = 0;
        D.step++;
    }
    lower_step(self);
}

// ---- the wait at the end of the main loop (0x020067BC, first look, and 0x020067CC, after each other VBlank).
// Returns 2 when the loop may go on, 0 to wait for one more VBlank.
u32 frame(u32 first)
{
    u32 n = VBLANKS, half, q;
    start();
    if (first) {
        u32 g = G;
        u32 still = g == PREVG;
        PREVG = g;
        D.stall = still ? (D.stall < 4 ? D.stall + 1 : 4) : 0;
        still = D.stall >= 3;
        SPEED = 2;
        if (still) read_layers(still == D.menu);
        if (still != D.menu) D.menu = still, D.phase = 0, D.step += 2;
    }
    if (!D.menu) {
        if (!n) return 0;
        show(D.phase + 1);
        D.phase = (D.phase + 1) & 3;
        if (!D.phase) D.step++;
        D.share3d = 4;
        if (D.nheld) release(0);
        return 2;
    }
    half = SPEED != 2;              // another emulator, or the display at 60 Hz: two pictures a step
    q = n << half;
    if (q > 4) q = 4;
    if (q) show(q);
    if (q < 4) {
        if (q + (1 << half) > D.share3d) redraw(q + (1 << half));
        return 0;
    }
    if (D.nheld) release(0);
    D.step++;
    D.drawn = D.moving = 0;
    D.share3d = 1 << half;
    VBLANKS = 2;                    // the game keeps how many went by
    return 2;
}
