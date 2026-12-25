// Pokemon SoulSilver (US), 120 pictures a second outside the free overworld (menus, dialogue, title, battles): what the
// C caves share. Logic untouched: 30 steps a second, three pictures in between. The same method and code as Platinum's
// (games/plat/caves on its branch); the addresses of the game are all here and in menuhooks.s.
typedef unsigned int u32; typedef int s32; typedef unsigned short u16; typedef short s16; typedef unsigned char u8; typedef signed char s8;
typedef long long s64;
#define R32(a) (*(volatile u32*)(a))
#define R16(a) (*(volatile u16*)(a))
#define R8(a)  (*(volatile u8*)(a))
#define VCOUNT R16(0x04000006)
#define ONE 4096
#define GSYSTEM 0x021D110C                                   // +0x1C VBlank tasks, +0x30 frameCounter

// The game's functions (| 1: Thumb) and lists
#define F_WAITIRQ    0x020D0E6C   // OS_WaitIrq(clear, mask): lets other threads run
#define F_WAITDMA    0x020D422C   // MI_WaitDma(channel)
#define F_TASKS      0x0201F881   // SysTaskManager_ExecuteTasks
#define F_SCROLLS    0x0201EFCD   // writes the scroll of the layers in the mask
#define F_G3RESET    0x020CF670   // G3X_Reset
#define F_CAMERA2D   0x020B7350   // the flat camera of the sprites
#define F_CAMERA3D   0x02023155   // the active camera
#define F_FIELDDRAW  0x021E6221   // overlay 1: draws the map (camera, ground, effects, characters) and asks for the swap
#define FIELDLISTS   0x021D2208   // its four lists of flat drawings
#define F_PARTICLES  0x020153D9   // ParticleSystem_Draw
#define F_SPRPAL     0x020094FD   // PokemonSpriteManager: drawings to send
#define F_SPRFADE    0x0200994D   // ... palettes, their fades
#define F_SPRANIM    0x02009161   // ... a sprite's animation
#define F_SWAP       0x02026E61   // does the swap asked for
#define SWAPASKED    0x021D221C   // a swap asked for: pending, two arguments
#define PARTSYSTEMS  0x021D10A8   // 16 particle systems, each: +0 the library's manager
#define OAMLISTS     0x021D8618   // the lists of the graphics library, +0x540 the lower engine's
#define CURTAINLINE  0x0200FECD   // curtain between menus: the interrupt of a line
#define CURTAINKIND  0x02011131   // ... what it does to the line
#define SLIDETASK    0x02269669   // battle, buttons sliding in (overlay 12): VBlank task
#define SLIDELINE    0x02269775   // ... the interrupt of a line
#define APPLICATION  0x02111860   // +0xC the application running: +4 its main function, +0x1C its data
#define FIELDMAIN    0x0203DEBD   // the main function of the field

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
typedef struct {                                             // the 3D scenes, see scene3d.c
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
