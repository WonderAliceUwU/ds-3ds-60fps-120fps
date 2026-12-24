// 3D of the battles (and other scenes made of the same two things): the Pokemon and trainers, which are flat drawings
// of the 3D side, and particles. The game draws a step once and shows it at its end. Here each step is kept, and the
// pictures in between draw the last one again on its way to this one; the picture of the end is drawn from what was
// kept, so it is the game's own. Any other scene draws as always: only its swap is put next to the 2D side.
#include "menu.h"
#define GXSTAT   R32(0x04000600)
#define SWAP     R32(0x04000540)
#define PENDING  ((volatile u32*)SWAPASKED)                 // a swap asked for by the game: pending, two arguments
#define SYSTEMS  ((u32**)PARTSYSTEMS)                         // 16 particle systems, each: +0 library's manager
#define MGR 0x4C
#define EMIT 0x9C
#define PART 0x44
#define ROOM 0x6000
#define NPART 340

typedef struct { u32 step, n, used; u32 sys[16], mgr[16]; } Kept;       // blocks of memory: address, size | system << 16, contents
typedef struct { u32 addr; s16* at; s32 v[8]; } Moving;                 // a particle on its way: where in the blocks, position from, movement
typedef struct { u32 step; u32* of; u32 w[0x340 / 4]; } Sprites;

typedef struct {
    u32 step;                // steps of the game
    u32 siteok, sitestep;    // the last swap came from a scene drawn here, and when
    u32 drawn;               // quarter of the step last drawn
    u32 active;              // this step is drawn here
    u32 swap;                // arguments of the game's swap
    u32 closed;              // the game's own draw of this step is over
    u32 delayed;             // the game's swap waits for its moment
    u32 parts, spr;          // what the step drew
    u32 nmove, full;
    u32 fresh;               // this step's place among the two kept was taken
    u32 kind;                // of the scene, 0: not one of these
    u32 models, lastmodels;  // how many it drew; the last step that did
    u32 count[4];            // for the tests: drawn here, busy, late, as always
} State;
State T;
static Kept KEPT[2]; static u32 cur;                         // cur: this step's, the other: the last one
static Sprites SPR[2], TMP;
static Moving MOVE[NPART] __attribute__((section(".far")));
static u32 ROOMS[2][ROOM / 4] __attribute__((section(".far")));

extern void sprites_body(u32* m);                            // the game's drawing of the sprites, without its first line
static void (*const reset)(void) = (void*)F_G3RESET;        // G3X_Reset
static void (*const camera2d)(void) = (void*)F_CAMERA2D;     // the flat camera of the sprites

// ---- particles ----
static void keep(Kept* k, u32* room, u32 sys, u32 addr, u32 size)
{
    if (k->used + size / 4 + 2 > ROOM / 4) { T.full = 1; return; }
    u32* p = room + k->used;
    p[0] = addr; p[1] = size | sys << 16;
    for (u32 i = 0; i < size / 4; i++) p[2 + i] = ((u32*)addr)[i];
    k->used += size / 4 + 2;
}

static void keep_particles(void)
{
    Kept* k = &KEPT[cur]; u32* room = ROOMS[cur];
    k->used = 0; k->step = T.step; T.full = 0;
    for (int s = 0; s < 16; s++) {
        u32* sys = SYSTEMS[s];
        k->sys[s] = (u32)sys; k->mgr[s] = 0;
        if (!sys) continue;
        u32 m = k->mgr[s] = sys[0];
        keep(k, room, s, m, MGR);
        for (u32 e = R32(m + 4); e; e = R32(e)) {
            keep(k, room, s, e, EMIT);
            for (int l = 0; l < 2; l++)
                for (u32 p = R32(e + (l ? 0x14 : 8)); p; p = R32(p)) keep(k, room, s, p, PART);
        }
    }
    if (T.full) k->step = 0;
}

static int there(const Kept* k, int s) { return k->mgr[s] && (u32)SYSTEMS[s] == k->sys[s] && R32(k->sys[s]) == k->mgr[s]; }

