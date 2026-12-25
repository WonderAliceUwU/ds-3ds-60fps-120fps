// Spider-Man: Web of Shadows (USA): four things the game does once per step that do not survive shorter steps.
// Compiled for F = 2 and F = 4 (build_codes.py). Stubs: motionhooks.s. Worked out in games/wos/GAME.md, "Shorter steps".
//
// 1. Falling. Each step does  y += v - g; v -= g.  With v / F and g / F^2 the speed is the original's at every
//    original step, but the way fallen in between is g (F-1) / 2F short, so jumps went 3-5 % higher. Each small step
//    now moves g (F-1) / 2 more (g the small one), and the speed does not hear of it.
//    The same sideways while running up or braking by a fixed amount (G819 at most, the hero's run): v (F-1) / 2F short.
//    Only in free fall: a state that writes the speed in every step (hovering while hitting, ramps) is left alone.
// 2. The rope of the web swing. The hanging point is moved by its speed and pulled back to the circle, D -> L. That
//    also scales the speed along the circle by L/D: a brake, (v/L)^2 of the speed in a step. Steps of 1/F brake 1/F of
//    that in the same time, so swings grew. The missing F-1 parts are put here. (D - L) without the change of rope
//    length, which is already divided.
// 3. Animations. They advance by 1/F, but the game asks "has it ended?", "is it past frame n?", "how many rounds?" and
//    the answer came up to (F-1)/F of an original step before its time: wall jumps, throws and enemies' jumps started
//    early. The questions are answered with where the animation was at its last whole step; the picture moves on.
// 4. The camera. Four springs (offset, zoom, look-ahead, roll) with rounding of their own in 1/16 of a unit: divided, the small
//    ones stop. They run once per original step, untouched, and the camera goes there in F even parts.
typedef unsigned int u32; typedef int s32; typedef unsigned char u8;
#define R32(a) (*(volatile u32*)(a))
#define G      R32(0x0237069C)              // copy of the game's step counter (gcopy.s)
#define NREC   32
#define fx_div ((s32 (*)(s32, s32))0x020FA840)      // (a << 12) / b
#define move   ((void (*)(u8*, s32*, s32*))0x02070A5C)

#define G819 (819 / (F * F) + 4)
#if F == 4
#define G921 58             // 921 / 16 = 57.5625: one less in 7 of 16 steps
#define TRIM ((G * 7 & 15) < 7)
#else
#define G921 230            // 921 / 4 = 230.25: one more in 1 of 4 steps
#define TRIM (-(s32)((G & 3) == 0))
#endif

typedef struct { u8* who; u32 step; s32 speed, owed, side; } Fall;
typedef struct { s32 dist, len; u32 step; u8* hit; s32 x, y; } Rope;
static inline s32 abs_(s32 a) { return a < 0 ? -a : a; }
s32 fall_extra, side_extra;
Rope rope_last;
Fall falls[NREC];

// In place of move(who, delta, pos) at 0x020708E4. The caller's frame: -g at delta - 0x1C, v - g before its limits at
// delta - 0x6C.
void fall(u8* who, s32* delta, s32* pos)
{
    Fall* r = falls + ((u32)who >> 5 & (NREC - 1));
    s32 *moved = (s32*)(who + 0x264);
    s32 free, g = -delta[-7], raw = delta[-27], extra = 0, owed = 0, vx = delta[0], side = 0;
    u32 now = G;
    if (g > 0 && raw == delta[1]) {
        s32 one = g * (F - 1) >> 1;
        if (r->who == who && r->step == now - 1 && r->speed == raw + g) {
            if (g == G921) delta[1] += TRIM;
            extra = one + r->owed;
        } else {
            owed = one;             // a new speed: a jump, or a state that holds it? the next step tells
        }
    }
    if (r->who == who && r->step == now - 1 && rope_last.step != now && abs_(vx - r->side) <= G819)
        side = (vx - r->side) * (F - 1) >> 1;
    delta[0] += side;
    delta[1] -= extra;
    move(who, delta, pos);
    free = moved[1] == delta[1];
    fall_extra = free ? extra : 0;  // stopped by something: as it is
    side_extra = moved[0] == delta[0] ? side : 0;
    r->who = who, r->owed = free ? owed : 0, r->step = now;
    if (rope_last.step == now) rope_last.hit = free && moved[0] == delta[0] ? 0 : who;
    delta[0] = vx;
    delta[1] += extra;
    r->side = vx;
    r->speed = free ? delta[1] : 0x7FFFFFFF;        // no longer falling
}

void rope(u8* who, s32* v)
{
    u8* web = *(u8**)(who + 0x40) - 4;
    s32 len = *(s32*)(web + 0x98), x = *(s32*)(web + 0x78), y = *(s32*)(web + 0x7C), e, k, i;
    u32 now = G;
    if (rope_last.step != now - 1) {
        rope_last.len = len;
        v[1] -= G921 * (F - 1) >> 1;    // from free fall: its speed is the one of half an original step ago
    }
    if (abs_(x - rope_last.x) + abs_(y - rope_last.y) > 256) rope_last.len = len;   // bent round a corner: new anchor, new radius
    // held off the circle by a wall: a distance that stays is not a movement, and pulls the same at any step
    e = rope_last.hit ? 0 : rope_last.dist - rope_last.len;
    rope_last.hit = 0;
    if (e > len >> 3) e = len >> 3;
    if (e < -(len >> 3)) e = -(len >> 3);
    k = fx_div(e * (F - 1) << 10, len);
    for (i = 0; i < 2; i++) v[i] -= (s32)(((long long)v[i] * k + (1 << 21)) >> 22);
    rope_last.len = len, rope_last.x = x, rope_last.y = y;
    rope_last.step = now;
}

