// The map while an event, a dialogue or a menu of the field runs: its logic stays at 30 steps a second and the game's own
// drawing of the map (0x021D15F4) is run again for each picture in between. What it draws from and the rest of the step
// changes was measured (reads of the drawing against what differs later): the camera, the characters (flat drawings in lists)
// and the field effects (shadows, emotes, grass). Those are kept as they were and put back while drawing again.
// Everything that moves goes through one function (Easy3D, 0x0201CA74): there each thing is put on its way from its last place.
#include "menu.h"
#define LISTS  R32(FIELDLISTS)                               // 4 lists of flat drawings, 0xE0 each
#define NNODE  64
#define NEFFECT 40
#define NSLOT 128                                            // places of the effects' list
#define NPLACE 72

typedef struct { u32 at, w[9], o[3]; } Node;                 // position, size, visible, animation: words 0-5, 9, 45, 46; o: the last three a step ago
typedef struct { u32 at, flags, draw, task, w[FXWORDS]; } Effect; // an effect: position and its own data (from +0x24)
typedef struct { u32 obj; s32 p[3]; } Place;
typedef struct { u32 step, cam, n; s32 c[9]; Place at[NPLACE]; } Seen;     // what a step drew: camera's place, target, up
static Node NODE[NNODE]; static Effect EFFECT[NEFFECT]; static Seen SEEN[2];
static u32 LIVE[NNODE][9], LIVEFX[NEFFECT][FXWORDS];
static u32 now;                                              // of SEEN: this step's
Field F;
static const u8 WORDS[9] = { 0, 1, 2, 3, 4, 5, 9, 45, 46 };
static void (*const body)(u32) = (void*)F_FIELDDRAW;
static void (*const camera)(void) = (void*)F_CAMERA3D;
extern void model_body(u32 obj, const s32* pos, const s32* turn, const s32* size);

static inline u32 effects(u32 fs) { u32 a = R32(fs + FIELDFX); return a ? R32(a + 0x1C) : 0; }   // +0 how many, +0xC the first, FXSIZE bytes each

static void keep(u32 fs)
{
    static u32 last[NNODE][4]; static u32 step;              // of the last step: which, visible, animation
    u32 n = 0, l = LISTS, had = step == T.step - 1 ? F.nodes : 0;
    step = T.step;
    for (u32 i = 0; i < had; i++) { last[i][0] = NODE[i].at; for (int j = 0; j < 3; j++) last[i][1 + j] = NODE[i].w[6 + j]; }
    for (int i = 0; l && i < 4; i++, l += 0xE0) {
        if (R8(l + 1) != 1) continue;
        for (u32 a = R32(l + 200); a && a != l + 0xC && n < NNODE; a = R32(a + 0xBC)) {
            Node* k = &NODE[n++]; const u32* w = (const u32*)a;
            k->at = a;
            for (int j = 0; j < 9; j++) k->w[j] = w[WORDS[j]];
            u32 q = n - 1;                                   // nearly always the same place
            if (q >= had || last[q][0] != a) for (q = 0; q < had && last[q][0] != a; q++);
            for (int j = 0; j < 3; j++) k->o[j] = q < had ? last[q][1 + j] : k->w[6 + j];
        }
    }
    F.nodes = n; n = 0;
    u32 m = effects(fs), a = m ? R32(m + 0xC) : 0;
    for (u32 i = m ? R32(m) : 0; i && n < NEFFECT; i--, a += FXSIZE) {
        if ((R32(a) & 3) != 3) continue;
        Effect* k = &EFFECT[n++]; const u32* w = (const u32*)a;
        k->at = a; k->flags = w[0]; k->task = w[4]; k->draw = w[FXDRAW / 4];
        for (int j = 0; j < FXWORDS; j++) k->w[j] = w[9 + j];
    }
    F.effects = n;
}