static void exchange(const Kept* k, u32* room)               // the kept step to its place, and what was there to the room
{
    for (u32 i = 0; i < k->used;) {
        u32 *p = room + i, n = (p[1] & 0xFFFF) / 4, *a = (u32*)p[0];
        if (there(k, p[1] >> 16)) for (u32 j = 0; j < n; j++) { u32 t = a[j]; a[j] = p[2 + j]; p[2 + j] = t; }
        i += n + 2;
    }
}

// Called while memory holds this step, right after keeping it: how far each particle of the last one came. One that is
// gone goes on as it was; a new one is seen from the end of the step.
static void match_particles(void)
{
    const Kept* k = &KEPT[cur ^ 1]; u32* room = ROOMS[cur ^ 1];
    T.nmove = 0;
    for (u32 i = 0; i < k->used;) {
        u32 *p = room + i, n = p[1] & 0xFFFF;
        if (n == PART && T.nmove < NPART && there(k, p[1] >> 16)) {
            Moving* m = &MOVE[T.nmove++];
            const s32* o = (const s32*)(p + 2); const s32* c = (const s32*)p[0];
            const u16 *oh = (const u16*)o, *ch = (const u16*)c;
            int same = ch[0x24 / 2] == oh[0x24 / 2] && ch[0x26 / 2] >= oh[0x26 / 2] && ch[0x26 / 2] <= oh[0x26 / 2] + 4 && ch[0x26 / 2] <= ch[0x24 / 2];
            m->at = (s16*)(p + 2);
            for (int a = 0; a < 3; a++) {
                m->v[a] = o[2 + a];
                m->v[3 + a] = same ? c[2 + a] + c[14 + a] - o[2 + a] - o[14 + a] : o[5 + a];
            }
            m->v[6] = oh[0x20 / 2] << 16 | (u16)(same ? ch[0x20 / 2] - oh[0x20 / 2] : oh[0x22 / 2]);
            m->v[7] = oh[0x34 / 2] << 16 | (u16)(same ? ch[0x34 / 2] - oh[0x34 / 2] : 0);
        }
        i += n / 4 + 2;
    }
}

static void move_particles(s32 f)
{
    for (u32 i = 0; i < T.nmove; i++) {
        const Moving* m = &MOVE[i];
        s32* p = (s32*)m->at;
        for (int a = 0; a < 3; a++) p[2 + a] = m->v[a] + (s32)(((s64)m->v[3 + a] * f) >> 12);
        m->at[0x20 / 2] = (m->v[6] >> 16) + (((s16)m->v[6] * f) >> 12);
        m->at[0x34 / 2] = (m->v[7] >> 16) + (((s16)m->v[7] * f) >> 12);
    }
}

static int draw_particles(const Kept* k, u32* room)
{
    int n = 0;
    exchange(k, room);
    for (int s = 0; s < 16; s++) if (there(k, s)) { ((void (*)(u32))F_PARTICLES)(k->sys[s]); n++; }
    exchange(k, room);
    return n;
}

// ---- Pokemon and trainers ----
static void sprites_step(u32* m)                             // what the game's drawing changes besides drawing
{
    ((void (*)(u32*))F_SPRPAL)(m);                         // new drawings and palettes to send, fades of the palette
    ((void (*)(u32*))F_SPRFADE)(m);
    for (int i = 0; i < 4; i++) {
        u32* s = m + i * 0x2B;
        if (!(s[0] & 1) || (s[0x15] & 0x801)) continue;
        if (s[0x1A]) ((void (*)(u32*, u32*))s[0x1A])(s, s + 9);
        ((void (*)(u32*))F_SPRANIM)(s);                     // its animation
        s16* h = (s16*)s; u32 sh = *(u16*)&s[0x1B];
        if ((sh & 3) && (sh & 0x60) && !(s[0x15] & 2) && !(m[0xCD] & 1)) {
            if (sh & 4) h[0x70 / 2] = h[0x74 / 2] + h[0x24 / 2] + h[0x2C / 2];
            if (sh & 8) h[0x72 / 2] = h[0x76 / 2] + h[0x26 / 2] + h[0x2E / 2];
        }
    }
}