// An animation: +0 vtable (+8 position, +0xC frames), +8 byte: repeats, +0xC rounds. The game asks before it advances, so
// it hears of a position one step after it was reached: F small ones here. Kept in the unused bits of two words, as
// frames << 12 (below 1024 frames):
//   bits    8-9 small steps since the last whole one, 10-31 the position the game is told
//   rounds  0-9 the count, 10-31 the position at the last whole step, told F-1 small steps later
typedef struct { void** vt; void* obj; u32 bits, rounds; } Anim;
#define set_pos ((void (*)(Anim*, s32))0x02013304)
static s32 live(Anim* a) { s32 p; ((void (*)(s32*, Anim*))a->vt[2])(&p, a); return p; }

void anim_step_c(Anim* a, s32 pos, s32 delta)
{
    u32 n;
    set_pos(a, pos);
    if (!delta) return;
    n = (a->bits >> 8 & 3) + 1 & F - 1;
    if (n == 0) a->rounds = (a->rounds & 0x3FF) | (u32)live(a) << 10;
    a->bits = (a->bits & ~0x300u) | n << 8;
    if (n == F - 1) a->bits = (a->bits & 0x3FF) | (a->rounds & ~0x3FFu);
    if ((a->rounds & 0x3FF) > 1000) a->rounds -= 100;
}

void anim_set(Anim* a, s32 pos)
{
    set_pos(a, pos);
    pos = live(a) << 10;
    a->bits = (a->bits & 0xFF) | pos;
    a->rounds = (a->rounds & 0x3FF) | pos;
}

void anim_pos(s32* out, Anim* a)
{
    s32 p = live(a);
    *out = p >> 22 ? p : (s32)(a->bits >> 10);
}

// The move that is drawn into an animation (a punch that steps forward) and its frame events (0x02073A68): both ask where
// the animation was and is. The events hear of whole steps, at the moment of the original's; the move is taken in the
// small steps, or it would go on only once per original step.
struct { s32 from, to; } drawn;
void anim_whole(s32* out, u8* o)
{
    Anim* a = (Anim*)(o + 0xC + *(s32*)(o + 0xFC) * 0x78);
    s32 p = live(a);
    drawn.from = drawn.to; drawn.to = p;
    *out = p >> 22 ? p : (s32)(a->rounds >> 10);
}

// The speed that is left when such an animation ends is the move of its next original step: / F.
void drawn_speed(s32* out, void* o, int forward, s32 from, s32 to)
{
    ((void (*)(s32*, void*, int, s32, s32))0x02071BAC)(out, o, forward, from, to);
    out[0] /= F; out[1] /= F;
}

s32 anim_rounds(u8* o)
{
    Anim* a = (Anim*)(o + 0xC + *(s32*)(o + 0xFC) * 0x78);
    s32 n = a->rounds & 0x3FF;
    if (n > 0 && a->obj && abs_(live(a) - (s32)(a->bits >> 10)) > ((s32 (*)(Anim*))a->vt[3])(a) << 11) n--;   // a new round the game has not heard of
    return n;
}

// In place of the camera's update (vtable word 0x02130690, 0x0207C6C8). The eight values it leaves, as offsets in words.
static const u8 cam_out[8] = { 0x48, 0x49, 0x4A, 0x51, 0x52, 0x53, 0x54, 0x55 };
struct { s32* who; u32 step; s32 from[8], to[8], put[8]; } cam_last;

void cam(s32* c)
{
    u32 now = G, n = now & (F - 1);
    s32 i, stalled = now == cam_last.step;      // steps are not counted: each call is an original step
    s32 cut = cam_last.who != c;                // a new camera (another room): its values are not set yet (0x7FFFFFFF)
    for (i = 0; i < 8; i++) cut |= c[cam_out[i]] == 0x7FFFFFFF;
    if (cut) n = 0;
    for (i = 0; i < 8; i++) {
        s32 v = c[cam_out[i]];
        if (cut || v != cam_last.put[i]) cam_last.from[i] = cam_last.to[i] = v;  // someone else moved it
        c[cam_out[i]] = cam_last.to[i];
    }
    if (n == 0 || stalled) {
        ((void (*)(s32*))0x0207C6C8)(c);
        for (i = 0; i < 8; i++) {
            cam_last.from[i] = cam_last.to[i], cam_last.to[i] = c[cam_out[i]];
            if (cut) cam_last.from[i] = cam_last.to[i];
        }
    }
    if (stalled) n = F - 1;
    for (i = 0; i < 8; i++) {
        s32 a = cam_last.from[i];
        c[cam_out[i]] = cam_last.put[i] = a + (cam_last.to[i] - a) * (s32)(n + 1) / F;
    }
    cam_last.who = c, cam_last.step = now;
}