// The kept things to their places (back = 0), or what was there again (back = 1). One that is gone is left alone, and one
// that is new is not shown.
static void exchange(u32 fs, int back)
{
    static u32 list[4], hidden[NNODE]; static u8 hiddenfx[NSLOT];
    u32 l = LISTS, h = 0;
    if (back) {
        for (u32 i = 0; i < F.nodes; i++) if (LIVE[i][8] != ~0u) { u32* w = (u32*)NODE[i].at; for (int j = 0; j < 9; j++) w[WORDS[j]] = LIVE[i][j]; }
        for (u32 i = 0; i < F.hidden; i++) R8(hidden[i] + 0x24) = 1;
        for (int i = 0; i < 4; i++) R32(l + i * 0xE0) = list[i];
    } else {
        for (u32 i = 0; i < F.nodes; i++) LIVE[i][8] = ~0u;
        for (u32 q = 0, i = 0; i < 4; i++, l += 0xE0) {
            list[i] = R32(l);
            if (R8(l + 1) != 1) continue;
            for (u32 a = R32(l + 200), left = 2 * NNODE; a && a != l + 0xC && left; a = R32(a + 0xBC), left--) {
                u32* w = (u32*)a; u32 k = q;
                while (k < F.nodes && NODE[k].at != a) k++;
                if (k == F.nodes) for (k = 0; k < q && NODE[k].at != a; k++);
                if (k == F.nodes || NODE[k].at != a) {
                    if (R8(a + 0x24) == 1 && h < NNODE) { hidden[h++] = a; R8(a + 0x24) = 0; }
                    continue;
                }
                q = k + 1;
                for (int j = 0; j < 9; j++) { LIVE[k][j] = w[WORDS[j]]; w[WORDS[j]] = NODE[k].w[j]; }
            }
        }
        F.hidden = h;
    }
    u32 m = effects(fs), a = m ? R32(m + 0xC) : 0, q = 0;
    for (u32 i = 0, c = m ? R32(m) : 0; i < c && i < NSLOT; i++, a += FXSIZE) {
        u32* w = (u32*)a;
        while (q < F.effects && EFFECT[q].at < a) q++;
        Effect* k = q < F.effects && EFFECT[q].at == a ? &EFFECT[q] : 0;
        if (back) {
            if (hiddenfx[i] == 1) w[0] |= 2;
            if (hiddenfx[i] == 2) for (int j = 0; j < FXWORDS; j++) w[9 + j] = LIVEFX[q][j];
            continue;
        }
        hiddenfx[i] = 0;
        if ((w[0] & 3) != 3) continue;
        if (!k || k->draw != w[FXDRAW / 4] || k->task != w[4]) { hiddenfx[i] = 1; w[0] &= ~2; continue; }
        hiddenfx[i] = 2;
        for (int j = 0; j < FXWORDS; j++) { LIVEFX[q][j] = w[9 + j]; w[9 + j] = k->w[j]; }
    }
}

static void remember(u32 cam) { Seen* s = &SEEN[now]; s->cam = cam; for (int i = 0; i < 9; i++) s->c[i] = ((s32*)(cam + 0x14))[i]; }

static void drawings(int old)                                // a character's drawing changes with the step's own picture, not on the way
{
    for (u32 i = 0; i < F.nodes; i++) if (F.on == 1 || LIVE[i][8] != ~0u) { u32 *w = (u32*)NODE[i].at, *v = old ? NODE[i].o : NODE[i].w + 6; for (int j = 0; j < 3; j++) w[WORDS[6 + j]] = v[j]; }
}

static void draw(u32 fs, s32 f)                              // with the camera f of the way from its last place
{
    Seen *n = &SEEN[now], *o = &SEEN[now ^ 1];
    s32 *c = (s32*)(n->cam + 0x14), was[9]; u32 follows = R32(n->cam + 0x54), turn = 0;
    for (int i = 0; i < 9; i++) { was[i] = c[i]; if (i < 6 && far_apart(n->c[i] - o->c[i], 0x28000)) turn = 1; }
    R32(n->cam + 0x54) = 0;
    if (turn) f = ONE;                                       // a cut
    F.f = f;
    for (int i = 0; i < 9; i++) c[i] = f == ONE ? n->c[i] : lerp(o->c[i], n->c[i], f);
    if (f != ONE) drawings(1);
    body(fs);
    if (f != ONE) drawings(0);
    for (int i = 0; i < 9; i++) c[i] = was[i];
    R32(n->cam + 0x54) = follows;
}

