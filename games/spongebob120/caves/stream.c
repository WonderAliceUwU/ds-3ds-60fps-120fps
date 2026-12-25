// The 3D of a step. The game writes it into lists and sends them all through one function (01FFF1DC): words of its own
// (matrices, materials) and, after them, the list of a model, which does not change. RECORD writes that down; the
// pictures in between send the same lists with other matrices.
#include "sb.h"

void wait_dma(void) { while (R32(0x040000D0) & 0x80000000) ; }

static void dma(const void* p, u32 bytes)                    // DMA 2 to the geometry FIFO, as the game does
{
    if (!bytes) return;
    wait_dma();
    R32(0x040000C8) = (u32)p;
    R32(0x040000CC) = 0x04000400;
    R32(0x040000D0) = 0xBC400000 | (bytes >> 2);
}

static u32 sum(u32 p, u32 bytes)                          // tells whether a list is still the same one
{
    return bytes < 16 ? 0 : R32(p) ^ R32(p + 4) * 3 ^ R32(p + (bytes >> 1 & ~3u)) * 5 ^ R32(p + bytes - 4) * 7;
}

int record(u32 key, u32 ptr, u32 bytes)
{
    Buf* b = &B[D.cur];
    u32 n = bytes >> 2;
    if (!b->full) {
        if (key & 0x10000) {
            if (b->n < MAXENT - 1 && D.pendn <= OUTWORDS / 2) {
                Ent* e = &b->e[b->n++];
                e->key = key; e->ring = D.pend; e->nring = D.pendn; e->ext = ptr; e->bytes = bytes;
                e->sum = sum(ptr, bytes);
                D.pend = b->nw; D.pendn = 0;
                return 1;
            }
        } else if (b->nw + n <= MAXWORDS) {
            const u32* s = (const u32*)ptr; u32* d = &b->w[b->nw];
            for (u32 i = 0; i < n; i++) d[i] = s[i];
            b->nw += n; D.pendn += n;
            return 1;
        }
        b->full = 1;                                         // no room: this step goes as in the original
        for (u32 i = 0; i < b->n; i++) { dma(&b->w[b->e[i].ring], b->e[i].nring * 4); dma((void*)b->e[i].ext, b->e[i].bytes); }
        dma(&b->w[D.pend], D.pendn * 4);
    }
    dma((void*)ptr, bytes);
    return 1;
}

u32 node(u32 node, const s32* view)                          // name of a renderable: which node made it, and for which camera
{
    if (D.hz != 2 || !D.rec) return 0;
    Buf* b = &B[D.cur];
    u32 i;
    for (i = 0; i < b->ncam; i++) if (b->cam[i].ptr == (u32)view) break;
    if (i == b->ncam) {
        if (i == NCAM || !view) i = NCAM;
        else { b->ncam++; b->cam[i].ptr = (u32)view; for (int k = 0; k < 12; k++) b->cam[i].v[k] = view[k]; }
    }
    return ((node >> 5) & 0x3FFF) | i << 14;
}

static const u8 NP[0x73] = {
    [0x10]=1,[0x12]=1,[0x13]=1,[0x14]=1,[0x16]=16,[0x17]=12,[0x18]=16,[0x19]=12,[0x1A]=9,[0x1B]=3,[0x1C]=3,
    [0x20]=1,[0x21]=1,[0x22]=1,[0x23]=2,[0x24]=1,[0x25]=1,[0x26]=1,[0x27]=1,[0x28]=1,[0x29]=1,[0x2A]=1,[0x2B]=1,
    [0x30]=1,[0x31]=1,[0x32]=1,[0x33]=1,[0x34]=32,[0x40]=1,[0x50]=1,[0x60]=1,[0x70]=3,[0x71]=2,[0x72]=1 };

// ---- numbers

static s32 round12(s64 x) { return (s32)((x + 0x800) >> 12); }

u32 root(u32 x)                                              // square root of a number under 2^26
{
    u32 r = 0;
    for (u32 b = 0x1000; b; b >>= 1) if ((r + b) * (r + b) <= x) r += b;
    return r;
}

