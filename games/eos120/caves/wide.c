// Widescreen: the scene of the ground (towns, story) and of the dungeons goes to the upper screen, with 43 pixels
// more at each side. The register is WideMelon 120's (0x04FFFA84): where it reads no room, nothing changes.
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32;
typedef signed short s16; typedef signed int s32;
#define R32(a) (*(volatile u32 *)(a))
#define R16(a) (*(volatile u16 *)(a))
#define WIDE R32(0x04FFFA84)
#define ROOM 43
#define TOWN (R32(0x022E925C) == 0xEBF4699D)     // overlay 11 is loaded: its `bl 0x020038D8`
#define TITLE (*(volatile u8 *)0x02324FA4)       // logos, title and demos are maps of the ground too, but 4:3
#define SCENE R16(0x022AB0E2)                    // background of the ground on show. 185: questions, names... touched on the lower screen
#define DUNGEON (R32(0x0234C1DC) == 0xEBF33F60)  // overlay 29: its `bl 0x0201BF64`

typedef struct { u8 b0, dirty, b2, b3; s32 x, y; u32 reg, vram, size, src; } Scroll;
#define TEXT ((Scroll *)0x022A7AC8)              // background 1 of the main engine: texts
#define BG1CNT R16(0x0400000A)

u32 wide_on;                                     // read by the other functions
u32 drawn;                                       // DCOL: a map of a dungeon was drawn with these codes
static u32 age;                                  // steps in a dungeon without it
static u32 ground;                               // VBlanks left since a map of the ground was drawn

// The texts' map is as wide as the screen and would be seen again at the sides. With the wide picture it is twice as
// wide, the second half empty: it goes one block before, to 2 KB of video memory that the game leaves free.
static void texts(u32 on)
{
    if (on) {
        if ((BG1CNT & 0xDF00) == 0x1B00) {
            BG1CNT = (BG1CNT & 0xFF) | 0x5A00;
            TEXT->vram = 0x0600D000; TEXT->dirty = 1;
            for (u32 a = 0x0600D800; a < 0x0600E000; a += 4) R32(a) = 0;
        }
    } else if (BG1CNT >> 8 == 0x5A) {
        BG1CNT = (BG1CNT & 0xFF) | 0x1B00;
        TEXT->vram = 0x0600D800; TEXT->dirty = 1;
    }
}

// 0x02003744, once a step: bl 0x020082E0
void wide_vblank(void)
{
    u32 w = WIDE, on = 0;
    if ((w & 0xFF) == ROOM && (w & 0x500) == 0x500) {
        if (TOWN) on = ground && !TITLE && SCENE != 185;
        else if (DUNGEON) on = 1;
    }
    if (ground) ground--;
    WIDE = on ? ROOM | 1 << 24 : 0;
    if (on) R16(0x04000304) |= 0x8000;           // the main engine on the upper screen
    else if (wide_on) R16(0x04000304) &= 0x7FFF;
    texts(on);
    // Codes turned on in the middle of a floor: its map was drawn without the sides. Drawn again, as if the camera had jumped.
    // Not before a second: while a dungeon loads, its variables are still those of what was there.
    if (!DUNGEON) drawn = age = 0;
    else if (!drawn && ++age == 60) {
        u32 d = R32(0x02353538);
        if (d >= 0x02000000 && d < 0x023C0000) R16(d + 540 + 106496 + 8) += 64;
    }
    wide_on = on;
    ((void (*)(void))0x020082E0)();
}

typedef struct {
    s16 kind, first, layers; u8 loop, pad;
    s32 w, h, maxx, maxy; void *fill;
    u16 *blocks[2], *map[2], *out[2];
    s32 x, y, tx, ty, cx, cy;
} Map;

// 0x022EFAD4: blx r1. The game draws 12 blocks of 3x3 tiles; here two more at each side.
void wide_map(Map *m, void (*fill)(Map *))
{
    fill(m);
    if (m->kind == 0) return;
    ground = 90;
    if (!wide_on) return;
    static const signed char cols[4] = { -2, -1, 12, 13 };
    for (s32 l = 0; l < m->layers && l < 2; l++) {
        if (!m->out[l] || !m->map[l] || !m->blocks[l]) continue;
        for (u32 i = 0; i < 4; i++) {
            s32 c = m->cx + cols[i], x = (2 + 3 * cols[i]) & 63;
            for (s32 r = 0; r < 9; r++) {
                s32 cc = c, rr = m->cy + r;
                const u16 *b = 0;
                if (m->loop && m->w > 0 && m->h > 0) {
                    if (cc < 0) cc += m->w;
                    if (cc >= m->w) cc -= m->w;
                    if (rr >= m->h) rr -= m->h;
                }
                if (cc >= 0 && cc < m->w && rr >= 0 && rr < m->h) b = m->blocks[l] + 9 * m->map[l][rr * 64 + cc];
                for (s32 j = 0; j < 3; j++)
                    for (s32 k = 0; k < 3; k++) {
                        s32 tx = (x + k) & 63;
                        m->out[l][(tx & 32) * 32 + (3 * r + j) * 32 + (tx & 31)] = b ? *b++ : 0;
                    }
            }
        }
    }
}

// 0x022EF2D4, where the camera is: near the ends of a map the wide picture would show what is not there.
void wide_camera(char *g, u32 layer, const s32 *xy)
{
    Map *m = (Map *)(g + 528 + 84 * layer);
    s32 x = xy[0];
    if (wide_on && !m->loop && m->maxx >= 2 * ROOM) {
        if (x < ROOM) x = ROOM;
        if (x > m->maxx - ROOM) x = m->maxx - ROOM;
    }
    *(s32 *)(g + 512 + 8 * layer) = x;
    *(s32 *)(g + 516 + 8 * layer) = xy[1];
}