static void quiet(u32* m)                                    // a copy to draw: nothing to send, no animation, no callback
{
    for (int i = 0; i < 4; i++) { u32* s = m + i * 0x2B; s[0] &= ~0x180; s[0x15] &= ~0x1000; s[0x1A] = 0; ((u8*)s)[0x58] = 0; }
}

static s32 far_apart(s32 d, s32 lim) { return d > lim || d < -lim; }

static void draw_sprites(s32 f)                              // f = ONE: this step's
{
    static const u8 LIN[] = { 0x24, 0x26, 0x34, 0x36, 0x2C, 0x2E, 0x40, 0x42, 0x70, 0x72, 0x38, 0x3A, 0x3C };
    const u32* from = f == ONE ? SPR[cur].w : SPR[cur ^ 1].w;
    for (u32 i = 0; i < 0x340 / 4; i++) TMP.w[i] = from[i];
    if (f != ONE) for (int i = 0; i < 4; i++) {
        s16 *t = (s16*)(TMP.w + i * 0x2B); const s16 *n = (const s16*)(SPR[cur].w + i * 0x2B);
        const u32 *tw = (const u32*)t, *nw = (const u32*)n;
        if (!(tw[0] & 1) || !(nw[0] & 1) || tw[1] != nw[1] || tw[2] != nw[2]) continue;
        if (far_apart(n[0x24 / 2] - t[0x24 / 2], 64) || far_apart(n[0x26 / 2] - t[0x26 / 2], 64)) continue;
        for (u32 q = 0; q < sizeof LIN; q++) { int a = LIN[q] / 2; t[a] += (s16)((((s16)(n[a] - t[a])) * f + 0x800) >> 12); }
        u32 a = tw[0x15] >> 2 & 31, b = nw[0x15] >> 2 & 31;
        ((u32*)t)[0x15] = (tw[0x15] & ~0x7C) | (u32)lerp(a, b, f) << 2;
    }
    quiet(TMP.w);
    sprites_body(TMP.w);
}

// ---- models (the logos of the opening, the title) ----
typedef struct { u32 obj, clocks; s32 v[15], at[4]; } Model;     // position, turn, size; its animations (+clocks: four of them) and their place
static Model MODEL[2][4]; static u32 NMODEL[2];
extern void model_body(u32 obj, const s32* pos, const s32* turn, const s32* size);
static void (*const camera3d)(void) = (void*)F_CAMERA3D;
static s32* anim(const Model* m, int j) { return j < (m->clocks == 0x60 ? 2 : 4) ? (s32*)R32(m->obj + m->clocks + j * 4) : 0; }

// Textures that slide (water): this library only knows whole frames, so the animation's own function (+0xC of its object)
// is asked for both steps and the result is put in between. Called by it instead of that function, only while drawing.
typedef void (*Slide)(u32* out, s32* anim, u32 material);
static struct { Slide was; s32 a, b, f; } WATER;
static void water(u32* out, s32* anim, u32 material)
{
    u32 other[16]; s32 now = *anim;
    for (int i = 0; i < 16; i++) other[i] = out[i];
    *anim = WATER.a; WATER.was(out, anim, material);
    *anim = WATER.b; WATER.was(other, anim, material);
    *anim = now;
    if (out[0] == other[0]) for (int i = 6; i < 11; i++) {   // size, (turn: left), place
        s32 d = (s32)(other[i] - out[i]);
        if (i != 8 && d < 0x20000 && d > -0x20000) out[i] = (s32)out[i] + (s32)(((s64)d * WATER.f) >> 12);
    }
}