static void cross(const s32* a, const s32* b, s32* o)
{
    o[0] = round12((s64)a[1] * b[2] - (s64)a[2] * b[1]);
    o[1] = round12((s64)a[2] * b[0] - (s64)a[0] * b[2]);
    o[2] = round12((s64)a[0] * b[1] - (s64)a[1] * b[0]);
}

// The turn from a to b, f of the way. The mix of both, m, is the turn squashed by c across its axis; its cross products
// are the same turn squashed otherwise, and (c m + cof m) / (c (1 + c)) is exact. Turns under 4 degrees and matrices
// with a scale: the mix. Over 100 degrees nothing says which way it went: the last one stays until the real picture.
static void turn(const s32* a, const s32* b, s32 f, s32* o)
{
    int n = 0;
    while (n < 9 && a[n] == b[n]) { o[n] = a[n]; n++; }
    if (n == 9) return;
    s32 ab = 0, unit = 1, far = 0;
    for (int r = 0; r < 9; r += 3) {
        s32 x = round12((s64)a[r] * b[r] + (s64)a[r+1] * b[r+1] + (s64)a[r+2] * b[r+2]);
        s32 aa = round12((s64)a[r] * a[r] + (s64)a[r+1] * a[r+1] + (s64)a[r+2] * a[r+2]);
        s32 bb = round12((s64)b[r] * b[r] + (s64)b[r+1] * b[r+1] + (s64)b[r+2] * b[r+2]);
        if (aa < 4000 || aa > 4192 || bb < 4000 || bb > 4192) unit = 0;
        if (x < 0 && !unit) far = 1;
        ab += x;
    }
    if (unit) far = ab < 2670 ? 1 : 0;                       // 1 + 2 cos(100 degrees) = 0.65
    if (far) { for (int i = 0; i < 9; i++) o[i] = a[i]; return; }
    for (int i = 0; i < 9; i++) o[i] = lerp(a[i], b[i], f);
    if (!unit || ab > 12268) return;                         // 1 + 2 cos(4 degrees)
    s32 cosm = (3 * ONE - ab) >> 1;                          // 1 - cos
    s32 ff = (f * (ONE - f)) >> 12;
    u32 c = root((u32)(ONE - ((2 * ff * cosm) >> 12)) << 12);
    s32 k[9];
    cross(o + 3, o + 6, k); cross(o + 6, o, k + 3); cross(o, o + 3, k + 6);
    s64 det = (s64)o[0] * k[0] + (s64)o[1] * k[1] + (s64)o[2] * k[2];
    s32 s = det < 0 ? -1 : 1;                                // a mirrored part
    u32 d = (c * (ONE + c)) >> 12, inv = 0;                  // inv = 2^26 / d
    for (u32 q = 0x10000; q; q >>= 1) if ((u64)(inv + q) * d <= 0x4000000) inv += q;
    for (int i = 0; i < 9; i++) o[i] = (s32)(((((s64)o[i] * (s32)c) >> 12) + s * k[i]) * (s64)inv + 0x2000 >> 14);
}

// ---- cameras: from the view of the last step (p) or of this one (c) to the one in between

// Level pieces are drawn with the camera's matrix itself, whose origin is far away (200 units) from what is seen: there
// the rounding of the rotation has to be undone in the translation, or the whole level shakes. So their matrix in
// between is made from the place of the eye: `mid`. Everything else is turned from one view to the other.
typedef struct { s32 same; s32 mid[12]; s32 rc[9], rp[9]; s32 tc[3], tp[3]; } Delta;      // rc.. tp: 24 bits of fraction
static Delta DELTA[NCAM + 1];

static const s32* last_view(u32 i)
{
    Buf *c = &B[D.cur], *p = &B[D.cur ^ 1];
    if (i < p->ncam && p->cam[i].ptr == c->cam[i].ptr) return p->cam[i].v;
    for (u32 k = 0; k < p->ncam; k++) if (p->cam[k].ptr == c->cam[i].ptr) return p->cam[k].v;
    return 0;
}

