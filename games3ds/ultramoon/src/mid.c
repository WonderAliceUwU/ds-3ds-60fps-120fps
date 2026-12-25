/* Pokemon Ultra Moon v1.0: a real picture halfway between two game frames.
 *
 * The game steps and draws at 30 Hz. Frame N's GPU command list is complete one VBlank before the game
 * runs it, and frame N-1's (M here, already run) is still in the other buffer. In that free VBlank we set
 * the shader constants of list N (bones, camera, UVs, panes) to the average of M and N, run it into two
 * spare LCD buffers, put the constants back, and show the result between the pictures M and N.
 * The game's own logic, timers, text and music are not touched, and pictures M and N come out at the same
 * VBlank as in the original. */
typedef unsigned int u32; typedef int s32; typedef unsigned char u8;

typedef struct { u32 link, *buf, size, used, f10, f14, *ent; s32 maxent, n, done, f28, f2c, f30, f34; } List;
typedef struct { u32 key; u32 *a, *b, *bone; } Seg;

#define G_CUR    (*(List **)0x6AF1B0)      /* nngx: current list */
#define G_VSYNC  (*(volatile s32 *)0x6AF264)
#define glSwap    ((void (*)(u32))0x35402C)
#define waitVSync ((void (*)(u32))0x353588)
#define runList   ((void (*)(List *))0x547A44)
#define waitDone  ((void (*)(void))0x5487C0)
#define reserveStop ((void (*)(void))0x547E64)
#define present   ((void (*)(u32, u32, u32, u32, u32))0x548054)

typedef struct {
    u32 pend[2];             /* spare buffers to show at the next VBlank (0 = none) */
    u32 last[2];              /* LCD buffers the game showed on the last frame */
    float ang[4], pos[4];    /* previous camera step of each view, for the cut test */
    u32 count, skipped, segs, undo, cuts;
} St;
#define st ((St *)0x6D3F10)

static inline float F(const u32 *p, int k) { return ((const float *)p)[k ? k + 1 : 0]; }
static inline u32 W(const u32 *p, int k) { return p[k ? k + 1 : 0]; }

/* Command stream: packets of value, header (register, extra words), extra words, padded to 8 bytes.
 * A segment runs up to a jump (0x238..0x23C: material and draw of a model) or a direct draw; segments
 * without shader constants are dropped. key = address of the jump, the same in M and N. */
static int parse(u32 *p, u32 *end, Seg *s, Seg *max) {
    Seg *s0 = s; u32 *a = p, *bone = 0, uni = 0;
    while (p < end) {
        u32 h = p[1], r = h & 0xFFFF, c = h >> 20 & 0x7FF, *q = p + 2 + c + (c & 1);
        if (r == 0x2C1) uni = 1;
        else if (r == 0x2C0 && p[0] == 0x8000000A && !bone) bone = q;
        else if (r == 0x238 || r - 0x22E < 2) {
            if (uni) {
                if (s == max) return -1;
                s->key = r == 0x238 ? p[3] : r; s->a = a; s->b = q; s->bone = bone; s++;
            }
            a = q; bone = 0; uni = 0;
        }
        p = q;
    }
    return s - s0;
}

static float dist(const u32 *a, const u32 *b) {
    float t = 0; int r;
    for (r = 0; r < 12; r += 4) { float d = F(a, r) - F(b, r); t += d * d; }
    return t;
}

static inline float ab(float x) { return x < 0 ? -x : x; }
static inline float mx(float a, float b) { return a > b ? a : b; }

static u32 *put(u32 *u, u32 *p, int k, float v) {
    u32 *q = p + (k ? k + 1 : 0);
    *u++ = (u32)q; *u++ = *q; *(float *)q = v;
    return u;
}

/* 1 = the camera jumped between M and N: do not blend */
static int isCut(const u32 *m, const u32 *n, int v) {
    float dot = 0, d2 = 0, ang, pos; int r, c;
    for (r = 0; r < 12; r += 4) for (c = 1; c < 4; c++) dot += F(m, r + c) * F(n, r + c);
    for (c = 1; c < 4; c++) {                       /* camera position = -R^T t */
        float a = 0, b = 0;
        for (r = 0; r < 12; r += 4) { a += F(m, r + c) * F(m, r); b += F(n, r + c) * F(n, r); }
        d2 += (a - b) * (a - b);
    }
    ang = 3 - dot; pos = d2;                        /* ~ angle^2, distance^2 */
    r = (ang > 0.03f && ang > 9 * st->ang[v]) || (pos > 900.0f && pos > 9 * st->pos[v]);
    st->ang[v] = ang; st->pos[v] = pos;
    return r;
}