// The library shows whole frames of the bones' animation (JAC0) unless its data ask for what is between two of them: bits
// 0-1 of the word +8. Asked for only while drawing.
static void draw_model(u32 i, s32 f)
{
    const Model *n = &MODEL[cur][i], *o = &MODEL[cur ^ 1][i];
    s32 v[15], *clock[4] = { 0, 0, 0, 0 }, was[4]; u8 *ask = 0, flag = 0; s32* slides = 0;
    for (int j = 0; j < 15; j++) v[j] = f == ONE ? n->v[j] : lerp(o->v[j], n->v[j], f);
    if (n->clocks) for (int j = 0; j < 4; j++) {
        s32* c = clock[j] = anim(n, j);
        if (!c) continue;
        s32 a = o->at[j], b = n->at[j]; u32 kind = R32(c[2]);
        was[j] = *c;
        if (f != ONE && kind == 0x4341004A) { ask = (u8*)c[2] + 8; flag = *ask; *ask = flag | 3; }
        if (f != ONE && kind == 0x5441004D && !slides) {
            slides = c; WATER.was = (Slide)c[3]; WATER.a = a; WATER.b = b; WATER.f = f; c[3] = (s32)water;
        }
        if (b < a) b += R16(c[2] + 4) << 12;                 // it began again
        *c = f == ONE || b - a > ONE ? n->at[j] : a + (((b - a) * f) >> 12);
    }
    model_body(n->obj, v, v + 3, v + 12);
    for (int j = 0; j < 4; j++) if (clock[j]) *clock[j] = was[j];
    if (ask) *ask = flag;
    if (slides) slides[3] = (s32)WATER.was;
}

// ---- the pictures ----
static void fresh(void)                                      // the first thing kept in a step
{
    if (T.fresh) return;
    T.fresh = 1; cur ^= 1;
    KEPT[cur].step = SPR[cur].step = NMODEL[cur] = 0;
}

static u32 quarter(void)                                     // which part of the step the next VBlank shows
{
    s32 k = D.tick + 1 - D.start;
    return k < 1 ? 1 : k > 4 ? 4 : k;
}

static int particles_at(u32 k)
{
    if (k >= 4) return draw_particles(&KEPT[cur], ROOMS[cur]);
    move_particles(k * (ONE / 4));
    return draw_particles(&KEPT[cur ^ 1], ROOMS[cur ^ 1]);
}

void scene_begin(void) { T.step++; T.active = T.closed = T.parts = T.spr = T.fresh = T.models = 0; T.drawn = 0; }

static int ours(void)                                        // may this step be drawn here
{
    if (T.active) return T.active == 1;
    T.active = 2;
    if (D.mode && D.logic && T.siteok && T.sitestep == T.step - 1) { T.active = 1; T.drawn = quarter(); }
    return T.active == 1;
}

int scene_particles(void)                                    // ParticleSystem_DrawAll 0x0201543C, instead of it
{
    int n = 0;
    if (D.mode && T.siteok && !T.parts) {
        fresh();
        T.parts = 1;
        keep_particles();
        if (KEPT[cur ^ 1].step == T.step - 1 && !T.full) match_particles();
        else if (KEPT[cur ^ 1].step == T.step - 1 || T.full) T.active = 2;
        else { KEPT[cur ^ 1].used = 0; T.nmove = 0; for (int i = 0; i < 16; i++) KEPT[cur ^ 1].mgr[i] = 0; }   // the first ones: none before
    }
    if (T.parts && ours()) {
        particles_at(T.drawn);
        for (int s = 0; s < 16; s++) n += SYSTEMS[s] != 0;
        return n;
    }
    for (int s = 0; s < 16; s++) if (SYSTEMS[s]) { ((void (*)(u32*))F_PARTICLES)(SYSTEMS[s]); n++; }
    return n;
}

void scene_sprites(u32* m)                                   // PokemonSpriteManager_DrawSprites 0x02008120, instead of it
{
    if (!D.mode || !T.siteok || T.spr) { ((void (*)(u32*))F_SPRPAL)(m); sprites_body(m); T.active = 2; return; }
    fresh();
    T.spr = 1;
    sprites_step(m);
    Sprites *n = &SPR[cur], *o = &SPR[cur ^ 1];
    for (u32 i = 0; i < 0x340 / 4; i++) n->w[i] = m[i];
    n->step = T.step; n->of = m;
    if (o->step != T.step - 1 || o->of != m) T.active = 2;
    if (ours()) draw_sprites(T.drawn * (ONE / 4));
    else draw_sprites(ONE);
}