static void eye(const s32* v, s32* e)                        // the place of the camera, 20 bits: e R = -T
{
    s64 r[3] = { -(s64)v[9] << 12, -(s64)v[10] << 12, -(s64)v[11] << 12 };        // 24 bits
    e[0] = e[1] = e[2] = 0;
    for (int pass = 0; pass < 3; pass++) {                   // R is not exactly a rotation: try, look what is left
        s32 d[3];
        for (int i = 0; i < 3; i++) {
            s64 x = 0;
            for (int k = 0; k < 3; k++) x += (r[k] >> 4) * v[i * 3 + k];
            d[i] = (s32)(x >> 12);
        }
        for (int i = 0; i < 3; i++) {
            e[i] += d[i];
            for (int k = 0; k < 3; k++) r[k] -= ((s64)d[i] * v[i * 3 + k]) >> 8;
        }
    }
}

int camera_cut(void)
{
    Buf* c = &B[D.cur];
    for (u32 i = 0; i < c->ncam; i++) {
        const s32 *a = last_view(i), *b = c->cam[i].v;
        if (!a) continue;
        s64 t = 0;
        for (int k = 0; k < 9; k++) t += (s64)a[k] * b[k];
        if (round12(t) < 11500) return 1;                    // over 25 degrees in a step
        s32 x[3], y[3]; eye(a, x); eye(b, y);
        for (int k = 0; k < 3; k++) { s32 d = x[k] - y[k]; if (d > (2 << 20) || d < -(2 << 20)) return 1; }
    }
    return 0;
}

static void change(const s32* v, const s32* r, s32* o)       // from view v to rotation r: the inverse of v times r, 24 bits
{
    s32 u[9], e[9];
    for (int y = 0; y < 3; y++) for (int x = 0; x < 3; x++) {
        s32 a = 0, b = 0;
        for (int k = 0; k < 3; k++) { a += v[k * 3 + y] * r[k * 3 + x]; b += v[k * 3 + y] * v[k * 3 + x]; }
        u[y * 3 + x] = a; e[y * 3 + x] = (x == y ? 1 << 24 : 0) - b;
    }
    for (int y = 0; y < 3; y++) for (int x = 0; x < 3; x++) {
        s64 a = 0;
        for (int k = 0; k < 3; k++) a += (s64)e[y * 3 + k] * u[k * 3 + x];
        o[y * 3 + x] = u[y * 3 + x] + (s32)(a >> 24);
    }
}

static void views(s32 f)
{
    Buf* b = &B[D.cur];
    DELTA[NCAM].same = 1;
    for (u32 i = 0; i < NCAM; i++) {
        Delta* d = &DELTA[i];
        d->same = 1;
        const s32 *c = b->cam[i].v, *p = i < b->ncam ? last_view(i) : 0;
        if (!p) continue;
        for (int k = 0; k < 12; k++) if (p[k] != c[k]) d->same = 0;
        if (d->same) continue;
        s32 *r = d->mid, ep[3], ec[3], em[3];
        turn(p, c, f, r);
        eye(p, ep); eye(c, ec);
        for (int k = 0; k < 3; k++) em[k] = ep[k] + (s32)(((s64)(ec[k] - ep[k]) * f) >> 12);
        change(c, r, d->rc); change(p, r, d->rp);
        for (int x = 0; x < 3; x++) {
            s64 t = 0, u = 0, w = 0;
            for (int k = 0; k < 3; k++) {
                t -= (s64)em[k] * r[k * 3 + x];
                u += (s64)(ec[k] - em[k]) * r[k * 3 + x]; w += (s64)(ep[k] - em[k]) * r[k * 3 + x];
            }
            r[9 + x] = (s32)((t + (1 << 19)) >> 20);
            d->tc[x] = (s32)(u >> 8); d->tp[x] = (s32)(w >> 8);
        }
    }
}