/* average the constants of one matched segment into N */
static u32 *blend(const Seg *sm, const Seg *sn, u32 *u, int *view, int *cut) {
    u32 *m = sm->a, *n = sn->a, idx = 0; int whole = *cut, k;
    while (m < sm->b && n < sn->b) {
        u32 h = n[1], r = h & 0xFFFF, c = h >> 20 & 0x7FF;
        if (h != m[1]) break;
        if (r == 0x2C0) { idx = n[0]; if (idx != m[0]) break; }
        else if (r == 0x2C1 && idx >> 31) {
            int i = idx & 0xFF, cnt = c + 1, model = 0;
            if (cnt == 12) {
                if (i == 90) { *cut = whole = isCut(m, n, *view); if (*view < 3) ++*view; st->cuts += whole; }
                if (i >= 10 && i < 82 && (u32)(i - 10) * 0xAAAAAAABu < 0x55555556u) model = 1;
                if (i == 1 || i == 4 || i == 7) model = 2;
            }
            if (!whole || !(model || i >= 86)) {
                if (model == 1) {
                    float dot = 0, mm = 0, nn = 0;
                    for (k = 0; k < 12; k++) if (k & 3) {
                        float a = F(m, k), b = F(n, k); dot += a * b; mm += a * a; nn += b * b;
                    }
                    if (dot < 0 || dot * dot < 0.3f * mm * nn) goto next;       /* turned over 55 degrees */
                }
                for (k = 0; k < cnt; k++) if (W(m, k) != W(n, k)) {
                    float a = F(m, k), b = F(n, k), d = b - a;
                    if (model == 2) {                       /* UV: scrolls blend, also over the wrap; cell steps do not */
                        d -= (float)(int)(d + (d < 0 ? -0.5f : 0.5f));
                        if (ab(d) > 0.06f) continue;
                    } else if (!model && i < 86 && !(i < 9 || i >= 32)) continue;
                    u = put(u, n, k, b - 0.5f * d);
                }
            }
        }
    next:
        k = 2 + c + (c & 1); m += k; n += k;
    }
    return u;
}

static void run(List *l) { runList(l); waitDone(); reserveStop(); }

/* instead of glSwap(S) in the frame limiter; app: +9 = 1 at 30 Hz, +0xC = VBlank of the last frame */
void hookSwap(u32 S, u8 *app) {
    int cur = *(u32 *)(S + 0xE0);
    List *M = (List *)(S + 0x50 + 0x4C * (cur ^ 1)), *N = (List *)(S + 0x50 + 0x4C * cur), keep;
    u32 top[2]; int ok, i, used = M->used;
    s32 due = *(s32 *)(app + 0xC) + 2;
    ok = app[9] == 1 && G_CUR == M && M->n > 0 && M->done == M->n && N->n > 0 && N->done == 0
         && !*(u32 *)(S + 0xF4) && G_VSYNC < due;
    glSwap(S);
    top[0] = *(u32 *)(S + 0xF0); top[1] = *(u32 *)(S + 0xF8);
    st->pend[0] = st->pend[1] = 0;
    if (ok && used < 0xA0000 && N->used < 0xA0000 && M->size == 0x120000) {
        u32 *mb = M->buf, *nb = N->buf, *spare[2], *e, *u, *u0, *lim; Seg *sm, *sn; int nm, nn, view = 0, cut = 0, j = 0;
        spare[0] = (u32 *)(((u32)((cur ? M : N)->buf) + 0x120000 - 0x46600) & ~0x7F);
        spare[1] = (u32 *)(((u32)((cur ? N : M)->buf) + 0x120000 - 0x46600) & ~0x7F);
        sm = (Seg *)(((u32)mb + used + 15) & ~15); lim = (u32 *)((u32)mb + 0x120000 - 0x46600 - 0x100);
        nm = parse(mb, (u32 *)((u32)mb + used), sm, sm + 3000); sn = sm + (nm > 0 ? nm : 0);
        nn = parse(nb, (u32 *)((u32)nb + N->used), sn, sn + 3000);
        u = u0 = (u32 *)(sn + (nn > 0 ? nn : 0));
        if (nm > 0 && nn > 0) for (i = 0; i < nn; i++) {
            int a = j - 48, b = j + 48, best = -1; float bd = 0;
            if (a < 0) a = 0;
            if (b > nm) b = nm;
            for (; a < b; a++) if (sm[a].key == sn[i].key) {
                float d = sm[a].bone && sn[i].bone ? dist(sm[a].bone, sn[i].bone) : ab(a - j);
                if (a == j) d *= 0.0625f;           /* in order unless another one is 4 times nearer */
                if (best < 0 || d < bd) { best = a; bd = d; }
            }
            if (best < 0) continue;
            j = best + 1;
            if (u + 2 * (sn[i].b - sn[i].a) > lim) break;
            u = blend(sm + best, sn + i, u, &view, &cut);
        }
        /* the copies to the LCD buffers go to the spare ones */
        for (e = N->ent, i = N->n; i--; e += 7) if ((e[0] & 0xFF) == 3) {
            int b = e[4] == 0x019000F0 ? 0 : 1;
            if (e[2] == st->last[b] && e[2] != top[b]) {
                *u++ = (u32)(e + 2); *u++ = e[2]; e[2] = (u32)spare[b]; st->pend[b] = (u32)spare[b];
            }
        }
        st->segs = nn; st->undo = u - u0;
        if ((st->pend[0] | st->pend[1]) && G_VSYNC < due) {
            keep = *N; run(N); *N = keep; st->count++;
        } else { st->pend[0] = st->pend[1] = 0; st->skipped++; }
        while (u > u0) { u -= 2; *(u32 *)u[0] = u[1]; }
    } else st->skipped++;
    for (i = 0; i < 2; i++) { st->last[i] = top[i]; }
}

/* instead of the VBlank wait at the end of the limiter: picture M goes on screen now, ours is next */
void hookVSync(u32 S) {
    int i;
    waitVSync(S);
    for (i = 0; i < 2; i++) if (st->pend[i]) { present(0x400 + i, st->pend[i], 0, 0xF0, 0x8051); st->pend[i] = 0; }
}
