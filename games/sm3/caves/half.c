// Spider-Man 3 at 120: a half-way picture between two steps while the game's limiter is off (logos, title, menus,
// pause, map, shop, credits, story scenes). Those run 60 steps a second in the original and still do: each step
// is shown for two pictures of the 120 Hz display, first half way from the last step and then as it is.
// All that moves there is made of sprites; the layers stand still and fades have one brightness level per step.
//
// half_sync replaces the wait of the VBlank sync (0x02048A7C). The game has already filled its two sprite lists;
// it copies them to the hardware after the sync. The half picture is made from the sprites of the LAST step, whose
// tiles are the ones in VRAM, moved half of the way to where the same thing is now.
// The same thing = the same key (halfhooks.s): the object and its part, or the letter's place in its text.
typedef unsigned int u32; typedef int s32; typedef unsigned short u16; typedef short s16; typedef unsigned char u8;
#define LIST(e)  ((u32*)(0x0212D904 + (e) * 0x40C))     // the game's sprite list: hardware address, count, matrices, 128 sprites
#define VBLANKS  (*(volatile u32*)0x02134C68)
#define ENABLE   (*(volatile u8*)0x02134C74)            // limiter on
#define SPEED    (*(volatile u32*)0x04FFFA80)           // WideMelon 120: 2 = 120 Hz
#define wait_vblank ((void (*)(void))0x020092E4)
#define copy     ((void (*)(void*, const void*, u32))0x01FFC6EC)     // whole blocks of 0x40 bytes, words

typedef struct { u16 a0, a1, a2, m; } Obj;
typedef struct {
    u32 start;                 // VBlanks when this step began
    u32 have;                  // the sprites of the last step are kept
    u32 count[2];              // how many
    u32 halves, steps, moved;  // for the tests
} Data;
extern Data H;
extern u32 KEYS[0x102];        // of the lists being filled: 129 places for each
extern u32 PLACES[0x102];      // where the whole drawing of each is: x, y << 16
extern u32 OLDKEY[2][128], OLDPLACE[2][128];
extern Obj OLD[2][128], HALF[2][128];

static inline s32 abs_(s32 a) { return a < 0 ? -a : a; }
#define DX(n, o) ((s32)(((n)->a1 - (o)->a1) << 23) >> 23)
#define DY(n, o) ((s32)(((n)->a0 - (o)->a0) << 24) >> 24)

// Matrix `to` of the new list, half way, into matrix `at` of the half picture. Only turns and zooms that go on.
static void matrix(Obj* half, const Obj* old, u32 at, const Obj* now, u32 to)
{
    s32 i, v[4];
    for (i = 0; i < 4; i++) {
        s32 a = (s16)old[at * 4 + i].m, b = (s16)now[to * 4 + i].m;
        if (abs_(a - b) > 0x80) return;
        v[i] = a + ((b - a) >> 1);
    }
    for (i = 0; i < 4; i++) half[at * 4 + i].m = v[i];
}

// A big drawing is a grid of parts and only those on the screen are in the list. When it moves fast, a part that enters
// has no tiles yet and the half picture would show a hole there. With more than 8 pixels of it this screen has no half
// picture in this step: all that moves together stays together.
static u32 hole(u32 e, u32 who, s32 mx, s32 my)
{
    const Obj* now = (const Obj*)(LIST(e) + 3);
    u32 i, j;
    if (abs_(mx) <= 16 && abs_(my) <= 16) return 0;
    for (j = 0; j < LIST(e)[1]; j++) {
        u32 k = KEYS[e * 129 + j];
        s32 x, y;
        if ((k ^ who) & 0x00FFFFFF) continue;
        for (i = 0; i < H.count[e] && OLDKEY[e][i] != k; i++) ;
        if (i < H.count[e]) continue;
        x = ((s32)((now[j].a1 - (mx >> 1)) << 23) >> 23) & 0x1FF, y = (now[j].a0 - (my >> 1)) & 0xFF;
        if ((x < 256 || x > 512 - 64) && (y < 192 || y > 256 - 64)) return 1;
    }
    return 0;
}