static void see(const s32* m, const s32* r, const s32* t, s32* o)            // o = m seen from the camera in between
{
    for (int y = 0; y < 4; y++) for (int x = 0; x < 3; x++) {
        s64 u = (s64)m[y * 3] * r[x] + (s64)m[y * 3 + 1] * r[3 + x] + (s64)m[y * 3 + 2] * r[6 + x];
        if (y == 3) u += (s64)t[x] << 12;
        o[y * 3 + x] = (s32)((u + (1 << 23)) >> 24);
    }
}

static int equal(const s32* a, const s32* b, int n) { while (n--) if (*a++ != *b++) return 0; return 1; }

// ---- which piece of the last step is which one of this step

static int place(const Buf* b, const Ent* e)                 // where its last matrix 4x3 to load is, or -1
{
    const u32* w = &b->w[e->ring];
    int at = -1;
    for (u32 i = 0; i < e->nring;) {
        u32 c = w[i++];
        for (; c; c >>= 8) {
            u32 op = c & 0xFF;
            if (op == 0x17) at = e->ring + i;
            i += op < 0x73 ? NP[op] : 0;
        }
    }
    return at;
}

void match_streams(void)
{
    Buf *c = &B[D.cur], *p = &B[D.cur ^ 1];
    static u8 taken[MAXENT];
    for (u32 j = 0; j < p->n; j++) taken[j] = 0;
    u32 j = 0;
    for (u32 i = 0; i < c->n; i++) {
        Ent* e = &c->e[i];
        MATCH[i] = 0xFFFF;
        for (u32 k = 0; k < p->n; k++) {
            Ent* q = &p->e[j];
            if (q->ext == e->ext && q->key == e->key && !taken[j]) {
                taken[j] = 1; MATCH[i] = j;
                if (++j >= p->n) j = 0;
                break;
            }
            if (++j >= p->n) j = 0;
        }
    }
    // Pieces of the scenery that left the view in this step: still seen at the border in the pictures in between.
    D.nextra = 0;
    u32 on = 0;
    for (j = 0; j < p->n; j++) {
        Ent* q = &p->e[j];
        if (taken[j] || !q->ext) { on = 0; continue; }
        u32 cam = q->key >> 14;
        int at = q->nring > 8 && cam < p->ncam ? place(p, q) : -1;
        if (at >= 0) {
            on = 1;
            for (int k = 0; k < 12; k++) if ((s32)p->w[at + k] != p->cam[cam].v[k]) on = 0;
        } else if (j && p->e[j - 1].key != q->key) on = 0;
        if (on && q->sum == sum(q->ext, q->bytes)) EXTRA[D.nextra++] = j;
    }
}

// ---- particles: groups of squares (a matrix, a scale, a texture, then squares), all in one piece. Their order changes from
// step to step, so words at the same place are not the same bubble: each square looks for its own in the last step.
// The bones of a character are a matrix and a scale too, but without squares. Those go only with the same model (`tex` is
// then its list): with any other, a character that enters the view took the place of another one for three pictures.

#define NGROUP 24
#define NQUAD 160
typedef struct { u16 at, quad, nquad, from; s32 scale; u32 tex; } Group;     // from: the same group in the last step
typedef struct { u16 v[4], from; s16 x, y, z, size; } Quad;                 // v: places of its vertices in the words
typedef struct { u32 n, nq; Group g[NGROUP]; Quad q[NQUAD]; } Parts;
static Parts PARTS[2];

static void corner(const u32* w, s32* o) { o[0] = (s16)w[0]; o[1] = (s16)(w[0] >> 16); o[2] = (s16)w[1]; }

