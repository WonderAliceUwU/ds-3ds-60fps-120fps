// Pokemon Platinum (US), 120 pictures a second outside the free overworld (menus, dialogue, title, battles): what the
// C caves share. Logic untouched: 30 steps a second, three pictures in between.
typedef unsigned int u32; typedef int s32; typedef unsigned short u16; typedef short s16; typedef unsigned char u8; typedef signed char s8;
typedef long long s64;
#define R32(a) (*(volatile u32*)(a))
#define R16(a) (*(volatile u16*)(a))
#define R8(a)  (*(volatile u8*)(a))
#define VCOUNT R16(0x04000006)
#define ONE 4096
#define F_CAMERA3D   0x020203ED   // the active camera
#define F_FIELDDRAW  0x021D15F5   // overlay 5: draws the map (camera, ground, effects, characters) and asks for the swap
#define FIELDLISTS   0x021C0774   // its four lists of flat drawings
#define FIELDFX      0x40         // in the field system: its effects
#define FIELDRUNS    0x68         // ... the map is there
#define FXSIZE       0xE8         // an effect: bytes, words of position and data from +0x24, its drawing
#define FXWORDS      43
#define FXDRAW       0xD8
#define GSYSTEM 0x021BF67C                                   // +0x1C VBlank tasks, +0x30 frameCounter

typedef struct {                                             // the game's Background (BgConfig: +4 scroll mask, +8 eight of these)
    u32 map, size, base; s32 x, y; u8 type, screen, color, tile; u16 rot, pad; s32 sx, sy, cx, cy;
} Bg;
typedef struct { u32 heap; u16 scroll, maps; Bg bg[8]; } BgConfig;

typedef struct {
    u32 mode;                // 1: the display is at 120 Hz and the game hears of every second VBlank
    volatile u32 tick;       // VBlanks of the display
    volatile u32 gvb;        // VBlanks the game heard of
    u32 parity;              // tick & 1 of those
    u32 start;               // tick at which this step began
    u32 logic;               // 1: between the start of the step and its end: layers move at the end
    u32 have;                // the sprites and layers of the last step were kept
    u32 matched;             // the sprites of this step were matched with them
    BgConfig* bg;            // the layers in use, 0 if not seen in this step
    u32 mine;                // layers moved by logic at once in the original: put in place at the end of the step
    u32 touched;             // layers that a picture in between moved
    u32 shown, late;         // counters for the tests
    u32 moved[2];            // sprites that moved in the last step, a bit... (see sprites.c)
    s32 lastbg[8][2];        // movement of each layer in the last step
} Data;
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
typedef struct { u32 on, f, fs, nodes, effects, hidden; } Field;   // on: 1 the map is being drawn by the game, 2 again
extern State T; extern Field F;
extern Data D;
extern u16 OLDOAM[2][512], MIDOAM[2][512];
extern Bg OLDBG[8];
extern BgConfig TMPBG;

static inline s32 lerp(s32 a, s32 b, s32 f) { return a + (((b - a) * f + ONE / 2) >> 12); }
static inline s32 far_apart(s32 d, s32 lim) { return d > lim || d < -lim; }
void sprites_keep(void);
void sprites_between(s32 f);
void sprites_put(void);
void sprites_back(void);
void layers_keep(void);
void layers_put(s32 f);
void layers_end(void);
void scene_begin(void);
void scene_picture(void);
void scene_swap_now(void);
void slide_keep(void);
void slide_set(u32 k);
void slide_put(void);
void fade_keep(void);
void fade_forget(void);
void fade_put(u32 k);
void fade_end(void);
void curtain_keep(void);
void curtain_put(u32 f);
int scene_ours(void);
int field_again(s32 f);
void field_model(u32 obj, const s32* pos, const s32* turn, const s32* size);