void field_draw(u32 fs)                                      // the drawing of the map in a step, instead of it
{
    now ^= 1;
    Seen* s = &SEEN[now];
    s->n = 0; F.fs = fs; F.on = 1;
    int odd = R32(fs + 0x20) == 1;                           // a place with a camera and parts of its own (overlay 9): as always
    if (!D.mode || !D.logic || odd) {                        // free overworld, or 60 Hz: only notes where things are
        F.f = ONE;
        body(fs);
        remember(R32(fs + 0x24)); s->step = T.step;
        if (odd) { T.active = 2; s->step = 0; }
        F.on = 0;
        return;
    }
    keep(fs);
    camera();                                                // follows the player: once in a step
    remember(R32(fs + 0x24)); s->step = T.step;
    T.active = 0;
    if (SEEN[now ^ 1].step != T.step - 1 || SEEN[now ^ 1].cam != s->cam || F.nodes == NNODE || F.effects == NEFFECT) T.active = 2;
    draw(fs, scene_ours() ? (s32)T.drawn * (ONE / 4) : ONE);
    F.on = 0;
}

int field_again(s32 f)                                       // a picture in between, or the step's own: f = ONE
{
    if (!R32(F.fs + FIELDRUNS) || !LISTS || R32(F.fs + 0x24) != SEEN[now].cam) return 0;
    F.on = 2;
    exchange(F.fs, 0);
    draw(F.fs, f);
    exchange(F.fs, 1);
    F.on = 0;
    return 1;
}

void field_model(u32 obj, const s32* pos, const s32* turn, const s32* size)
{
    Seen *n = &SEEN[now], *o = &SEEN[now ^ 1]; s32 v[3], best = 0xC000;
    if (F.on == 1 && n->n < NPLACE) { Place* p = &n->at[n->n++]; p->obj = obj; for (int j = 0; j < 3; j++) p->p[j] = pos[j]; }
    if (F.f != ONE) {
        const Place* from = 0;
        for (u32 i = 0; i < o->n; i++) if (o->at[i].obj == obj) {      // one drawing may be shown in several places: the nearest
            s32 d = 0;
            for (int j = 0; j < 3; j++) { s32 q = pos[j] - o->at[i].p[j]; d += q < 0 ? -q : q; if (d < 0 || d > 0x100000) d = 0x100000; }
            if (d < best) { best = d; from = &o->at[i]; }
        }
        if (from && best) { for (int j = 0; j < 3; j++) v[j] = lerp(from->p[j], pos[j], F.f); pos = v; }
    }
    model_body(obj, pos, turn, size);
}

// The whirl of an odd place (overlay 9), an effect of the free overworld called every step by effect in throttle120.s: d[0] angle
// (degrees, fx32), d[1] its speed, which goes up or down by a fixed amount. A quarter of the turn each step, and the speed changes in one
// step of four. In other overlays that address is another function, which is called as it is.
void whirl(void* e, s32* d)
{
    void (*const turn)(void*, s32*) = (void*)0x0224B2CD;
    if (R32(0x0224B2CC) != 0xB084B538 || !R8(0x023DF0F0)) { turn(e, d); return; }
    s32 angle = d[0], speed = d[1], all = 360 * ONE;
    turn(e, d);
    s32 t = d[0] - angle;
    if (t > all / 2) t -= all; else if (t < -all / 2) t += all;
    angle += t >> 2;
    d[0] = angle < 0 ? angle + all : angle;
    if (R8(0x023DF0F3) & 3) d[1] = speed;
}