static void find_parts(const Buf* b, Parts* t)
{
    t->n = t->nq = 0;
    for (u32 e = 0; e < b->n; e++) {
        u32 n = b->e[e].nring, at = b->e[e].ring;
        if (n < 24) continue;
        const u32* w = &b->w[at];
        Group* g = 0;
        Quad* q = 0;
        u32 mat = 0xFFFF, nv = 0, first = t->n;
        for (u32 i = 0; i < n;) {
            u32 c = w[i++];
            for (; c; c >>= 8) {
                u32 op = c & 0xFF, k = op < 0x73 ? NP[op] : 0;
                if (i + k > n) break;
                if (op == 0x17) { mat = at + i; g = 0; q = 0; }
                else if (op == 0x1B) {
                    g = 0;
                    if (mat != 0xFFFF && t->n < NGROUP) {
                        g = &t->g[t->n++];
                        g->at = mat; g->quad = t->nq; g->nquad = 0; g->from = 0xFFFF; g->scale = w[i]; g->tex = 0;
                    }
                    mat = 0xFFFF;
                } else if (op == 0x2A && g && !g->tex) g->tex = w[i];
                else if (op == 0x40) {
                    q = 0; nv = 0;
                    if (g && w[i] == 1 && t->nq < NQUAD) q = &t->q[t->nq];
                } else if (op == 0x23 && q && nv < 4) {
                    q->v[nv++] = at + i;
                    if (nv == 4) {
                        s32 a[3], c2[3];
                        corner(&b->w[q->v[0]], a); corner(&b->w[q->v[2]], c2);
                        q->x = (a[0] + c2[0]) >> 1; q->y = (a[1] + c2[1]) >> 1; q->z = (a[2] + c2[2]) >> 1;
                        s32 z = 0;
                        for (int k2 = 0; k2 < 3; k2++) z += a[k2] > c2[k2] ? a[k2] - c2[k2] : c2[k2] - a[k2];
                        q->size = z > 32767 ? 32767 : z; q->from = 0xFFFF;
                        t->nq++; g->nquad++; q = 0;
                    }
                }
                i += k;
            }
        }
        for (; first < t->n; first++) if (!t->g[first].nquad) t->g[first].tex = b->e[e].ext;
    }
}

static s32 gap(s32 a, s32 b) { return a > b ? a - b : b - a; }

// A bubble goes from one group to the next when another one is born, so it is looked for in every group of the last step that
// is drawn with the same texture, scale and matrix, not only in its own.
void match_parts(void)
{
    static u8 used[NQUAD], gone[NGROUP];
    Parts *c = &PARTS[D.cur], *p = &PARTS[D.cur ^ 1];
    const s32 *cw = (const s32*)B[D.cur].w, *pw = (const s32*)B[D.cur ^ 1].w;
    find_parts(&B[D.cur], c);
    if (!c->n) return;
    find_parts(&B[D.cur ^ 1], p);
    for (u32 i = 0; i < p->nq; i++) used[i] = 0;
    for (u32 i = 0; i < p->n; i++) gone[i] = 0;
    for (u32 i = 0; i < c->n; i++) {
        Group* g = &c->g[i];
        for (u32 j = 0; j < p->n; j++) {
            Group* h = &p->g[j];
            if (gone[j] || h->scale != g->scale || h->tex != g->tex || !h->nquad != !g->nquad) continue;
            gone[j] = 1; g->from = h->at;
            break;
        }
        // one group more than in the last step: the matrix of another one that has the same now
        for (u32 j = 0; j < i && g->from == 0xFFFF && g->nquad; j++) {
            Group* h = &c->g[j];
            if (h->nquad && h->scale == g->scale && h->tex == g->tex && equal(cw + h->at, cw + g->at, 12)) g->from = h->from;
        }
    }
    for (u32 i = 0; i < 2 * c->n; i++) {                     // twice: near ones first, or a new bubble takes its neighbour's place
        int far = i >= c->n;
        Group* g = &c->g[far ? i - c->n : i];
        if (g->from == 0xFFFF || !g->nquad) continue;
        u32 like = 0;                                        // the groups of the last step where its squares may have been
        for (u32 j = 0; j < p->n; j++) {
            Group* h = &p->g[j];
            if (h->nquad && h->scale == g->scale && h->tex == g->tex && equal(pw + h->at, pw + g->from, 12)) like |= 1u << j;
        }
        for (u32 a = g->quad; a < (u32)g->quad + g->nquad; a++) {
            Quad* q = &c->q[a];
            if (q->from != 0xFFFF) continue;
            s32 best = far ? q->size * 2 + 16 : (q->size >> 1) + 2, who = -1;
            for (u32 j = 0; j < p->n && best; j++) {
                Group* h = &p->g[j];
                if (!(like >> j & 1)) continue;
                for (u32 b = h->quad; b < (u32)h->quad + h->nquad; b++) {
                    const Quad* o = &p->q[b];
                    s32 d = gap(q->x, o->x);
                    if (d >= best || used[b]) continue;
                    d += gap(q->y, o->y) + gap(q->z, o->z) + gap(q->size, o->size);
                    if (d < best) { best = d; who = b; }
                }
            }
            if (who >= 0) { used[who] = 1; q->from = who; }
        }
    }
}