// Who asks for the swap in the scenes drawn here, and the order of their parts
enum { BATTLE = 1, SHOW, LOGO, TITLE };
static const struct { u32 lr, kind; } SITES[] = {
    { 0x0223984F, BATTLE },                                  // particles, sprites
    { 0x0208DEF5, SHOW },                                    // a Pokemon's summary: sprites
    { 0x021E9BED, LOGO },                                    // opening: a model, its animation moves all of it
    { 0x021EA8C7, LOGO },                                    // opening: particles
    { 0x021E6531, TITLE },                                   // title: two models
};

void scene_swap(u32 a, u32 b, u32 lr)                        // asks for the swap 0x02026E50, instead of it
{
    u32 ok = 0;
    for (u32 i = 0; i < sizeof SITES / sizeof SITES[0]; i++) if (lr == SITES[i].lr) ok = SITES[i].kind;
    int same = ok == T.kind;
    T.kind = T.siteok = ok; T.sitestep = T.step;
    if (T.models) T.lastmodels = T.step;
    if (ok && same && T.active == 1) { T.swap = a | b << 1; SWAP = T.swap; T.closed = 1; T.count[0]++; return; }
    T.count[3]++;
    PENDING[1] = a; PENDING[2] = b; PENDING[0] = 1;
}

void scene_picture(void)                                     // in the waits: the next picture, if it is not there yet
{
    u32 k = quarter();
    if (!T.closed || T.active != 1 || k <= T.drawn) return;
    if (GXSTAT & 0x08000000) { T.count[1]++; return; }       // the last one still waits for its VBlank
    T.drawn = k;
    reset();
    if (T.models) { camera3d(); for (u32 i = 0; i < T.models; i++) draw_model(i, k * (ONE / 4)); if (T.parts) reset(); }
    if (T.kind == SHOW) camera2d();
    if (T.kind == SHOW && T.spr) draw_sprites(k * (ONE / 4));
    if (T.parts && particles_at(k) && T.kind == BATTLE) { reset(); camera2d(); }
    if (T.kind == BATTLE && T.spr) draw_sprites(k * (ONE / 4));
    SWAP = T.swap;
}

void scene_late_swap(void)                                   // main loop, was bl 0x02026E60: the game's own swap
{
    if (D.mode) T.delayed = 1; else ((void (*)(void))F_SWAP)();
}

void scene_swap_now(void)                                    // the last refresh of the step: with the sprites and layers
{
    if (T.delayed && (s32)(D.tick - D.start) >= 3) { T.delayed = 0; ((void (*)(void))F_SWAP)(); }
}

void scene_model(u32 obj, const s32* pos, const s32* turn, const s32* size, u32 lr)   // Easy3D: draw a model, 0x0201F554
{
    if (!D.mode || !D.logic || !T.siteok || T.models >= 4) { model_body(obj, pos, turn, size); return; }
    fresh();
    u32 i = T.models++;
    Model *n = &MODEL[cur][i], *o = &MODEL[cur ^ 1][i];
    NMODEL[cur] = T.models;
    n->obj = obj; n->clocks = lr == 0x021E6029 ? 0x6C : lr == 0x021E9BE5 ? 0x60 : 0;
    for (int j = 0; j < 3; j++) { n->v[j] = pos[j]; n->v[12 + j] = size[j]; }
    for (int j = 0; j < 9; j++) n->v[3 + j] = turn[j];
    for (int j = 0; n->clocks && j < 4; j++) { s32* c = anim(n, j); n->at[j] = c ? *c : 0; }
    if (NMODEL[cur ^ 1] <= i || o->obj != obj || T.lastmodels != T.step - 1) T.active = T.active == 1 ? 1 : 2;
    int in = T.active != 2 && ours();
    if (in && (NMODEL[cur ^ 1] <= i || o->obj != obj)) *o = *n;
    draw_model(i, in ? (s32)T.drawn * (ONE / 4) : ONE);
}