static u32 make(u32 e)
{
    const Obj *old = OLD[e], *now = (const Obj*)(LIST(e) + 3);
    const u32 *key = KEYS + e * 129, *place = PLACES + e * 129, n = LIST(e)[1], last = H.count[e];
    Obj* half = HALF[e];
    u32 i, j, any = 0, lastkey = 0, matched = 0;
    s32 mx = 0, my = 0;
    for (i = 0; i < last; i++) {
        const Obj *o = old + i, *best = 0;
        u32 k = OLDKEY[e][i], near = 0x7FFFFFFF, letter = k & 0x00800000, turned = o->a0 & 0x100;
        s32 bx = 0, by = 0;
        for (j = 0; j < n; j++) {
            const Obj* p = now + j;
            s32 x, y;
            u32 d;
            if ((key[j] ^ k) & 0x00FFFFFF) continue;
            if (letter || (turned && key[j] == k)) {
                if (key[j] != k || ((o->a0 ^ p->a0) & 0xC300) || ((o->a1 ^ p->a1) & 0xC000)) continue;
                x = DX(p, o), y = DY(p, o);
            }
            else x = (s16)(place[j] - OLDPLACE[e][i]), y = (s32)(place[j] - (OLDPLACE[e][i] & 0xFFFF0000)) >> 16;
            d = abs_(x) + 4 * abs_(y) + (turned && key[j] != k ? 0x4000 : 0);
            if (d < near) near = d, best = p, bx = x, by = y;
        }
        if (best) {
            mx = bx, my = by;
            if (!letter && (!matched || (k ^ lastkey) & 0x00FFFFFF) && hole(e, k, mx, my)) {
                copy(half, old, sizeof OLD[e]);
                return 0;
            }
            matched = 1;
            if (turned && best->a0 & 0x100) matrix(half, old, o->a1 >> 9 & 31, now, best->a1 >> 9 & 31);
        }
        // a part or a letter that left the screen goes with its neighbour
        else if (!matched || (letter ? ((k - lastkey + 32) & 0x00FFFFFF) > 64 : (k ^ lastkey) & 0x00FFFFFF)) { lastkey = k, matched = 0; continue; }
        lastkey = k;
        if (!(mx | my)) continue;
        if (!turned) {              // 8 bits of y: what leaves below must not come in above
            s32 y = o->a0 & 0xFF;
            y = (y >= 192 ? y - 256 : y) + (my >> 1);
            if (y >= 192 || y <= -64) { half[i].a0 = 0x200; continue; }
        }
        half[i].a0 = (o->a0 & 0xFF00) | ((o->a0 + (my >> 1)) & 0xFF);
        half[i].a1 = (o->a1 & 0xFE00) | ((o->a1 + (mx >> 1)) & 0x1FF);
        any++;
    }
    return any;
}

void half_sync(void)
{
    u32 e, gone, moved = 0, on = !ENABLE && SPEED == 2;
    if (!on) { H.have = 0; wait_vblank(); H.start = VBLANKS; return; }
    if (H.have) {
        copy(HALF, OLD, sizeof OLD);
        for (e = 0; e < 2; e++) moved += make(e);
    }
    for (e = 0; e < 2; e++) {
        u32 i, n = LIST(e)[1];
        copy(OLD[e], LIST(e) + 3, sizeof OLD[e]);
        for (i = 0; i < n; i++) OLDKEY[e][i] = KEYS[e * 129 + i], OLDPLACE[e][i] = PLACES[e * 129 + i];
        H.count[e] = n;
    }
    H.have = 1;
    H.steps++;
    // The original takes a step per 60 Hz VBlank, or 2, 3... when it is late: an even number of these.
    gone = VBLANKS - H.start;
    if (!(gone & 1)) {
        wait_vblank();
        if (moved) { copy((void*)0x07000000, HALF, sizeof HALF); H.halves++; H.moved += moved; }
    }
    wait_vblank();
    H.start = VBLANKS;
}