// ---- the bones of a character
//
// Each one is a matrix from the model at rest to its pose, so it turns about a point far from the bone itself: rotation and
// translation mixed apart pull the body into strips when a pose changes a lot in a step (from running to a jump). Mixed as
// one, every joint stays joined, but what turns much gets thin. So the first bone of a model, its body, turns as something
// solid, and the others are mixed as they are seen from it.
static struct { u32 key, how; s32 a[12], b[12], s[12]; } BODY;       // how: 0 mix, 1 turn, 2 stay in the last pose

static void body(const s32* a, const s32* b, s32 f)
{
    for (int i = 0; i < 12; i++) { BODY.a[i] = a[i]; BODY.b[i] = b[i]; }
    BODY.how = 0;
    s32 ab = 0;
    for (int r = 0; r < 9; r += 3) {
        s32 aa = round12((s64)a[r] * a[r] + (s64)a[r+1] * a[r+1] + (s64)a[r+2] * a[r+2]);
        s32 bb = round12((s64)b[r] * b[r] + (s64)b[r+1] * b[r+1] + (s64)b[r+2] * b[r+2]);
        if (aa < 4000 || aa > 4192 || bb < 4000 || bb > 4192) return;        // it has a scale
        ab += round12((s64)a[r] * b[r] + (s64)a[r+1] * b[r+1] + (s64)a[r+2] * b[r+2]);
    }
    if (ab > 12268) return;                                  // under 4 degrees
    if (ab < 2670) { BODY.how = 2; return; }                 // over 100: nothing says which way
    BODY.how = 1;
    s32 *s = BODY.s, c[3] = { 0, 0, 0 };
    turn(a, b, f, s);
    if (ab < 12005) {                                        // over 15: about the point that moves least, c, which goes straight
        s32 q[9], t[3], w[3], k[3];
        for (int y = 0; y < 3; y++) for (int x = 0; x < 3; x++)
            q[y * 3 + x] = round12((s64)a[y] * b[x] + (s64)a[3 + y] * b[3 + x] + (s64)a[6 + y] * b[6 + x]);
        for (int x = 0; x < 3; x++) t[x] = b[9 + x] - a[9 + x];
        w[0] = (q[5] - q[7]) >> 1; w[1] = (q[6] - q[2]) >> 1; w[2] = (q[1] - q[3]) >> 1;
        cross(w, t, k);
        u32 d = (3 * ONE - ab) >> 1, inv = 0;                // 1 - cos; inv = 2^24 / d
        for (u32 g = 0x20000; g; g >>= 1) if ((u64)(inv + g) * d <= 0x1000000) inv += g;
        for (int x = 0; x < 3; x++) k[x] = (t[x] + (s32)(((s64)k[x] * inv) >> 12)) >> 1;
        for (int y = 0; y < 3; y++) c[y] = round12((s64)k[0] * a[y * 3] + (s64)k[1] * a[y * 3 + 1] + (s64)k[2] * a[y * 3 + 2]);
    }
    for (int x = 0; x < 3; x++) {
        s64 u = 0;
        for (int y = 0; y < 3; y++) u += (s64)c[y] * (lerp(a[y * 3 + x], b[y * 3 + x], f) - s[y * 3 + x]);
        s[9 + x] = lerp(a[9 + x], b[9 + x], f) + round12(u);
    }
}

static void from_body(const s32* m, const s32* r, s32* o)    // m as seen from the body r
{
    for (int y = 0; y < 12; y += 3) {
        s32 v[3] = { m[y], m[y + 1], m[y + 2] };
        if (y == 9) for (int k = 0; k < 3; k++) v[k] -= r[9 + k];
        for (int x = 0; x < 3; x++) o[y + x] = round12((s64)v[0] * r[x * 3] + (s64)v[1] * r[x * 3 + 1] + (s64)v[2] * r[x * 3 + 2]);
    }
}

static void bone(const s32* a, const s32* b, s32 f, s32* o)
{
    if (BODY.how == 2) { for (int i = 0; i < 12; i++) o[i] = a[i]; return; }
    if (BODY.how == 0) { for (int i = 0; i < 12; i++) o[i] = lerp(a[i], b[i], f); return; }
    s32 p[12], q[12]; const s32* s = BODY.s;
    from_body(a, BODY.a, p); from_body(b, BODY.b, q);
    for (int i = 0; i < 12; i++) p[i] = lerp(p[i], q[i], f);
    for (int y = 0; y < 12; y += 3) for (int x = 0; x < 3; x++)
        o[y + x] = round12((s64)p[y] * s[x] + (s64)p[y + 1] * s[3 + x] + (s64)p[y + 2] * s[6 + x]) + (y == 9 ? s[9 + x] : 0);
}

// ---- the picture in between

static u32* room(u32 n)                                      // n words of the output ring that nobody is sending
{
    if (D.out + n > OUTWORDS) D.out = 0;
    return &OUT[D.out];
}

static u32 MODE;

// Words of a piece: w of this step, q of the last one (0: it is new, or has other commands).
static void mix(const u32* w, const u32* q, u32 n, u32 key, s32 f, u32* o, int old)
{
    u32 cam = key >> 14;
    const Delta* d = &DELTA[cam > NCAM ? NCAM : cam];
    const Parts* ps = &PARTS[D.cur];
    const u32 *cb = B[D.cur].w, *pb = B[D.cur ^ 1].w, *same = q;     // same: q, also after a group of particles
    u32 base = w - cb, gi = 0, vi = 0, inside = 0;           // inside: a group of particles has begun
    u32 ng = old || n < 24 ? 0 : ps->n, nv = ng ? ps->nq * 4 : 0;
    while (gi < ng && ps->g[gi].at < base) gi++;
    while (vi < nv && ps->q[vi >> 2].v[vi & 3] < base) vi++;
    for (u32 i = 0; i < n;) {
        u32 c = o[i] = w[i];
        if (q && q[i] != c) q = 0;
        if (same && same[i] != c) same = 0;
        i++;
        for (; c; c >>= 8) {
            u32 op = c & 0xFF, k = op < 0x73 ? NP[op] : 0;
            for (u32 a = 0; a < k; a++) o[i + a] = w[i + a];
            const s32 *cw = (const s32*)w + i, *pw = q ? (const s32*)q + i : 0;
            s32* t = (s32*)o + i;
            if (op == 0x17 && gi < ng && ps->g[gi].at == base + i) {
                const Group* g = &ps->g[gi++];
                if (!g->nquad && same) { inside = 0; q = same; pw = (const s32*)q + i; }        // a bone, in its place
                else { inside = 1; q = 0; pw = g->from != 0xFFFF ? (const s32*)&pb[g->from] : 0; }
            } else if (inside && op == 0x23) {
                if (vi < nv && ps->q[vi >> 2].v[vi & 3] == base + i) {
                    u32 from = ps->q[vi >> 2].from;
                    if (from != 0xFFFF) pw = (const s32*)&pb[PARTS[D.cur ^ 1].q[from].v[vi & 3]];
                    vi++;
                }
            }
            if (op == 0x17) BODY.key = 0;                    // where a thing begins: many share a name
            if (op == 0x10) MODE = w[i] & 3;
            else if (op == 0x2A || op == 0x2B) { if (D.pending && pw) t[0] = pw[0]; }
            else if (op == 0x17 && (MODE == 1 || MODE == 2)) {
                s32 a[12], b[12];
                const Buf* from = &B[old ? D.cur ^ 1 : D.cur];
                if (!d->same && equal(cw, old ? last_view(cam) : from->cam[cam].v, 12)) {
                    for (int x = 0; x < 12; x++) t[x] = d->mid[x];
                } else {
                if (d->same) { for (int x = 0; x < 12; x++) b[x] = cw[x]; }
                else if (old) see(cw, d->rp, d->tp, b);
                else see(cw, d->rc, d->tc, b);
                if (pw) {
                    if (d->same) { for (int x = 0; x < 12; x++) a[x] = pw[x]; }
                    else see(pw, d->rp, d->tp, a);
                    s32 near = 1;
                    for (int x = 9; x < 12; x++) { s32 y = a[x] - b[x]; if (y > 2 * ONE || y < -2 * ONE) near = 0; }
                    if (near) {
                        turn(a, b, f, t);
                        for (int x = 9; x < 12; x++) t[x] = lerp(a[x], b[x], f);
                    } else for (int x = 0; x < 12; x++) t[x] = a[x];         // it jumped: where it was, until the real picture
                } else for (int x = 0; x < 12; x++) t[x] = b[x];
                }
            } else if (pw && op == 0x19 && MODE != 3) {
                if (BODY.key != key + 1) { BODY.key = key + 1; body(pw, cw, f); }
                bone(pw, cw, f, t);
            } else if (pw && op == 0x17 && MODE != 3) {
                turn(pw, cw, f, t);
                for (int x = 9; x < 12; x++) t[x] = lerp(pw[x], cw[x], f);
            } else if (pw && op == 0x1A) turn(pw, cw, f, t);
            else if (pw && ((op == 0x16 && MODE == 0) || op == 0x1B || op == 0x1C)) {
                for (u32 x = 0; x < k; x++) t[x] = lerp(pw[x], cw[x], f);
            } else if (pw && op == 0x23) {
                s32 x = lerp((s16)pw[0], (s16)cw[0], f), y = lerp(pw[0] >> 16, cw[0] >> 16, f), z = lerp((s16)pw[1], (s16)cw[1], f);
                t[0] = (x & 0xFFFF) | y << 16; t[1] = z & 0xFFFF;
            }
            i += k;
        }
    }
}

static void piece(const Buf* b, const Ent* e, const u32* q, s32 f, int old)
{
    if (e->nring) {
        u32* o = room(e->nring);
        mix(&b->w[e->ring], q, e->nring, e->key, f, o, old);
        D.out += e->nring;
        dma(o, e->nring * 4);
    }
    dma((void*)e->ext, e->bytes);
}

void send_between(s32 f)
{
    Buf *c = &B[D.cur], *p = &B[D.cur ^ 1];
    views(f);
    MODE = 0; BODY.key = 0;
    for (u32 i = 0; i < c->n; i++) {
        if (i + 1 == c->n)                                   // before the last words, which hold the swap
            for (u32 k = 0; k < D.nextra; k++) piece(p, &p->e[EXTRA[k]], 0, f, 1);
        const Ent* e = &c->e[i];
        u32 m = MATCH[i];
        const u32* q = 0;
        if (D.pending && (m == 0xFFFF || p->e[m].nring != e->nring)) {       // its textures may not be there yet
            if (m != 0xFFFF) piece(p, &p->e[m], 0, f, 1);
            continue;
        }
        if (m != 0xFFFF && p->e[m].nring == e->nring) q = &p->w[p->e[m].ring];
        piece(c, e, q, f, 0);
    }
}

void send_real(void)
{
    Buf* b = &B[D.cur];
    for (u32 i = 0; i < b->n; i++) { dma(&b->w[b->e[i].ring], b->e[i].nring * 4); dma((void*)b->e[i].ext, b->e[i].bytes); }
}
